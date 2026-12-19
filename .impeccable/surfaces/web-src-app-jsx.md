---
version: 1
slug: "web-src-app-jsx"
primary_target: "web/src/App.jsx"
related_targets: []
---

# Surface brief: live recognition screen (web/src/App.jsx)

Scope: the single screen of the prototype. Mode: Operate.
Audience and job: one team member signs at a laptop while a defense panel of computing faculty watches a projector. Task: capture one sign, read the ranked result, repeat. Constraints: offline, placeholder model until a checkpoint is set, scores never called confidence.
Default theme: dark (the user's choice), with a light switch in the header.

## Direction contract

THESIS: Nothing on screen but the camera, the sign and one button; the tracked landmark graph is the only technical thing shown. Refuses the dark neon computer-vision dashboard of stacked cards.

OWN-WORLD: White ground, near-black ink, one blue for the single action and the landmark points; the graph's lines are white (the user found blue lines too much), hairline grey rules, a pill button, a 22px-radius camera stage. System sans (SF, Inter elsewhere); monospace only for measured numbers. A black variant swaps the ground and makes the button light.

STORY: The panel sees a person tracked as a graph, sees one large sign name arrive after each capture, and can read which model produced it. They understand the result is a ranking, not a confidence.

FIRST VIEWPORT: 56px header (title, model name, placeholder notice, Recorded clip, Model). Left 57%: camera stage with the model's own graph drawn over it, a small measurement readout, a 4px capture progress line, and a three-part tracking row beneath. Right: the sign at 6rem, one line of rank and score, four ranked rows, the capture pill button, one pipeline line.

FORM: plain modern product interface. seed: none (pinned) — "it needs to be clean and it's just too much right now", "it needs to be like the Apple branding", "it also needs to be like computer vision based".

Signature interaction: Space starts a count, then the stage's progress line fills across exactly 100 frames while the graph stays on the signer; then the recorded frames replay with their graph as they are tracked, and the sign appears. Motion grammar: state changes only, 200ms; one authored moment when the sign name resolves from blur.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
