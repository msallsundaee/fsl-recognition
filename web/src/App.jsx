import { useEffect, useRef, useState } from "react";
import { useLive } from "./live.js";

const MODEL_NAME = "MFT-GCN";
const score = (value) => value.toFixed(2);

export default function App() {
  const [info, setInfo] = useState(null);
  const [unreachable, setUnreachable] = useState(false);

  useEffect(() => {
    fetch("/api/info").then((reply) => reply.json()).then(setInfo).catch(() => setUnreachable(true));
  }, []);

  if (unreachable) {
    return (
      <main className="lone">
        <p className="headline">The recognition server is not running.</p>
        <p className="detail">Start it from the project folder with <code>python -m server.app</code>, then reload this page.</p>
      </main>
    );
  }
  return info ? <Screen info={info} /> : <main className="lone"><p className="detail">Loading the model…</p></main>;
}

function Screen({ info }) {
  const live = useLive(info);
  const file = useRef(null);
  const [theme, setTheme] = useState(document.documentElement.dataset.theme);
  const { activity, camera, socket, result } = live;
  const ready = camera === "ok" && socket === "open";
  const capturing = activity === "countdown" || activity === "recording";

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("theme", theme);
  }, [theme]);

  useEffect(() => {
    const onKey = (event) => {
      if (event.code === "Escape") live.cancel();
      // A focused button or field keeps Space for itself.
      if (event.code !== "Space" || event.target.closest("button, input, [popover]")) return;
      event.preventDefault();
      if (activity === "idle") live.capture();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [live, activity]);

  const seconds = (info.frames / info.clip_fps).toFixed(1);
  const progress = activity === "recording" ? live.sent / info.frames
    : activity === "analysing" && live.sent ? 1 : 0;

  return (
    <>
      <header>
        <h1>FSL Sign Recognition</h1>
        <span className="model">{MODEL_NAME}</span>
        {info.placeholder && <p className="notice">Placeholder model. Predictions are not real.</p>}
        {/* a clicked link lets go of the keyboard, so Space goes back to starting a capture */}
        <nav onPointerUp={(event) => event.target.blur()}>
          <button className="link" onClick={() => file.current.click()} disabled={activity !== "idle"}>Recorded clip</button>
          <button className="link" popovertarget="model">Model</button>
          <button className="link" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
            {theme === "dark" ? "Light" : "Dark"}
          </button>
        </nav>
        <input ref={file} type="file" accept="video/*" hidden
               onChange={(event) => { live.upload(event.target.files[0]); event.target.value = ""; }} />
      </header>

      <ModelDetails info={info} seconds={seconds} />

      <main>
        <section className="capture" aria-label="Camera">
          <div className="stage" style={{ "--aspect": live.aspect }} data-activity={activity}>
            <video ref={live.video} muted playsInline />
            <canvas ref={live.overlay} aria-hidden="true" />
            {camera === "ok" && socket === "open" && (
              <p className="readout mono">
                {activity === "recording" ? `frame ${live.sent} / ${info.frames}`
                  : `${live.readout.points} landmarks · ${live.readout.fps} fps`}
              </p>
            )}
            {activity === "countdown" && <p className="count" aria-live="assertive">{live.count}</p>}
            {progress > 0 && (
              <div className="progress" role="progressbar" aria-label="Capture progress"
                   aria-valuenow={Math.round(progress * 100)} aria-valuemin={0} aria-valuemax={100}>
                <i style={{ width: `${progress * 100}%` }} />
              </div>
            )}
            {ready && activity === "idle" && <Guidance tracked={live.tracked} />}
            <StageMessage camera={camera} socket={socket} retry={live.openCamera} pick={() => file.current.click()} />
          </div>
          <Tracking tracked={ready ? live.tracked : null} />
        </section>

        <section className="result" aria-label="Result">
          <Outcome info={info} live={live} seconds={seconds} />
          <button className={capturing ? "primary quiet" : "primary"} disabled={!ready || activity === "analysing"}
                  onClick={capturing ? live.cancel : live.capture}>
            {capturing ? "Cancel" : activity === "analysing" ? "Analysing…" : "Capture a sign"}
            {activity !== "analysing" && <kbd>{capturing ? "Esc" : "Space"}</kbd>}
          </button>
          <p className="pipeline">
            MediaPipe Holistic → {info.frames} frames → joint · bone · face → {MODEL_NAME}
          </p>
        </section>
      </main>
    </>
  );
}

function StageMessage({ camera, socket, retry, pick }) {
  const messages = {
    starting: ["Starting the camera…", "Allow camera access if the browser asks."],
    blocked: ["The camera is blocked.", "Allow camera access for this page in the address bar, then try again."],
    missing: ["No camera was found.", "Connect a webcam, then try again."],
  };
  if (camera !== "ok") {
    const [headline, detail] = messages[camera];
    return (
      <div className="message">
        <p className="headline">{headline}</p>
        <p className="detail">{detail}</p>
        {camera !== "starting" && (
          <p className="actions">
            <button className="secondary" onClick={retry}>Try again</button>
            <button className="secondary" onClick={pick}>Use a recorded clip</button>
          </p>
        )}
      </div>
    );
  }
  if (socket !== "open") {
    return (
      <div className="message veil">
        <p className="headline">{socket === "connecting" ? "Connecting…" : "Lost the recognition server."}</p>
        {socket === "closed" && <p className="detail">Check that <code>python -m server.app</code> is still running. Reconnecting.</p>}
      </div>
    );
  }
  return null;
}

// One quiet line on the camera picture, only while there is nothing, or not enough, to track.
function Guidance({ tracked }) {
  if (!tracked) return <div className="progress busy" role="status" aria-label="Starting the tracker"><i /></div>;
  const hands = tracked.left_hand || tracked.right_hand;
  const text = !hands && !tracked.body && !tracked.face ? "No one in view. Step in front of the camera."
    : !hands ? "Raise your hands into view." : null;
  // keyed by the text, so a single dropped frame never flashes it (it fades in after a pause)
  return text && <p className="hint" key={text} role="status"><i />{text}</p>;
}

function Tracking({ tracked }) {
  const hands = tracked ? Number(tracked.left_hand) + Number(tracked.right_hand) : 0;
  const parts = [
    ["Hands", "42 points", hands === 2 ? "Tracked" : hands === 1 ? "One hand" : "Not found", hands === 2 ? "on" : hands ? "part" : "off"],
    ["Body", "13 points", tracked?.body ? "Tracked" : "Not found", tracked?.body ? "on" : "off"],
    ["Face", "29 points", tracked?.face ? "Tracked" : "Not found", tracked?.face ? "on" : "off"],
  ];
  return (
    <dl className="tracking">
      {parts.map(([name, points, state, level]) => (
        <div key={name}>
          <dt>{name} <span>· {points}</span></dt>
          <dd data-level={tracked ? level : "idle"}>{tracked ? state : "Waiting"}</dd>
        </div>
      ))}
    </dl>
  );
}

function Outcome({ info, live, seconds }) {
  const { activity, result, error } = live;
  if (activity === "countdown") return <Status headline="Get ready" detail={`Signing starts in ${live.count}.`} />;
  if (!result) {
    if (activity === "recording") return <Status headline="Recording" detail="Sign now. A guess appears while you sign." />;
    if (activity === "analysing") return <Status headline="Analysing" detail={live.sent ? `Tracking frame ${live.processed} of ${info.frames}.` : "Reading the clip."} />;
    if (error) return <Status headline="That did not work" detail={error} />;
    return <Status headline="Ready"
                   detail={`Press Space, wait for the count of ${info.countdown_seconds}, then sign once. A capture lasts ${seconds} seconds.`} />;
  }

  const [first, ...others] = result.top;
  const enough = result.frames * 0.6;
  // A live guess reads the last 100 frames, some from before the count ended, so only a final result is judged.
  const lost = result.live ? null
    : result.hand_frames < enough
      ? (result.hand_frames ? `Hands were tracked in only ${result.hand_frames} of ${result.frames} frames` : "No hands were tracked")
    : result.face_frames < enough
      ? (result.face_frames ? `The face was tracked in only ${result.face_frames} of ${result.frames} frames` : "No face was tracked")
    : null;
  const source = result.live ? `Live, frame ${live.processed} of ${info.frames}`
    // A long file name is cut so the line stays on one row and the button does not move.
    : result.clip ? `From ${result.clip.length > 28 ? `${result.clip.slice(0, 27)}…` : result.clip}`
    : `Ranked first of ${info.classes} signs`;
  return (
    <div className="outcome" aria-live="polite">
      {/* keyed by the sign, so it resolves again only when the top sign changes */}
      <p className={lost ? "sign quiet" : "sign"} key={first.sign} data-long={first.sign.length > 12 || undefined}>{first.sign}</p>
      {lost
        ? <p className="rank poor">{lost}, so this ranking is unreliable. Capture again with your hands and face in view.</p>
        : <p className="rank">{source} · model score <span className="mono">{score(first.score)}</span></p>}
      <ol className="others">
        {others.map((item, index) => (
          <li key={item.sign}><span className="n">{index + 2}</span><span>{item.sign}</span><span className="mono">{score(item.score)}</span></li>
        ))}
      </ol>
      {!lost && (
        <p className="facts">
          {!result.live && `Hands tracked in ${result.hand_frames} of ${result.frames} frames, face in ${result.face_frames}. `}
          Scores rank the signs; they are not confidence.
        </p>
      )}
    </div>
  );
}

function Status({ headline, detail }) {
  return (
    <div className="outcome" aria-live="polite">
      <p className="sign quiet">{headline}</p>
      <p className="rank">{detail}</p>
    </div>
  );
}

function ModelDetails({ info, seconds }) {
  const short = (value) => (value ? String(value).slice(0, 12) : "not recorded");
  const rows = info.placeholder
    ? [["Weights", "Random (placeholder)"], ["Architecture", info.config]]
    : [["Checkpoint", info.checkpoint], ["Configuration", info.config], ["Seed", info.seed ?? "not recorded"],
       ["Selected epoch", info.epoch ?? "not recorded"], ["Checkpoint hash", short(info.checkpoint_sha256)],
       ["Trained at commit", short(info.trained_commit)], ["Running commit", short(info.code_commit)]];
  rows.push(["Classes", info.classes], ["Clip", `${info.frames} frames at ${info.clip_fps} fps (${seconds} s)`],
            ["Device", info.device], ["Sign names", info.named ? "Loaded" : "Not set, shown as class numbers"]);
  return (
    <div id="model" popover="auto" className="details">
      <h2>{info.placeholder ? "Placeholder model" : info.experiment}</h2>
      {info.placeholder && <p>No trained checkpoint is set in model.yaml, so the network has random weights. Everything else runs as it will with the trained model.</p>}
      {info.warnings.map((warning) => <p className="poor" key={warning}>{warning}</p>)}
      <dl>
        {rows.map(([name, value]) => <div key={name}><dt>{name}</dt><dd>{value}</dd></div>)}
      </dl>
    </div>
  );
}
