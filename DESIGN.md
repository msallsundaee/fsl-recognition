---
name: FSL Sign Recognition
description: A camera, one sign name and one button, built to be read from a projector.
colors:
  bg: "#ffffff"
  panel: "#f5f5f7"
  stage: "#e8e8ed"
  ink: "#1d1d1f"
  mute: "#6e6e73"
  line: "#d2d2d7"
  blue: "#0071e3"
  mark: "#0071e3"
  action: "#0071e3"
  action-hover: "#0077ed"
  action-ink: "#ffffff"
  ok: "#1e9e57"
  part: "#b26a00"
  bad: "#b3261e"
  notice-bg: "#fff4ce"
  notice: "#6b4e00"
  bg-dark: "#000000"
  panel-dark: "#1d1d1f"
  stage-dark: "#1d1d1f"
  ink-dark: "#f5f5f7"
  mute-dark: "#a1a1a6"
  line-dark: "#424245"
  blue-dark: "#2997ff"
  mark-dark: "#2997ff"
  action-dark: "#f5f5f7"
  action-hover-dark: "#ffffff"
  action-ink-dark: "#000000"
  ok-dark: "#30d158"
  part-dark: "#ffd60a"
  bad-dark: "#ff6961"
  notice-bg-dark: "#3a2f0b"
  notice-dark: "#ffd60a"
typography:
  display:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Inter Variable', 'Segoe UI', sans-serif"
    fontSize: "6rem"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "-0.035em"
  display-long:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Inter Variable', 'Segoe UI', sans-serif"
    fontSize: "3.5rem"
    fontWeight: 600
    lineHeight: 1.05
    letterSpacing: "-0.025em"
  headline:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Inter Variable', 'Segoe UI', sans-serif"
    fontSize: "1.5rem"
    fontWeight: 600
    lineHeight: 1.47
    letterSpacing: "-0.015em"
  title:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Inter Variable', 'Segoe UI', sans-serif"
    fontSize: "1.3125rem"
    fontWeight: 500
    lineHeight: 1.47
  body:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Inter Variable', 'Segoe UI', sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.47
  label:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Inter Variable', 'Segoe UI', sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.47
  caption:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Inter Variable', 'Segoe UI', sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.47
  mono:
    fontFamily: "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"
    fontSize: "1.1875rem"
    fontWeight: 400
    lineHeight: 1.47
    fontFeature: "'tnum'"
rounded:
  hairline: "2px"
  chip: "0.375rem"
  popover: "1.125rem"
  stage: "1.375rem"
  pill: "980px"
spacing:
  inline: "0.75rem"
  row: "0.8rem"
  section: "1.375rem"
  gutter-narrow: "1.25rem"
  gutter: "2.75rem"
  column-gap: "4rem"
components:
  button-primary:
    backgroundColor: "{colors.action}"
    textColor: "{colors.action-ink}"
    typography: "{typography.title}"
    rounded: "{rounded.pill}"
    padding: "1rem 1.75rem"
    width: "100%"
  button-primary-hover:
    backgroundColor: "{colors.action-hover}"
  button-primary-disabled:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.mute}"
  button-primary-quiet:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
  button-primary-quiet-hover:
    backgroundColor: "{colors.line}"
  button-secondary:
    backgroundColor: "{colors.bg}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "0.5rem 1.125rem"
  link:
    textColor: "{colors.mute}"
    typography: "{typography.body}"
    padding: "0.25rem 0"
  link-hover:
    textColor: "{colors.ink}"
  notice:
    backgroundColor: "{colors.notice-bg}"
    textColor: "{colors.notice}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    padding: "0.25rem 0.875rem"
  readout:
    backgroundColor: "{colors.bg}"
    textColor: "{colors.mute}"
    typography: "{typography.caption}"
    rounded: "{rounded.pill}"
    padding: "0.3rem 0.8rem"
  stage:
    backgroundColor: "{colors.stage}"
    rounded: "{rounded.stage}"
  popover:
    backgroundColor: "{colors.bg}"
    textColor: "{colors.ink}"
    rounded: "{rounded.popover}"
    padding: "1.5rem"
    width: "27rem"
  keycap:
    typography: "{typography.label}"
    rounded: "{rounded.chip}"
    padding: "1px 0.625rem"
---

# Design System: FSL Sign Recognition

## Overview

**Creative North Star: "The Quiet Instrument"**

One screen that behaves like a measuring instrument with its casing removed: a camera, the name of one sign, one button. The only technical thing on show is the thing being measured, the tracked landmark graph drawn over the signer. Everything else is plain product interface in the manner the user asked for ("clean", "like the Apple branding", "computer vision based"): a white ground, near-black ink, grey hairlines, pill controls and one blue.

The page is flat and unboxed. Regions are separated by space and by 1px rules, not by cards. Two things are allowed to be large: the camera stage and the sign name. Everything else is small, grey and quiet so the room reads the answer first. It is built for a projector and a back row, so the whole scale steps up on wide screens and states are carried by shape as well as colour.

Dark is the default (the user's choice). A light variant is switchable from the header; relative to light, dark swaps the ground and ink, lifts the blue, and turns the action button light instead of blue. The system explicitly rejects the dark neon computer-vision dashboard of stacked cards.

**Key Characteristics:**
- Two large things (stage, sign name); everything else small and grey.
- One blue, spent on the action and on what the camera tracks.
- Hairline rules and space instead of cards.
- Pills for controls and notices; one large-radius stage.
- Monospace for instrument readings only.
- Sized for a projector: the root font steps to 118.75% above 106rem.

## Colors

A neutral white-and-ink ground with one blue, plus three small status hues and one amber notice. Dark values are the `-dark` tokens in the frontmatter; they replace the same-named light token under `:root[data-theme="dark"]`.

### Primary
- **Signal Blue** (`blue`, `mark`, `action`): three tokens with one light value. `action` fills the capture button. `mark` draws the landmark points, the capture progress line and the recording ring around the stage. `blue` is the focus ring and the text selection tint (28% mix). In dark, `blue` and `mark` lift to a brighter blue and `action` leaves blue altogether.
- **Action Hover** (`action-hover`): the capture button on hover, one step lighter.

### Secondary
- **Tracked Green** (`ok`): the filled dot for a fully tracked body part.
- **Partial Amber** (`part`): the half-filled dot when one hand of two is tracked.
- **Lost Red** (`bad`): the hollow dot for a part not found, and the text of an unreliable-capture warning.
- **Notice Amber** (`notice` on `notice-bg`): the permanent placeholder-model pill in the header. Nothing else uses it.

### Neutral
- **Ground** (`bg`): page, popover, secondary button and readout pill.
- **Panel** (`panel`): inline code, the disabled button and the quiet (Cancel) button.
- **Stage** (`stage`): the camera stage before video arrives and behind stage messages.
- **Ink** (`ink`): all primary text.
- **Mute** (`mute`): every secondary line, label, score and idle state.
- **Line** (`line`): 1px rules, the header border, the popover border, idle dot outlines.
- **Action Ink** (`action-ink`): text on the capture button.

### Named Rules
**The One Blue Rule.** Blue means "the action" or "what the camera is tracking" and nothing else. Cancel is not the action, so it is never blue.

**The Over-Video Rule.** Marks drawn on top of the camera image do not theme: the landmark graph has white edges and `mark` blue points ringed white (the user's choice), the countdown numeral is white, the progress track is 50% white. The camera picture is the same in both themes, so its overlay is too.

**The Light Button Rule.** In the dark theme the capture button is light (`action-dark`) with black text, not blue. Blue in dark belongs only to tracking marks and focus.

## Typography

**Display Font:** the system sans (SF via `-apple-system`), with Inter Variable bundled as the fallback where SF is absent, then Segoe UI
**Body Font:** the same stack
**Label/Mono Font:** `ui-monospace`, SF Mono, Menlo, Consolas, with tabular numerals

**Character:** One family at two weights of emphasis, 600 for the things to read first and 400 for the rest, with 500 on controls. Contrast comes from size, not from a second face: the sign name is roughly six times the body.

### Hierarchy
- **Display** (600, `min(6rem, 15cqi)`, 1, -0.035em): the sign name, or the state word that stands in its place ("Ready", "Recording"), set in `mute` when it is a state or an unreliable result. Sized against the result column, not the viewport.
- **Display, long** (600, `min(3.5rem, 9cqi)`, 1.05, -0.025em): the same slot when the name is longer than 12 characters, balanced over at most two lines.
- **Headline** (600, 1.5rem, -0.015em): stage messages. The ranked alternatives use the same size at 400.
- **Title** (500, 1.3125rem): the capture button; at 600 with -0.01em it is the popover heading. Tracking states sit just under it (600, 1.25rem).
- **Body** (400, 1.0625rem, 1.47): default text, header title (600), header links, the rank line.
- **Label** (400, 0.9375rem): the facts line, popover rows, keycaps; 500 in the notice pill.
- **Caption** (400, 0.875rem): tracking labels, the pipeline line, the stage readout.
- **Mono** (400, tabular): model scores (1.1875rem beside a row, inline in the rank line) and the stage readout (0.875rem).

### Named Rules
**The Instrument Reading Rule.** Monospace marks a value the machine measured: a score, a frame count, a landmark count, a frame rate. Inline code for a command the operator types is the only other use. Prose, labels and names are never mono.

**The One Loud Line Rule.** Only the display slot is large. Nothing else on the page exceeds 1.5rem except the countdown numeral inside the stage (600, 9rem).

## Layout

A 3.5rem header over a two-column main: camera left, result right, at `1.3fr / 1fr` with a 4rem gap, capped at 100rem and centred, with 2.75rem side gutters and 2.25rem above. Columns align to the top.

The stage takes its column's width unless that would push the tracking row off a short screen: its width is `min(100%, (100vh - 14rem) × aspect)`, at the camera's own aspect ratio. A three-part tracking row sits 1.375rem beneath it.

The result column is a size container. The outcome block reserves 31.75rem and the display slot 7.5rem, bottom-aligned, so the capture button stays in one place across every state. The button, then one pipeline line, close the column.

- **Rhythm:** 1.375rem between a region and its footnote row, 1.5rem above the button, 0.8rem inside ranked rows, 0.75rem between inline items.
- **Narrow (below 60rem):** one column, 2rem gap, 1.25rem gutters, stage at full width, the reserved outcome height released, the notice pill wrapping to its own line.
- **Projector (above 106rem):** the root font size becomes 118.75%, so every rem value above scales together. Sizes are written in rem for this reason.

**The Still Button Rule.** The capture button never moves when a result arrives or a name wraps. Reserve height for content; do not let content push the control.

## Elevation & Depth

Flat. Surfaces sit on the ground with no shadow, and depth between regions is a 1px `line` rule or the tonal step from `bg` to `panel` to `stage`.

### Shadow Vocabulary
- **Popover** (`box-shadow: 0 12px 40px rgba(0, 0, 0, 0.14)`; `rgba(0, 0, 0, 0.6)` in dark): the Model details popover only, the one surface that floats above the page.
- **Legibility over video** (`text-shadow: 0 4px 24px rgba(0, 0, 0, 0.45)` on the countdown; a 35% black blur under landmark edges): keeps white marks readable on an uncontrolled camera image. Not elevation.

### Named Rules
**The One Floating Surface Rule.** A shadow means "this is temporarily above the page". Only the popover qualifies.

## Shapes

Three shapes carry the system. Controls and status pills are full pills (980px). The camera stage is one large soft rectangle (1.375rem) that clips the video. The popover is slightly tighter (1.125rem), and small inline chips, code and keycaps, are tighter again (0.375rem). The progress line is a 4px bar with 2px ends.

Borders are 1px `line` hairlines: under the header, above each ranked row and popover row, between tracking cells, around the secondary button and the popover. The only heavier strokes are 3px and blue: the focus ring and the recording ring, both offset 3px outside the element.

Tracking state is a 0.5rem round dot with a 2px outline: filled when tracked, half-filled when partial, hollow when lost or idle.

## Components

### Buttons
Calm, full-width and singular: one primary per screen.
- **Shape:** full pill (980px).
- **Primary:** `action` fill, `action-ink` text, 1rem by 1.75rem padding, title type. Label on the left, a keycap naming its shortcut on the right.
- **Hover / Active / Focus:** fill moves to `action-hover` over 200ms; press scales to 0.985 over 120ms; focus is the 3px blue ring.
- **Disabled:** `panel` fill, `mute` text, no keycap while analysing.
- **Quiet (Cancel):** the same pill in `panel` with `ink` text, `line` on hover. It replaces the primary during a capture.
- **Secondary:** small pill, `bg` fill, 1px `line` border that darkens to `mute` on hover. Appears only inside stage messages as a recovery action.

### Keycap
The shortcut that triggers a control, shown inside it: 1px border in the current text colour, 0.375rem radius, label type, 80% opacity.

### Navigation
Header links are plain text buttons in `mute` that turn `ink` on hover over 200ms, 1.75rem apart, pushed to the right edge. No underline, no fill, no icons. Disabled links drop to 45% opacity. The header itself is the title (600), the model name in `mute`, the notice pill, then the links, over a 1px rule.

### Notice Pill
A permanent amber pill in the header (`notice` on `notice-bg`, 500, label type). Used for one standing fact about the session, not for transient feedback.

### Camera Stage
The signature component. A `stage`-coloured rounded rectangle that clips a mirrored video with a canvas over it.
- **Landmark graph:** white edges over a soft dark shadow, `mark` blue points ringed white; body points larger than hand and face points. Each graph is drawn on the camera frame it was measured from, so it stays on the hands. Line weights and radii scale with the stage width so the graph reads on a projector.
- **Guidance:** a `bg` pill at the bottom left of the stage, sans label size, with a small `mute` dot that pulses; shown only while idle and nothing (or no hand) is tracked, after a 700ms wait. Before the first tracking result the progress track shows a sliding segment instead.
- **Readout:** a small `bg` pill at the top left, mono caption in `mute`, showing landmark count and frame rate, or the frame counter while recording.
- **Countdown:** a single white numeral centred on the video.
- **Progress line:** 4px, inset 1.125rem from the sides and 1rem from the bottom, `mark` on a 50% white track, filling linearly.
- **Recording:** a 3px `mark` ring appears around the stage, offset 3px.
- **Messages:** a headline and one `mute` detail line centred on the stage ground, opaque when there is no camera, a 90% veil when the server connection drops.

### Tracking Row
Three equal cells under the stage, split by 1px vertical rules. Each has a caption label with its point count and a state line (600, 1.25rem) led by the state dot. Idle and lost states are set in `mute`.

### Ranked Result
The display line, one `mute` rank line with the score in mono, then alternatives as rows: rank number in `mute`, name at headline size, score in mono `mute` at the right, a 1px rule above each. A `mute` facts line closes it. When tracking was poor the display turns `mute` and the rank line becomes a `bad`-coloured warning.

**Motion.** When a new top sign arrives it resolves from a 14px blur over 520ms (`cubic-bezier(0.16, 1, 0.3, 1)`), and the alternatives follow at 420ms, staggered 50ms from 120ms. This is the only authored animation and it is off under reduced motion. All other motion is a colour or border transition on a state change.

### Model Popover
A native popover anchored under the header at the right: `bg`, 1px `line` border, 1.125rem radius, 1.5rem padding, the popover shadow. A title, optional `mute` or `bad` notes, then label and value rows in a 9.5rem / 1fr grid divided by rules.

## Do's and Don'ts

### Do:
- **Do** keep one primary pill per screen and put its keyboard shortcut inside it as a keycap.
- **Do** spend blue only on the action, the landmark points and capture marks (progress, recording ring, focus).
- **Do** separate regions with space and 1px `line` rules.
- **Do** carry state with shape as well as colour: filled, half-filled and hollow dots.
- **Do** write sizes in rem so the projector step above 106rem scales everything together.
- **Do** reserve height for content that changes so the button stays still.
- **Do** set measured values in mono with tabular numerals.
- **Do** keep marks over the camera image white and blue in both themes.

### Don't:
- **Don't** build the dark neon computer-vision dashboard of stacked cards. The dark theme is a black ground with the same restraint, not a glow.
- **Don't** box regions in cards. The stage and the popover are the only contained surfaces.
- **Don't** add a shadow to anything but the popover.
- **Don't** make Cancel, a link or a status blue.
- **Don't** add a second large line of type beside the sign name.
- **Don't** show tracking state by colour alone.
- **Don't** animate anything on the page except the sign resolving and state transitions, and not at all under reduced motion.
