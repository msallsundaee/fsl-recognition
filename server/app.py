"""Local web server: live capture with running guesses over a WebSocket, recorded-clip upload, and the interface files.

Run from the repository root:  python -m server.app   then open http://127.0.0.1:8000
"""
import asyncio
import tempfile
import time
from collections import deque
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


def window_result(entries):
    """Prediction for a run of (manual, face) frames, and the seconds it took."""
    began = time.perf_counter()
    result = clip_result(stack([m for m, _ in entries]), stack([f for _, f in entries]))
    return result, time.perf_counter() - began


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
    dataset video) and the next ``frames`` frames form the clip, then a result
    is sent. While those frames come in, the last ``frames`` frames seen are
    predicted over and over and sent as ``live`` results, so the screen shows a
    guess while the person is still signing. Text "cancel" abandons a capture.
    """
    await ws.accept()
    holistic = new_holistic()
    recent = deque(maxlen=recognizer.frames)  # the latest frames, captured or not
    captured = None  # None while previewing, else the number of frames in this capture so far
    guess, cost = None, 1.0  # the running live prediction, and the seconds the last one took
    try:
        while True:
            message = await ws.receive()
            if message["type"] == "websocket.disconnect":
                break
            if message.get("text") == "start":
                await asyncio.to_thread(holistic.reset)
                captured, guess = 0, None
                continue
            if message.get("text") == "cancel":
                captured = None
                continue
            if message.get("bytes") is None:
                continue
            frame = cv2.imdecode(np.frombuffer(message["bytes"], np.uint8), cv2.IMREAD_COLOR)
            if frame is None:
                continue
            manual, face = await asyncio.to_thread(frame_landmarks, holistic, frame)
            recent.append((manual, face))
            if captured is not None:
                captured += 1
            h, w = frame.shape[:2]
            await ws.send_json(dict(type="landmarks", tracked=presence(manual, face),
                                    manual=(manual[:, :2] / (w, h)).round(4).tolist(),
                                    face=(face[:, :2] / (w, h)).round(4).tolist(),
                                    captured=captured))
            if captured is None:
                continue
            if guess and guess.done():
                result, cost = guess.result()
                guess = None
                await ws.send_json(dict(type="result", live=True, **result))
            left = recognizer.frames - captured
            if left == 0:
                captured = None
                if guess:
                    await guess  # let it finish first; two predictions at once only slow each other
                # recent now holds exactly this capture's frames
                await ws.send_json(dict(type="result", **(await asyncio.to_thread(window_result, list(recent)))[0]))
            elif guess is None and len(recent) == recent.maxlen and left / recognizer.settings["clip_fps"] > cost:
                # A guess reads the last 100 frames, so early ones still include the moments before the
                # count ended. It is started only if it can finish before the capture does.
                guess = asyncio.create_task(asyncio.to_thread(window_result, list(recent)))
    except WebSocketDisconnect:
        pass
    finally:
        holistic.close()


# Registered last so /api and /ws take precedence over the interface files.
if (ROOT / "web" / "dist").is_dir():
    app.mount("/", StaticFiles(directory=ROOT / "web" / "dist", html=True), name="web")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
