"""Recognition core: frames -> landmarks -> preprocessing -> model -> ranked signs.

Everything that defines the model (architecture, graphs, normalization, bones,
checkpoint loading) is imported from the thesis code in ``multimodal/``; nothing
is copied, so the prototype cannot drift from the evaluated pipeline.
"""
import copy
import subprocess
import sys
from argparse import Namespace
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
import torch
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "multimodal" / "src"))

from config_resolution import resolve_runtime_configuration  # noqa: E402
from data_extraction.extract_wlasl1000 import POSE_INDICES, fit_frames  # noqa: E402
from evaluation import import_object, load_selected_model  # noqa: E402
from feeders.landmark_features import bones_from_joints  # noqa: E402
from feeders.normalization import normalize_landmarks  # noqa: E402
from graph.face_landmarks import get_face_indices  # noqa: E402
from graph.sign_55_fsl import inward_ori_index  # noqa: E402

# Same Holistic settings and decode limit as the dataset extraction
# (multimodal/src/data_extraction: default_settings, extract_one_clip).
HOLISTIC = dict(static_image_mode=False, model_complexity=1, smooth_landmarks=True,
                min_detection_confidence=0.5, min_tracking_confidence=0.5)
MAX_DECODED_FRAMES = 300
FACE_INDICES = get_face_indices(29)
BONES = {child: parent for parent, child in inward_ori_index}


def new_holistic():
    return mp.solutions.holistic.Holistic(**HOLISTIC)


def frame_landmarks(holistic, bgr):
    """One BGR frame -> (55, 3) manual and (29, 3) facial landmarks in pixel units.

    Layout: 13 pose points, 21 left-hand, 21 right-hand; x and z scaled by width,
    y by height. A part that is not detected stays all-zero, as in the datasets.
    """
    h, w = bgr.shape[:2]
    result = holistic.process(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))

    def points(landmarks, indices):
        lms = landmarks.landmark
        return (np.array([[lms[i].x, lms[i].y, lms[i].z] for i in indices]) * (w, h, w)).astype(np.float32)

    manual, face = np.zeros((55, 3), np.float32), np.zeros((29, 3), np.float32)
    if result.pose_landmarks:
        manual[:13] = points(result.pose_landmarks, POSE_INDICES)
    if result.left_hand_landmarks:
        manual[13:34] = points(result.left_hand_landmarks, range(21))
    if result.right_hand_landmarks:
        manual[34:55] = points(result.right_hand_landmarks, range(21))
    if result.face_landmarks:
        face[:] = points(result.face_landmarks, FACE_INDICES)
    return manual, face


def stack(frames):
    """List of (V, 3) frames -> (3, T, V, 1), the stored dataset layout."""
    return np.stack(frames).transpose(2, 0, 1)[..., np.newaxis]


def video_landmarks(path):
    """Decode one single-sign video with a fresh tracker; returns raw manual and face arrays."""
    capture = cv2.VideoCapture(str(path))
    manual, face = [], []
    with new_holistic() as holistic:
        while len(manual) < MAX_DECODED_FRAMES:
            ok, frame = capture.read()
            if not ok:
                break
            m, f = frame_landmarks(holistic, frame)
            manual.append(m)
            face.append(f)
    capture.release()
    if not manual:
        raise ValueError(f"No frames could be read from {path}")
    return stack(manual), stack(face)


def prepare(manual, face, feeder_args):
    """Raw landmark arrays -> (joint, bone, face) model inputs.

    The same steps, in the same order, as feeders.feeder_fusion with every
    augmentation off; tests/test_core.py checks this against the real feeder.
    """
    frames = feeder_args["fixed_frame_num"]
    manual, face = fit_frames(manual, frames), fit_frames(face, frames)
    if feeder_args.get("normalization"):
        mode = feeder_args["normalization_mode"]
        manual, face = normalize_landmarks(manual, mode)[0], normalize_landmarks(face, mode)[0]
    return manual, bones_from_joints(manual, BONES), face


class Recognizer:
    """The model named in model.yaml, or a random-weight placeholder when no checkpoint is set."""

    def __init__(self, settings_path=ROOT / "model.yaml"):
        self.settings = yaml.safe_load(Path(settings_path).read_text(encoding="utf-8"))
        config_path = ROOT / self.settings["config"]
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        self.feeder_args = config["test_feeder_args"]
        self.frames = self.feeder_args["fixed_frame_num"]
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        if self.device.type == "cpu":
            # Measured on a 6-core laptop: one prediction takes about 1.2 s on 1 thread or on 6, but on
            # 6 threads it slows the landmark tracker running beside it (about 107 ms a frame against 62).
            torch.set_num_threads(1)
        self.info = dict(placeholder=not self.settings.get("checkpoint"), config=config_path.name,
                         experiment=config["Experiment_name"], device=str(self.device), warnings=[])

        if self.info["placeholder"]:
            torch.manual_seed(0)
            args = resolve_runtime_configuration(Namespace(**copy.deepcopy(config))).model_args
            self.model = import_object(config["model"])(**args).to(self.device).eval()
        else:
            checkpoint = ROOT / self.settings["checkpoint"]
            (ROOT / "models").mkdir(exist_ok=True)
            # Raises unless every weight in the checkpoint matches the configured architecture.
            self.model = load_selected_model(config, checkpoint, self.device, ROOT / "models" / "load_report.json")
            self._describe_checkpoint(checkpoint)

        classes = config["model_args"]["num_class"]
        self.labels = [f"Class {i}" for i in range(classes)]
        if self.settings.get("labels"):
            lines = (ROOT / self.settings["labels"]).read_text(encoding="utf-8").splitlines()
            self.labels = [line.strip() for line in lines if line.strip()]
            if len(self.labels) != classes:
                raise ValueError(f"labels file has {len(self.labels)} names; the model has {classes} classes")
        self.info["named"] = bool(self.settings.get("labels"))

    def _describe_checkpoint(self, checkpoint):
        """Read the training record beside the checkpoint and warn if the code version differs."""
        self.info["checkpoint"] = checkpoint.name
        record_path = checkpoint.parent.parent / "run_manifest.yaml"
        if not record_path.is_file():
            self.info["warnings"].append("No run_manifest.yaml beside the checkpoint; its origin is unverified.")
            return
        record = yaml.safe_load(record_path.read_text(encoding="utf-8"))
        selected = (record.get("selected_checkpoints") or {}).get("best_loss") or {}
        self.info.update(seed=record.get("seed"), trained_commit=record.get("git_commit"),
                         epoch=selected.get("epoch"), checkpoint_sha256=selected.get("sha256"))
        code = subprocess.run(["git", "-C", str(ROOT / "multimodal"), "rev-parse", "HEAD"],
                              capture_output=True, text=True).stdout.strip()
        self.info["code_commit"] = code
        if code and record.get("git_commit") and code != record["git_commit"]:
            self.info["warnings"].append("Model code in multimodal/ is a different commit than the one this "
                                         "checkpoint was trained with.")

    @torch.no_grad()
    def scores(self, manual, face):
        """Class scores (logits) for one clip of raw landmarks."""
        inputs = [torch.from_numpy(np.ascontiguousarray(x)).float().unsqueeze(0).to(self.device)
                  for x in prepare(manual, face, self.feeder_args)]
        return self.model(*inputs, keep_prob=1.0)[0].cpu()

    def predict(self, manual, face, k=5):
        """Top-k signs. ``score`` is a softmax share, a ranking aid and not calibrated confidence."""
        top = torch.softmax(self.scores(manual, face), 0).topk(k)
        return [dict(sign=self.labels[i], score=round(v, 4)) for v, i in zip(top.values.tolist(), top.indices.tolist())]


if __name__ == "__main__":  # python -m server.core path/to/sign.mp4
    recognizer = Recognizer()
    if recognizer.info["placeholder"]:
        print("PLACEHOLDER MODEL (random weights): these predictions are not real.")
    for rank, item in enumerate(recognizer.predict(*video_landmarks(sys.argv[1])), 1):
        print(f"{rank}. {item['sign']}  {item['score']:.3f}")
