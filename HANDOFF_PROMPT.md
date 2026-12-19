# Prompt for the teammate's coding agent

Paste everything below the line into the agent (written for Gemini; works with any agent that can read files and run commands).

---

You are helping me put our trained thesis model into a live webcam prototype on this computer. This computer has our trained checkpoints, our evaluation outputs and the FSL-105 dataset. Work step by step. After each step, show me the exact command you ran and its output, then wait for me to say "continue" before the next step. Never skip a step, never guess a value, and never invent a file path: if you cannot find something, say so and stop.

## Background (read carefully)

- Our thesis model is MFT-GCN: a three-stream graph network (joint stream, bone stream, 29-point face stream) that recognises 105 isolated Filipino Sign Language signs. Landmarks come from MediaPipe Holistic. Every clip is fitted to exactly 100 frames.
- The thesis code repository is "Multimodal-HFA-GCN-FSL". On this computer I will call its folder THESIS_REPO. Ask me for its full path before step 2 if you cannot find it.
- The prototype repository is https://github.com/msallsundaee/fsl-live-prototype . It is a small Python web server (FastAPI, PyTorch, MediaPipe) that serves one web page. The page shows the webcam, draws the tracked skeleton, records one sign, and shows the top five predicted signs.
- The prototype contains the thesis code as a git submodule in its folder `multimodal/`. The prototype imports its preprocessing and its model directly from `multimodal/`, so the prototype runs exactly the thesis code.
- The prototype was built on a computer that had no dataset and no trained model. So right now it runs a placeholder model with random weights, and several settings were assumed, not checked. Your job is to plug in the real model and check every assumption.
- The prototype's README.md is the source of truth. Read README.md completely before step 1, especially the section "Handoff: putting the trained model in". If this prompt and the README disagree, stop and tell me.

## Files in the prototype you will touch or read

- `model.yaml`: the ONLY configuration file. Keys: `config`, `checkpoint`, `labels`, `clip_fps`, `countdown_seconds`.
- `models/`: put the labels file here (`models/fsl105_labels.txt`).
- `server/requirements.txt`: pinned versions (torch 2.1.0, numpy 1.26.4, mediapipe 0.10.21, protobuf 4.25.9, and others).
- `server/core.py`: read only. The line `HOLISTIC = dict(static_image_mode=False, model_complexity=1, smooth_landmarks=True, min_detection_confidence=0.5, min_tracking_confidence=0.5)` holds the MediaPipe settings.
- `server/parity.py`: the check that proves the prototype matches our evaluation.
- `server/app.py`: the web server. Start it with `python -m server.app`.
- `web/dist/`: the built web page. It is already built and committed. Do NOT install Node and do NOT rebuild it.

## Strict rules

1. Never edit any file inside `multimodal/`. That is our thesis code. If the submodule must point at a different commit, run `git -C multimodal checkout <commit>` and tell me why.
2. Only change these files: `model.yaml`, the new `models/fsl105_labels.txt`, and, only if step 3 shows a mismatch and I agree, the mediapipe line in `server/requirements.txt`. Ask me before changing ANY other file.
3. Never invent the 105 sign names or their order. They must come from our dataset files, and you must show me the file you took them from.
4. Never run `git commit` or `git push` unless I ask you to.
5. If the parity check in step 6 prints `PARITY FAILED`, STOP. Do not change settings, code or tolerances to make it pass. Report the output to me.
6. Do not upgrade or downgrade any package unless I approve it. Install exactly what `server/requirements.txt` says.
7. Do not delete anything.

## Step 1: Get the prototype

Run in a terminal, in the folder where I keep projects:

```
git clone --recurse-submodules https://github.com/msallsundaee/fsl-live-prototype.git
cd fsl-live-prototype
```

If `multimodal/` is empty afterwards, run `git submodule update --init`. The submodule is our thesis repository; if cloning it fails with a permission error, stop and tell me (I may need to give this GitHub account access).

Show me the output of `git log --oneline -3` and `git -C multimodal log --oneline -1`.

## Step 2: Create the Python environment and install

Use Python 3.10 or 3.11 (check with `python --version`; on Windows also try `py -3.11 --version`). Do not use 3.12 or newer.

Windows (PowerShell):
```
py -3.11 -m venv .venv
.venv\Scripts\activate
```
macOS or Linux:
```
python3.11 -m venv .venv
source .venv/bin/activate
```

Check for an NVIDIA GPU with `nvidia-smi`. If it prints a GPU table, install the CUDA build of PyTorch FIRST:
```
pip install torch==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121
```
Then, with or without a GPU:
```
pip install -r server/requirements.txt
```
Then confirm:
```
python -c "import torch, mediapipe; print(torch.__version__, torch.cuda.is_available(), mediapipe.__version__)"
python -m pytest -q
```
Expected: torch 2.1.0 (with `+cu121` on a GPU machine), mediapipe 0.10.21, and the tests end with `5 passed`. If any test fails, stop and show me.

## Step 3: Check every assumed setting (do not change anything yet)

Fill in this table with what you actually find on this computer, and show it to me.

| Setting | Prototype assumes | What to find | Found | Match? |
|---|---|---|---|---|
| MediaPipe version used to extract FSL-105 | 0.10.21 | Search THESIS_REPO (especially `datasets/fsl105_fresh_v1/` and `outputs/`) for JSON or YAML files that mention `mediapipe`, for example `extraction_report.json` or `*.provenance.json`. Read the `environment` entry. | | |
| Holistic settings used to extract FSL-105 | static_image_mode=False, model_complexity=1, smooth_landmarks=True, min_detection_confidence=0.5, min_tracking_confidence=0.5 | The `settings` entry in the same file. | | |
| FSL-105 video frame rate | 30 (`clip_fps` in model.yaml) | Open 5 different FSL-105 source videos and read their frame rate, e.g. with `python -c "import cv2,sys; c=cv2.VideoCapture(sys.argv[1]); print(c.get(cv2.CAP_PROP_FPS), c.get(cv2.CAP_PROP_FRAME_COUNT))" <video>` | | |
| FSL-105 video length in frames | most videos about 100 frames | The frame counts from the same command, for at least 20 videos. Give me the shortest, longest and typical value. | | |
| PyTorch version used for training | 2.1.0 | The environment that trained the model, or the run's `run_manifest.yaml`. | | |
| Thesis commit the checkpoint was trained at | the commit `multimodal/` points to (step 1) | `run_manifest.yaml` next to the checkpoint folder (two folders above the `.pt` file). | | |

If you cannot find the MediaPipe version anywhere, write "not found" and tell me which files you searched. Do not assume.

Then STOP and wait for me. I will decide what to do about each mismatch.

## Step 4: Make the labels file

The 105 sign names must be in label order: line 1 is class 0, line 105 is class 104.

Look in `THESIS_REPO/datasets/fsl105_fresh_v1/manifests/` (train.csv, val.csv, test.csv) and the rest of that dataset folder for a column or file that pairs each numeric label with its sign name (gloss). Show me the first 5 rows of the file you use and the column names.

Write `models/fsl105_labels.txt` with exactly 105 lines, one sign name per line, sorted by numeric label 0 to 104. Then check:
```
python -c "lines=open('models/fsl105_labels.txt',encoding='utf-8').read().splitlines(); print(len(lines), lines[:3], lines[-3:])"
```
Expected: 105, with no empty names and no duplicates. If the dataset has no sign names, stop and tell me.

## Step 5: Set model.yaml

Ask me which run and seed to use if I have not said (normally Run D, the best seed). Then set:

```
config: multimodal/configs/run_d_three_stream_pretrained.yaml
checkpoint: <full path to THESIS_REPO/outputs/full/runs/Run_D/seed<N>/checkpoints/best_loss.pt>
labels: models/fsl105_labels.txt
clip_fps: <the real FSL-105 frame rate from step 3>
countdown_seconds: 3
```

- Leave the checkpoint file where training wrote it and use its full path (forward slashes are fine on Windows). Do not copy it.
- If the checkpoint is from Run E, keep the Run D config line; they share one architecture.
- Show me the final model.yaml.

## Step 6: Parity check (the most important step)

Run:
```
python -m server.parity --experiment-root <THESIS_REPO> --scores <THESIS_REPO>/outputs/full/eval/Run_D/seed<N>/test_scores.pkl
```
Use the test_scores.pkl of the SAME run and seed as the checkpoint. If that file is not at that path, search for it and show me what you found.

What success looks like: a line "Model and preprocessing: X/X same top sign, X/X scores within 0.001, largest difference ...", then `PARITY OK`. If it says `PARITY FAILED`, STOP and show me the whole output.

If it passed, run it again with the source videos, which also re-extracts landmarks from a few videos and compares them with the stored arrays:
```
python -m server.parity --experiment-root <THESIS_REPO> --scores <same test_scores.pkl> --videos <folder that holds the FSL-105 source videos>
```
Show me the whole output. This part has never been run on our real data, so report exactly what it prints, including errors.

## Step 7: Start the app

```
python -m server.app
```
Open http://127.0.0.1:8000 in Chrome or Edge and allow the camera. Check and tell me:
- the yellow "Placeholder model" notice is GONE;
- clicking "Model" (top right) shows the checkpoint, seed, epoch and commits, with NO red warning line. A red line means `multimodal/` is not at the commit the checkpoint was trained with; tell me, do not fix it without asking;
- the number at the top left of the camera while nobody presses anything, which reads like "63 landmarks · 12 fps". Write down the fps.

## Step 8: Live tests (I do the signing; you record the results)

How a capture works: press Space, a 3-second countdown, then about 3.3 seconds of recording (100 frames) while the skeleton stays on the signer, then "Analysing" counts "Tracking frame N of 100", then the top five signs appear. Esc cancels.

1. Do 5 captures of signs I choose. For each, record: the sign I did, the top 5 shown, and the seconds from the end of recording to the result.
2. Known limitation to test: the live camera always records exactly 100 frames straight after the countdown. The thesis instead keeps the MIDDLE 100 frames of a longer video and adds empty (zero) frames after a shorter one. So for 3 short signs and 3 long signs, I will also record myself doing the same sign as a video file; upload each with "Recorded clip" (top right), which applies the thesis rule. Compare the live ranking with the recorded-clip ranking for each sign.
3. Note anything that lags, freezes or looks wrong.

## Final report

Give me one short report with:
1. The filled-in table from step 3, plus what we changed because of it.
2. Where the labels came from (file and column).
3. The final model.yaml.
4. The full parity output from step 6, both runs.
5. The fps from step 7 and the waiting times from step 8.
6. The live vs recorded-clip comparison from step 8.
7. Anything you were unsure about or could not find.

Do not commit or push. I will review the report first.
