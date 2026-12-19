# FSL Sign Recognition — live prototype

A local web app for the final defense. A person signs one isolated Filipino Sign Language sign in front of a webcam; the app tracks the landmarks, runs MFT-GCN, and shows the top five signs.

**Status: placeholder model.** No trained checkpoint is set yet, so the network has random weights and the predictions are not real. Everything else (camera, landmark extraction, preprocessing, the screen) is the real pipeline. The app says so in a yellow notice until a checkpoint is set.

## Run it

Needs Python 3.10 or 3.11 and Chrome or Edge. No internet and no Node are needed to run.

```bash
git clone --recurse-submodules <this repo's URL>
cd fsl-live-prototype
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r server/requirements.txt
python -m server.app
```

Open <http://127.0.0.1:8000>, allow the camera, press **Space**, wait for the count, sign once, then wait while it analyses. **Esc** cancels. "Recorded clip" runs the same pipeline on a video file, and is the fallback if the camera fails on the day.

If you already cloned without `--recurse-submodules`, run `git submodule update --init`.

## Handoff: putting the trained model in

Do this on the machine that has the trained checkpoint and the datasets. It is four steps and only `model.yaml` changes.

**Verify these versions first.** The prototype was built on a machine with no dataset and no trained model, so these were assumed, not checked. Tick each one off before trusting any result.

| What | The prototype assumes | Where to check on your machine |
|---|---|---|
| MediaPipe | 0.10.21 (pinned in `server/requirements.txt`) | The version that extracted FSL-105. The extraction script writes it into the dataset's extraction report (a JSON file in the dataset folder), under `environment` → `mediapipe`. If it differs, install that version and change the pin. |
| Holistic settings | `HOLISTIC` in `server/core.py` | The `settings` entry in the same report. They must be equal. |
| Video frame rate | `clip_fps: 30` in `model.yaml` | Open one FSL-105 source video and read its frame rate. Correct `clip_fps` if it differs. |
| PyTorch | 2.1.0, as in the thesis `requirements.txt` | `python -c "import torch; print(torch.__version__)"` in the environment that trained the model. |
| Thesis code commit | the commit `multimodal/` is pinned to | The **Model** panel warns if the checkpoint was trained at a different commit (step 4). |

A different MediaPipe version or different Holistic settings can shift the landmarks slightly, which the model has never seen. The check in step 3 with `--videos` is what shows whether that matters.

**Verify the live recording too.** The thesis fits each video to 100 frames by keeping the middle 100 of a longer video, or by adding all-zero frames after a shorter one (methodology chapter, line 177; `fit_frames` in the thesis code). A recorded clip sent through **Recorded clip** goes through that same rule. The live camera does not: it always records exactly 100 frames (3.3 s at 30 fps) straight after the countdown. So:

- a sign longer than 3.3 s is cut off at its end, where the thesis would keep its middle;
- a sign shorter than 3.3 s is followed by the signer standing still, where the thesis would have zero frames.

Check it with the trained model. Sign a few short and long signs live, then record the same signs as video files and send them through **Recorded clip**, and compare the two rankings. Also look at how long the FSL-105 videos are: if most are about 100 frames, the live window is close; if many are much shorter or longer, the live capture needs a stop key (press Space to start, Space again to stop, then the server applies the thesis rule). That change is small and is not built yet.

**1. Install.** Follow "Run it" above. On a machine with an NVIDIA GPU, install PyTorch with CUDA *before* the requirements file (the command is in the first lines of `server/requirements.txt`). The app uses the GPU when PyTorch can see one, otherwise the CPU.

**2. Point `model.yaml` at the checkpoint.**

```yaml
config: multimodal/configs/run_d_three_stream_pretrained.yaml
checkpoint: D:/thesis/Multimodal-HFA-GCN-FSL/outputs/full/runs/Run_D/seed1/checkpoints/best_loss.pt
labels: models/fsl105_labels.txt
```

- `checkpoint`: leave the file where training wrote it and give its full path (forward slashes work on Windows). The app reads `run_manifest.yaml` two folders above it to show the seed, epoch and commit in the **Model** panel. Copying only the `.pt` into `models/` also works, but then the panel says the origin is unverified.
- `config`: the configuration the checkpoint was trained with. Run D and Run E share one architecture, so a Run E checkpoint loads with the Run D line above. Loading stops with an error if any weight does not match.
- `labels`: a text file with the 105 sign names, one per line, in label order (line 1 is class 0). Without it the screen shows "Class 0" to "Class 104".
- `clip_fps`: the frame rate of the FSL-105 videos. It is set to 30 and **has not been checked against the dataset**. Check one video and correct it; a wrong value makes every capture faster or slower than the training clips.

**3. Prove it matches the evaluation.** This feeds the stored test landmarks through the prototype's own preprocessing and model and compares every class score with the saved evaluation scores.

```bash
python -m server.parity --experiment-root <Multimodal-HFA-GCN-FSL folder> \
    --scores <.../test_scores.pkl of the same run and seed>
```

It should report every sample with the same top sign and scores within 0.001. If it does not, stop and tell the team before anyone demos it. Adding `--videos <folder>` also re-extracts landmarks from a few source videos and compares them with the stored arrays; that part has not been tried on the real manifest yet.

**4. Start it and look.** `python -m server.app`. The yellow notice is gone, and **Model** shows the checkpoint, seed, epoch and commits. A red line there means the code in `multimodal/` is not the commit the checkpoint was trained with; fix it with `git -C multimodal checkout <trained commit>`.

Then rehearse on the real laptop and the real projector, in the real room light.

## What is in here

```
model.yaml          The one settings file: which model, which labels, clip timing
server/
  core.py           Landmarks (MediaPipe Holistic), preprocessing, model, prediction
  app.py            Web server: /api/info, /api/predict-video, /ws for live frames
  parity.py         The check in step 3
  requirements.txt  Pinned Python packages
web/
  src/              The screen (React). App.jsx = layout, live.js = camera and capture, styles.css
  dist/             The built screen that the server serves. Committed, so running needs no Node
multimodal/         The thesis code, as a git submodule pinned to one commit. Never edited here
models/             For local checkpoints and label files. Ignored by git
tests/              Five tests, including "preprocessing equals the thesis Feeder"
PRODUCT.md          Who this is for and what it must not claim
```

The preprocessing, graph and model are imported from `multimodal/`, not copied, so the prototype cannot drift from the evaluated code.

## How a capture works

Before you press anything, the browser sends camera frames to the server one at a time and draws the landmarks it gets back (55 body and hand points, 29 face points) on the frame they were measured from. That is the skeleton you see.

1. **Space.** A count of `countdown_seconds`.
2. **Recording, 3.3 seconds.** The browser takes exactly 100 frames, one every 1/`clip_fps` seconds, so a capture spans the same time as a training clip. Each frame goes to the server as soon as it is taken, over a second connection that has its own tracker. That tracker starts fresh, as it does for each dataset video, and tracks the clip's frames one after another with the extraction settings of the thesis.
3. **Analysing.** Whatever the clip tracker has not reached yet when recording ends, it finishes now; the screen counts "Tracking frame N of 100".
4. **Result.** The landmarks are normalised, bones are built, the three-stream model runs once, and the top five signs appear.

All the while, the first connection keeps tracking the live picture, so the skeleton never leaves the signer. Every one of the 100 clip frames is tracked, in order, by the clip's own tracker. Nothing is skipped or filled in, on a slow machine or a fast one. The live skeleton is only for the screen; the model never sees it.

On a machine without a graphics card the two trackers share the processor: on the 2018 laptop this was built on, the live skeleton dropped to about 5 updates a second during a capture and the result came about 20 s after signing started. On a faster machine both are quicker.

The numbers beside the signs are model scores (softmax shares). They rank the signs; they are not calibrated confidence, and the screen says so.

## Speed: what to expect and what to report

The wait in step 3 is the tracker's speed on that machine: 100 frames times the time to track one frame while the live tracker runs beside it, less the 3.3 s already spent while signing, plus about a second for the model on a CPU (much less on a GPU).

| Machine | Tracking one frame | Wait after signing |
|---|---|---|
| 2018 six-core laptop, CPU only (where this was built) | 60 to 110 ms | about 15 s, with two trackers sharing the processor |
| Your machine | read the "fps" number at the top left of the camera while idle | up to twice 100 divided by that number, in seconds, minus the 3.3 s of signing |

The idle picture is redrawn each time a frame is tracked, so on a slow machine it looks choppy (8 to 12 fps here) though the skeleton stays on the hands. If the wait is too long on the demo machine, close other heavy programs first; one stuck background job cost more than half the speed while this was being built. Please report the fps number and the wait back to the team.

## Working on it

```bash
python -m pytest -q                              # about 80 seconds on a laptop CPU
cd web && npm install && npm run build           # only after changing web/src; needs Node 20+
```

Commit `web/dist` together with the `web/src` change that produced it.

## Not yet verified

- Nothing has been run with a trained checkpoint. Checkpoint loading uses the thesis loader but is untested here.
- `clip_fps: 30` and the MediaPipe version (0.10.21) are assumptions; confirm both against how FSL-105 was extracted.
- The live recording is a fixed 3.3 s window, not the thesis rule for longer or shorter videos. See "Verify the live recording too" in the handoff.
- Live accuracy is unknown. The reported test accuracy is for dataset videos, and a webcam in a different room with a different signer is harder. Do not quote the test accuracy as the prototype's accuracy.
