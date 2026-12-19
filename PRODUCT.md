# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Python server (FastAPI, PyTorch, MediaPipe Holistic) that also serves a small React page built with Vite to static files. Plain CSS, no CDN, no second server. Chosen with the user on 2026-12-19; Next.js was considered and declined.

## Users

A five-person undergraduate thesis team (USTP CITC) and their defense panel. At the final defense one team member performs signs at a laptop while the panel watches a projected screen. Assumed from an unclear answer: confirm with the team. Panelists are computing faculty, not sign-language experts.

## Product Purpose

A live demonstration of the thesis model (MFT-GCN, a three-stream graph network over manual joint, bone and facial landmarks). A signer performs one Filipino Sign Language sign in front of a webcam and the screen shows the predicted sign with ranked alternatives. Success: the panel sees the evaluated model work on a live person, and can tell exactly which model is running.

## Positioning

The demo runs the same landmark extraction, preprocessing and model code as the evaluated experiments (imported from the thesis code repository, not reimplemented), and a parity check ties its output to the saved test scores.

## Operating Context

- A defense room: one laptop, a webcam, a projector, room lighting that cannot be controlled, no reliable internet.
- A capture is one sign: a short countdown, then a fixed window of 100 frames, tracked in order by a tracker of its own while the live skeleton stays on the signer, then one prediction.
- A recorded-clip upload is the fallback when the camera or lighting fails.
- Built on a Mac with a placeholder model; the trained checkpoint is set in `model.yaml` on a teammate's Windows computer.

## Capabilities and Constraints

- Isolated signs only, 105 classes (FSL-105). No continuous recognition, sentence translation or sign-boundary detection.
- Scores are ranking aids. They are never called confidence or probability of being correct.
- When no trained checkpoint is set, a permanent notice says the predictions are not real.
- Live accuracy on new signers and rooms is unmeasured; the screen never quotes the test-set accuracy as live accuracy.
- Sign names come from a label file; until it is supplied, signs show as "Class 0" to "Class 104".
- Undecided: the final on-screen name. Working title "FSL Sign Recognition", with the model name MFT-GCN.

## Evidence on Hand

- Thesis manuscript scope section (isolated FSL recognition, 105 classes).
- Evaluated results exist for Run E (three streams, random initialization) and Run H (reference). The proposed Run D is not trained yet. No checkpoint, dataset or sign-name list is on the build machine.
- No user testing with Deaf signers has been done; do not imply it.

## Product Principles

1. The demo is the evaluated model, provably: show which run, seed and checkpoint is loaded.
2. Never claim more than the thesis measured.
3. A capture that went badly (hands or face not tracked) must be visible as such, not hidden behind a prediction.
4. One person must be able to run it from the keyboard while facing a camera.

## Accessibility & Inclusion

All feedback is visual; nothing depends on sound. Readable from across a room on a projector: large type and strong contrast. Full keyboard control. The manuscript does not name Deaf users as the audience, so the interface makes no claim about who it is for.
