"""Local web server: live capture over a WebSocket, recorded-clip upload, and the interface files.

Run from the repository root:  python -m server.app   then open http://127.0.0.1:8000
"""
import asyncio
import tempfile
from pathlib import Path

import cv2
import numpy as np
import uvicorn
from fastapi import FastAPI, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

from .core import ROOT, Recognizer, frame_landmarks, inward_ori_index, new_holistic, stack, video_landmarks

from graph.sign_29_face import inward_ori_index as face_edges  # importable once .core set the path

app = FastAPI(title="FSL live prototype")
recognizer = Recognizer()


def presence(manual, face):
    """Which parts were tracked in this frame or clip."""
    return dict(body=bool(manual[:13].any()), left_hand=bool(manual[13:34].any()),
                right_hand=bool(manual[34:55].any()), face=bool(face.any()))


def clip_result(manual, face):
    """Prediction plus how many frames had hands and a face, so a poor capture is visible."""
    frames = manual.shape[1]

    def seen(points):
        return int((np.abs(points).sum(axis=(0, 2, 3)) > 0).sum())

    return dict(top=recognizer.predict(manual, face), frames=frames, body_frames=seen(manual[:, :, :13]),
                hand_frames=seen(manual[:, :, 13:]), face_frames=seen(face))


@app.get("/api/info")
def info():
    s = recognizer.settings
    # The edges are the graphs the network convolves over, so the overlay draws the model's own skeleton.
    return dict(recognizer.info, classes=len(recognizer.labels), frames=recognizer.frames,
                clip_fps=s["clip_fps"], countdown_seconds=s["countdown_seconds"],
                manual_edges=inward_ori_index, face_edges=face_edges)


@app.post("/api/predict-video")
def predict_video(file: UploadFile):
    """Recorded-clip path: one video holding one sign."""
    # A directory, not NamedTemporaryFile: Windows cannot reopen an open temporary file by name.
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / ("clip" + Path(file.filename or "").suffix)
        path.write_bytes(file.file.read())
        try:
            return clip_result(*video_landmarks(path))
        except ValueError:
            raise HTTPException(400, "That file could not be read as a video.")


@app.websocket("/ws")
async def live(ws: WebSocket):
    """Binary message = one JPEG frame; the reply is its landmarks.

    Text "start" begins a capture: the tracker restarts (as it does for each
    dataset video) and the next ``frames`` frames form the clip, tracked one
    after another exactly as a dataset video is, then one result is sent. The
    browser records those frames first and sends them when the signer is done,
    so until then the tracker stays free to follow the live picture. Text
    "cancel" abandons a capture.
    """
    await ws.accept()
    holistic = new_holistic()
    clip = None  # None while previewing, a list of (manual, face) while a capture is tracked
    try:
        while True:
            message = await ws.receive()
            if message["type"] == "websocket.disconnect":
                break
            if message.get("text") == "start":
                await asyncio.to_thread(holistic.reset)
                clip = []
                continue
            if message.get("text") == "cancel":
                clip = None
                continue
            if message.get("bytes") is None:
                continue
            frame = cv2.imdecode(np.frombuffer(message["bytes"], np.uint8), cv2.IMREAD_COLOR)
            if frame is None:
                continue
            manual, face = await asyncio.to_thread(frame_landmarks, holistic, frame)
            if clip is not None:
                clip.append((manual, face))
            h, w = frame.shape[:2]
            await ws.send_json(dict(type="landmarks", tracked=presence(manual, face),
                                    manual=(manual[:, :2] / (w, h)).round(4).tolist(),
                                    face=(face[:, :2] / (w, h)).round(4).tolist(),
                                    captured=None if clip is None else len(clip)))
            if clip is not None and len(clip) == recognizer.frames:
                arrays = stack([m for m, _ in clip]), stack([f for _, f in clip])
                clip = None
                await ws.send_json(dict(type="result", **await asyncio.to_thread(clip_result, *arrays)))
    except WebSocketDisconnect:
        pass
    finally:
        holistic.close()


# Registered last so /api and /ws take precedence over the interface files.
if (ROOT / "web" / "dist").is_dir():
    app.mount("/", StaticFiles(directory=ROOT / "web" / "dist", html=True), name="web")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
