// Camera, WebSocket and capture timing. The server does the recognition;
// this file only sends frames and draws what comes back.
import { useCallback, useEffect, useRef, useState } from "react";

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const socketUrl = () => `${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws`;
const SEND_WIDTH = 640;

export function useLive(info) {
  const video = useRef(null);
  const overlay = useRef(null);
  const [camera, setCamera] = useState("starting"); // starting | ok | blocked | missing
  const [socket, setSocket] = useState("connecting"); // connecting | open | closed
  const [activity, setActivity] = useState("idle"); // idle | countdown | recording | analysing
  const [count, setCount] = useState(0);
  const [sent, setSent] = useState(0);
  const [processed, setProcessed] = useState(0);
  const [tracked, setTracked] = useState(null);
  const [readout, setReadout] = useState({ points: 0, fps: 0 });
  const [aspect, setAspect] = useState(4 / 3);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  // Mutable, shared by the callbacks below without re-creating them.
  const s = useRef({ ws: null, clip: null, pending: 0, busy: false, cancel: false, last: 0, fps: 0,
                     sent: [], drawing: Promise.resolve(), canvas: document.createElement("canvas"), alive: true }).current;

  const grab = useCallback(() => {
    const v = video.current;
    s.canvas.width = SEND_WIDTH;
    s.canvas.height = Math.round((SEND_WIDTH * v.videoHeight) / v.videoWidth);
    // The frame is sent as the camera saw it. Only the on-screen view is mirrored.
    s.canvas.getContext("2d").drawImage(v, 0, 0, s.canvas.width, s.canvas.height);
    return new Promise((resolve) => s.canvas.toBlob(resolve, "image/jpeg", 0.85));
  }, [s]);

  // Preview: one frame out, wait for its landmarks, then the next. The server sets the pace.
  const preview = useCallback(async () => {
    const v = video.current;
    if (s.pending > 0 || s.ws?.readyState !== WebSocket.OPEN || !v?.videoWidth) return;
    s.pending++;
    const blob = await grab();
    if (s.ws?.readyState !== WebSocket.OPEN) return void s.pending--;
    s.ws.send(blob);
    s.sent.push(blob);
  }, [s, grab]);

  // Tracking takes about a tenth of a second, so the graph is drawn on the frame it was measured
  // from. Drawn over the live video it would always trail the hands.
  const draw = useCallback(async (message, blob) => {
    const image = blob && (await createImageBitmap(blob));
    const canvas = overlay.current;
    if (!canvas) return;
    const w = (canvas.width = canvas.clientWidth * (window.devicePixelRatio || 1));
    const h = (canvas.height = canvas.clientHeight * (window.devicePixelRatio || 1));
    const g = canvas.getContext("2d");
    const now = performance.now();
    if (s.last) s.fps = s.fps * 0.8 + (1000 / (now - s.last)) * 0.2;
    s.last = now;
    const points = [...message.manual, ...message.face].filter(([x, y]) => x !== 0 || y !== 0).length;
    setReadout({ points, fps: Math.round(s.fps) });
    if (!image) return;
    g.drawImage(image, 0, 0, w, h);
    image.close();
    const scale = w / 420; // marks grow with the stage, so they still read on a projector
    const seen = ([x, y]) => x !== 0 || y !== 0;
    const layers = [[message.manual, info.manual_edges, 2.6], [message.face, info.face_edges, 1.3]];
    g.lineWidth = 1.5 * scale;
    g.strokeStyle = "rgba(255,255,255,0.92)";
    g.shadowColor = "rgba(0,0,0,0.4)";
    g.shadowBlur = 2 * scale;
    for (const [points, edges] of layers) {
      g.beginPath();
      for (const [a, b] of edges) {
        if (!seen(points[a]) || !seen(points[b])) continue;
        g.moveTo(points[a][0] * w, points[a][1] * h);
        g.lineTo(points[b][0] * w, points[b][1] * h);
      }
      g.stroke();
    }
    // White lines, blue joints ringed white: the user's choice after trying blue lines and all white.
    g.shadowBlur = 0;
    g.fillStyle = getComputedStyle(canvas).getPropertyValue("--mark");
    g.strokeStyle = "#fff";
    g.lineWidth = 0.5 * scale;
    for (const [points, , radius] of layers) {
      for (const [index, point] of points.entries()) {
        if (!seen(point)) continue;
        // Nodes 0-12 of the manual graph are the body; the 42 hand joints sit close together, so they are smaller.
        const size = points.length === 55 && index > 12 ? 1.9 : radius;
        g.beginPath();
        g.arc(point[0] * w, point[1] * h, size * scale, 0, Math.PI * 2);
        g.fill();
        g.stroke();
      }
    }
  }, [info, s]);

  const connect = useCallback(() => {
    if (!s.alive) return;
    const ws = new WebSocket(socketUrl());
    s.ws = ws;
    ws.onopen = () => { s.pending = 0; s.sent = []; setSocket("open"); preview(); };
    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      if (message.type === "landmarks") {
        s.pending = Math.max(0, s.pending - 1);
        const blob = s.sent.shift();
        s.drawing = s.drawing.then(() => draw(message, blob)); // one at a time, in order
        setTracked(message.tracked);
        preview();
      }
    };
    ws.onclose = () => {
      if (overlay.current) overlay.current.width = 0; // back to the plain camera view
      setSocket("closed");
      setTimeout(connect, 2000);
    };
  }, [s, preview, draw]);

  const openCamera = useCallback(async () => {
    setCamera("starting");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: false, video: { width: { ideal: 960 }, height: { ideal: 720 }, facingMode: "user" } });
      if (!s.alive) return stream.getTracks().forEach((track) => track.stop());
      video.current.srcObject = stream;
      await video.current.play();
      setAspect(video.current.videoWidth / video.current.videoHeight);
      setCamera("ok");
      preview();
    } catch (problem) {
      setCamera(problem.name === "NotFoundError" || problem.name === "OverconstrainedError" ? "missing" : "blocked");
    }
  }, [s, preview]);

  useEffect(() => {
    s.alive = true;
    openCamera();
    connect();
    return () => {
      s.alive = false;
      s.ws?.close();
      video.current?.srcObject?.getTracks().forEach((track) => track.stop());
    };
  }, [s, openCamera, connect]);

  // Ends a capture, finished or not. Closing its connection makes the server drop the clip.
  const stop = useCallback(() => {
    const clip = s.clip;
    s.clip = null;
    clip?.close();
    s.busy = false;
    setActivity("idle");
  }, [s]);

  const capture = useCallback(async () => {
    if (s.busy || s.ws?.readyState !== WebSocket.OPEN || !video.current?.videoWidth) return;
    s.busy = true;
    s.cancel = false;
    setResult(null);
    setError(null);
    setSent(0);
    setProcessed(0);
    setActivity("countdown");
    // The clip gets its own connection, so its own tracker on the server: the live skeleton goes on
    // over the main one while the recorded frames are tracked in order, as a dataset video is.
    const clip = (s.clip = new WebSocket(socketUrl()));
    const opened = new Promise((resolve) => { clip.onopen = clip.onerror = resolve; });
    clip.onmessage = (event) => {
      const message = JSON.parse(event.data);
      if (message.type === "landmarks") setProcessed(message.captured ?? 0);
      else if (message.type === "result" && s.clip === clip) { setResult(message); stop(); }
    };
    clip.onclose = () => {
      if (s.clip !== clip) return; // closed on purpose
      setError("The connection to the recogniser was lost. Capture again.");
      stop();
    };
    for (let n = info.countdown_seconds; n > 0; n--) {
      setCount(n);
      await sleep(1000);
      if (s.cancel || s.clip !== clip) return stop();
    }
    await opened;
    if (clip.readyState !== WebSocket.OPEN) return stop();
    clip.send("start");
    setActivity("recording");
    // Frame i is taken at start + i / clip_fps, so a clip always spans the same time as a training video.
    // Each frame goes to the server as soon as it is taken, so tracking starts while the person signs.
    const interval = 1000 / info.clip_fps;
    const start = performance.now();
    for (let i = 0; i < info.frames; i++) {
      await sleep(Math.max(0, start + i * interval - performance.now()));
      const blob = await grab();
      if (s.cancel || s.clip !== clip) return stop();
      clip.send(blob);
      setSent(i + 1);
    }
    setActivity("analysing");
  }, [s, info, grab, stop]);

  const cancel = useCallback(() => { if (s.busy && !s.uploading) s.cancel = true; }, [s]);
  useEffect(() => () => s.clip?.close(), [s]); // leaving the page ends a capture

  const upload = useCallback(async (file) => {
    if (s.busy || !file) return;
    s.busy = s.uploading = true;
    setResult(null);
    setError(null);
    setSent(0);
    setProcessed(0);
    setActivity("analysing");
    try {
      const body = new FormData();
      body.append("file", file);
      const reply = await fetch("/api/predict-video", { method: "POST", body });
      if (!reply.ok) throw new Error((await reply.json()).detail);
      setResult({ ...(await reply.json()), clip: file.name });
    } catch (problem) {
      setError(problem.message || "The clip could not be analysed.");
    }
    s.busy = s.uploading = false;
    setActivity("idle");
  }, [s]);

  return { video, overlay, camera, socket, activity, count, sent, processed, tracked, readout, aspect,
           result, error, capture, cancel, upload, openCamera };
}
