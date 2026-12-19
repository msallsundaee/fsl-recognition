"""Check that the prototype reproduces the evaluated model on the FSL-105 test partition.

Run on the machine that holds the datasets and the evaluation outputs, with the
trained checkpoint already set in model.yaml:

    python -m server.parity --experiment-root <Multimodal-HFA-GCN-FSL folder> \
        --scores <.../outputs/full/eval/Run_D/seed1/test_scores.pkl>

It feeds the stored test landmarks through the prototype's own preprocessing and
model and compares every class score with the saved evaluation scores. Add
--videos <folder> to also re-extract landmarks from the first source videos and
compare them with the stored arrays.
"""
import argparse
import csv
import pickle
from pathlib import Path

import numpy as np

from .core import Recognizer, fit_frames, video_landmarks


def compare(recognizer, manual, face, names, saved, tolerance=1e-3):
    """Return (samples with the same top sign, samples within tolerance, largest score difference)."""
    same_top = close = 0
    worst = 0.0
    for i, name in enumerate(names):
        ours, theirs = recognizer.scores(manual[i], face[i]).numpy(), np.asarray(saved[name])
        difference = float(np.abs(ours - theirs).max())
        worst = max(worst, difference)
        same_top += int(ours.argmax() == theirs.argmax())
        close += int(difference <= tolerance)
    return same_top, close, worst


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--experiment-root", required=True, type=Path)
    parser.add_argument("--scores", required=True, type=Path)
    parser.add_argument("--videos", type=Path, help="folder that the manifest's source_id paths are relative to")
    parser.add_argument("--video-samples", type=int, default=10)
    args = parser.parse_args()

    recognizer = Recognizer()
    if recognizer.info["placeholder"]:
        raise SystemExit("model.yaml has no checkpoint: parity needs the trained model.")
    feeder = recognizer.feeder_args
    manual = np.load(args.experiment_root / feeder["data_path"], mmap_mode="r")
    face = np.load(args.experiment_root / feeder["face_data_path"], mmap_mode="r")
    with (args.experiment_root / feeder["manifest_path"]).open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    with args.scores.open("rb") as handle:
        saved = pickle.load(handle)

    names = [row["sample_id"] for row in rows]
    same_top, close, worst = compare(recognizer, manual, face, names, saved)
    print(f"Model and preprocessing: {same_top}/{len(names)} same top sign, {close}/{len(names)} "
          f"scores within 0.001, largest difference {worst:.6f}")
    passed = same_top == close == len(names)

    if args.videos:
        # shortcut: assumes source_id is a path under --videos; not run against the real manifest yet.
        for row in rows[:args.video_samples]:
            i = int(row["index"])
            new_manual, new_face = (fit_frames(x, recognizer.frames) for x in video_landmarks(args.videos / row["source_id"]))
            pixels = max(float(np.abs(new_manual - manual[i]).max()), float(np.abs(new_face - face[i]).max()))
            agrees = recognizer.scores(new_manual, new_face).argmax() == np.asarray(saved[row["sample_id"]]).argmax()
            print(f"Extraction {row['sample_id']}: largest landmark difference {pixels:.3f} px, "
                  f"top sign {'matches' if agrees else 'DIFFERS'}")
            passed = passed and bool(agrees)

    print("PARITY OK" if passed else "PARITY FAILED")
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
