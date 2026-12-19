"""Checks that run without a trained model or a dataset.

    python -m pytest
"""
import pickle

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from server import app as server_app
from server.core import prepare, video_landmarks
from server.parity import compare

from feeders.feeder_fusion import Feeder  # the thesis feeder, importable once server.core set the path

recognizer = server_app.recognizer
rng = np.random.default_rng(0)


def random_clip(frames=130):
    """Pixel-like landmarks, with a few missing hand frames and one missing face frame."""
    manual = rng.uniform(50, 600, (3, frames, 55, 1)).astype(np.float32)
    face = rng.uniform(200, 400, (3, frames, 29, 1)).astype(np.float32)
    manual[:, 40:45, 13:34] = 0
    face[:, 60] = 0
    return manual, face


def test_prepare_matches_the_thesis_feeder(tmp_path):
    manual, face = random_clip()
    np.save(tmp_path / "55_nodes.npy", manual[np.newaxis])
    np.save(tmp_path / "29_face.npy", face[np.newaxis])
    (tmp_path / "label.pkl").write_bytes(pickle.dumps([0]))
    feeder = Feeder(str(tmp_path / "55_nodes.npy"), str(tmp_path / "label.pkl"), num_face_nodes=29,
                    face_data_path=str(tmp_path / "29_face.npy"), fixed_frame_num=100,
                    normalization=True, normalization_mode="body_relative", use_mmap=False)
    expected, _, _ = feeder[0]
    for ours, theirs in zip(prepare(manual, face, recognizer.feeder_args), expected):
        np.testing.assert_array_equal(ours, theirs)


def test_placeholder_predicts_five_ranked_signs():
    assert recognizer.info["placeholder"]
    top = recognizer.predict(*random_clip())
    scores = [item["score"] for item in top]
    assert len(top) == 5 and scores == sorted(scores, reverse=True) and all(np.isfinite(scores))


def test_parity_compare_detects_agreement_and_change():
    manual, face = (np.stack(pair) for pair in zip(random_clip(100), random_clip(100)))
    saved = {name: recognizer.scores(manual[i], face[i]).numpy() for i, name in enumerate("ab")}
    assert compare(recognizer, manual, face, "ab", saved)[:2] == (2, 2)
    saved["b"] = saved["b"] + 1
    assert compare(recognizer, manual, face, "ab", saved)[1] == 1


@pytest.fixture(scope="module")
def blank_video(tmp_path_factory):
    path = tmp_path_factory.mktemp("clip") / "blank.mp4"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 30, (320, 240))
    for _ in range(12):
        writer.write(np.zeros((240, 320, 3), np.uint8))
    writer.release()
    return path


def test_video_without_a_person_still_runs(blank_video):
    manual, face = video_landmarks(blank_video)
    assert manual.shape == (3, 12, 55, 1) and face.shape == (3, 12, 29, 1) and not manual.any()
    assert len(recognizer.predict(manual, face)) == 5


def test_upload_and_live_capture(blank_video):
    client = TestClient(server_app.app)
    assert client.get("/api/info").json()["frames"] == 100

    with blank_video.open("rb") as handle:
        reply = client.post("/api/predict-video", files={"file": ("blank.mp4", handle, "video/mp4")})
    assert reply.status_code == 200 and reply.json()["hand_frames"] == 0
    assert client.post("/api/predict-video", files={"file": ("x.mp4", b"not a video", "video/mp4")}).status_code == 400

    jpeg = cv2.imencode(".jpg", np.zeros((240, 320, 3), np.uint8))[1].tobytes()
    with client.websocket_connect("/ws") as ws:
        ws.send_bytes(jpeg)
        assert ws.receive_json()["captured"] is None  # preview frame, not part of a clip
        ws.send_text("start")
        for _ in range(100):  # the browser sends a recorded clip in one go
            ws.send_bytes(jpeg)
        for count in range(1, 101):
            assert ws.receive_json()["captured"] == count
        result = ws.receive_json()
    assert result["type"] == "result" and result["frames"] == 100 and len(result["top"]) == 5
