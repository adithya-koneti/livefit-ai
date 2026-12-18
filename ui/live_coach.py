import json

import streamlit.components.v1 as components


_LIVE_COACH_HTML = r"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
    :root {
        color-scheme: light;
        --surface: #fcfdf9;
        --surface-soft: #f1f5ee;
        --text: #1b2b21;
        --muted: #66736a;
        --border: #dfe7df;
        --accent: #173a2b;
        --accent-text: #ffffff;
    }

    * { box-sizing: border-box; }

    body {
        margin: 0;
        background: transparent;
        color: var(--text);
        font-family: Inter, Manrope, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }

    .livefit-call { color: var(--text); }

    button, input { font: inherit; }

    .livefit-call {
        width: min(1120px, 100%);
        margin: 0 auto;
        padding: 8px 0 18px;
    }

    .livefit-call.dark {
        color-scheme: dark;
        --surface: #19271e;
        --surface-soft: #213328;
        --text: #edf4ed;
        --muted: #b5c2b6;
        --border: #34463a;
        --accent: #c9ef9c;
        --accent-text: #183323;
    }

    .call-heading {
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        gap: 20px;
        margin: 0 0 18px;
    }

    .eyebrow {
        color: var(--muted);
        font-size: 11px;
        font-weight: 750;
        letter-spacing: .12em;
        text-transform: uppercase;
    }

    h1 {
        margin: 5px 0 5px;
        font-size: clamp(24px, 4vw, 36px);
        letter-spacing: -.045em;
    }

    .intro, .privacy-note, .coach-caption {
        color: var(--muted);
        font-size: 13px;
        line-height: 1.55;
    }

    .intro { margin: 0; }

    .live-indicator {
        flex: 0 0 auto;
        display: inline-flex;
        align-items: center;
        gap: 7px;
        min-height: 32px;
        padding: 0 11px;
        border: 1px solid var(--border);
        border-radius: 999px;
        color: var(--muted);
        font-size: 11px;
        font-weight: 700;
    }

    .live-indicator::before {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #999999;
        content: "";
    }

    .live-indicator.on { color: var(--text); }
    .live-indicator.on::before { background: #75b957; box-shadow: 0 0 0 3px rgba(117, 185, 87, .18); }
    .dark .live-indicator.on::before { background: #c9ef9c; box-shadow: 0 0 0 3px rgba(201, 239, 156, .2); }

    .call-grid {
        display: grid;
        grid-template-columns: minmax(0, 1.7fr) minmax(260px, .8fr);
        gap: 14px;
        align-items: stretch;
    }

    .video-card, .coach-card {
        min-width: 0;
        overflow: hidden;
        border: 1px solid var(--border);
        border-radius: 16px;
        background: var(--surface);
    }

    .video-card { padding: 10px; }

    .camera-frame {
        position: relative;
        overflow: hidden;
        width: 100%;
        aspect-ratio: 16 / 10;
        border-radius: 10px;
        background:
            radial-gradient(ellipse at 50% 45%, #2e4a36 0, #1a2e21 53%, #101a13 100%);
    }

    #camera, #pose-overlay {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        object-fit: cover;
        transform: scaleX(-1);
    }

    #pose-overlay { pointer-events: none; }

    .start-screen {
        position: absolute;
        inset: 0;
        z-index: 2;
        display: grid;
        align-content: center;
        justify-items: center;
        gap: 11px;
        padding: 20px;
        background: linear-gradient(180deg, rgba(0,0,0,.2), rgba(0,0,0,.74));
        color: #ffffff;
        text-align: center;
    }

    .camera-icon {
        width: 42px;
        height: 42px;
        display: grid;
        place-items: center;
        border: 1px solid rgba(216,246,167,.5);
        border-radius: 50%;
        color: #ffffff;
    }

    .camera-icon svg { width: 20px; height: 20px; }
    .start-screen strong { font-size: 17px; }
    .start-screen p { max-width: 340px; margin: 0; color: #dddddd; font-size: 13px; line-height: 1.5; }

    .exercise-picker {
        display: grid;
        gap: 5px;
        width: min(280px, 100%);
        color: #eeeeee;
        font-size: 11px;
        font-weight: 700;
        text-align: left;
    }

    .exercise-picker select {
        width: 100%;
        min-height: 39px;
        padding: 0 10px;
        border: 1px solid rgba(255,255,255,.4);
        border-radius: 8px;
        background: #202020;
        color: #ffffff;
        font-size: 13px;
    }

    .button {
        min-height: 42px;
        padding: 0 15px;
        border: 1px solid var(--border);
        border-radius: 9px;
        background: var(--surface);
        color: var(--text);
        font-size: 13px;
        font-weight: 700;
        cursor: pointer;
    }

    .button:hover { filter: brightness(.92); }
    .button:disabled { cursor: wait; opacity: .6; }

    .button.primary {
        border-color: var(--accent);
        background: var(--accent);
        color: var(--accent-text);
    }

    .start-screen .button.primary {
        border-color: #ffffff;
        background: #ffffff;
        color: #111111;
    }

    .stats {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 8px;
        padding: 11px 1px 2px;
    }

    .stat {
        min-width: 0;
        padding: 9px 10px;
        border: 1px solid var(--border);
        border-radius: 9px;
        background: var(--surface);
    }

    .stat span {
        display: block;
        margin-bottom: 4px;
        color: var(--muted);
        font-size: 10px;
        font-weight: 750;
        letter-spacing: .08em;
        text-transform: uppercase;
    }

    .stat strong {
        display: block;
        overflow: hidden;
        font-size: 20px;
        text-overflow: ellipsis;
        white-space: nowrap;
    }

    .coach-card {
        display: flex;
        flex-direction: column;
        padding: 16px;
    }

    .coach-head {
        display: flex;
        align-items: center;
        gap: 11px;
        padding-bottom: 14px;
        border-bottom: 1px solid var(--border);
    }

    .avatar {
        position: relative;
        flex: 0 0 auto;
        width: 56px;
        height: 56px;
        overflow: hidden;
        border: 1px solid var(--border);
        border-radius: 50%;
        background: linear-gradient(145deg, #f3f3f3, #c8c8c8);
        transition: transform 180ms ease;
    }

    .dark .avatar { background: linear-gradient(145deg, #555555, #282828); }
    .avatar.speaking { transform: translateY(-2px); }
    .avatar .hair {
        position: absolute;
        top: 8px;
        left: 14px;
        width: 29px;
        height: 19px;
        border-radius: 18px 18px 8px 8px;
        background: #242424;
    }

    .avatar .face {
        position: absolute;
        top: 13px;
        left: 16px;
        width: 25px;
        height: 30px;
        border-radius: 45% 45% 48% 48%;
        background: #bcbcbc;
    }

    .avatar .eyes {
        position: absolute;
        top: 11px;
        left: 6px;
        width: 13px;
        height: 3px;
        border-radius: 5px;
        background: #222222;
        box-shadow: 0 0 0 #222222;
    }

    .avatar .mouth {
        position: absolute;
        bottom: 6px;
        left: 9px;
        width: 8px;
        height: 2px;
        border-radius: 0 0 6px 6px;
        background: #555555;
    }

    .avatar.speaking .mouth { animation: talk 180ms ease-in-out infinite alternate; }

    .avatar .shoulders {
        position: absolute;
        bottom: -13px;
        left: 6px;
        width: 44px;
        height: 30px;
        border-radius: 50% 50% 0 0;
        background: #292929;
    }

    .coach-name { font-size: 14px; font-weight: 760; }
    .coach-state { margin-top: 3px; color: var(--muted); font-size: 11px; }

    .coach-bubble {
        min-height: 106px;
        margin: 16px 0 12px;
        padding: 14px;
        border: 1px solid var(--border);
        border-radius: 12px;
        background: var(--surface-soft);
        font-size: 14px;
        line-height: 1.6;
        white-space: pre-wrap;
    }

    .ask-area { margin-top: auto; }

    .question-row {
        display: flex;
        gap: 7px;
    }

    .question-row input {
        min-width: 0;
        flex: 1;
        padding: 0 11px;
        border: 1px solid var(--border);
        border-radius: 9px;
        outline-color: #888888;
        background: var(--surface);
        color: var(--text);
        font-size: 12px;
    }

    .dark .question-row input {
        color: #edf4ed;
        font-size: 14px;
    }

    .dark .question-row input::placeholder {
        color: #b5c2b6;
        opacity: 1;
    }

    .question-row .button { min-height: 38px; padding: 0 10px; }

    .voice-controls {
        display: flex;
        gap: 7px;
        margin-top: 8px;
    }

    .voice-controls .button { min-height: 36px; flex: 1; padding: 0 9px; font-size: 11px; }

    .coach-caption { min-height: 31px; margin: 8px 0 0; font-size: 10px; }

    .privacy-note {
        margin: 12px 2px 0;
        font-size: 11px;
    }

    .error-message {
        margin: 8px 2px 0;
        color: #555555;
        font-size: 12px;
        line-height: 1.4;
    }

    .dark .error-message { color: #f0f0f0; }
    [hidden] { display: none !important; }

    @keyframes talk {
        from { height: 2px; }
        to { height: 7px; }
    }

    @media (max-width: 720px) {
        .call-heading { align-items: flex-start; }
        .call-grid { grid-template-columns: 1fr; }
        .coach-card { min-height: 320px; }
        .camera-frame { aspect-ratio: 4 / 3; }
    }
</style>
</head>
<body>
<main class="livefit-call __THEME_CLASS__" id="livefit-call">
    <header class="call-heading">
        <div>
            <div class="eyebrow">Live workout coaching</div>
            <h1>Move well. I'll guide you.</h1>
            <p class="intro">Your coach will explain the exercise first, then count reps and offer form cues when needed.</p>
        </div>
        <div class="live-indicator" id="live-indicator">Ready when you are</div>
    </header>

    <div class="call-grid">
        <section class="video-card" aria-label="Live workout camera">
            <div class="camera-frame">
                <video id="camera" autoplay muted playsinline></video>
                <canvas id="pose-overlay" aria-hidden="true"></canvas>
                <div class="start-screen" id="start-screen">
                    <div class="camera-icon" aria-hidden="true">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7">
                            <rect x="3" y="6" width="13" height="12" rx="2"></rect>
                            <path d="m16 10 5-3v10l-5-3z"></path>
                        </svg>
                    </div>
                    <strong>Your coach is ready</strong>
                    <p id="camera-guidance">Set your camera so your full body is visible. Camera images are analyzed for movement cues and are not saved by this app.</p>
                    <label class="exercise-picker" for="exercise-select">Choose your exercise
                        <select id="exercise-select">
                            <option value="bodyweight_squat">Bodyweight squat</option>
                            <option value="bicep_curl">Bicep curl</option>
                            <option value="overhead_triceps_extension">Overhead triceps extension</option>
                            <option value="shoulder_press">Shoulder press</option>
                            <option value="lateral_raise">Lateral raise</option>
                        </select>
                    </label>
                    <button class="button primary" id="start-button" type="button">Start live workout</button>
                </div>
            </div>
            <div class="stats" aria-live="polite">
                <div class="stat"><span>Reps</span><strong id="rep-count">0</strong></div>
                <div class="stat"><span>Movement</span><strong id="movement-phase">Ready</strong></div>
                <div class="stat"><span>Coach view</span><strong id="tracking-status">Waiting</strong></div>
            </div>
        </section>

        <aside class="coach-card" aria-label="Live coach">
            <div class="coach-head">
                <div class="avatar" id="avatar" aria-hidden="true">
                    <div class="hair"></div>
                    <div class="face"><div class="eyes"></div><div class="mouth"></div></div>
                    <div class="shoulders"></div>
                </div>
                <div>
                    <div class="coach-name">Your LiveFit coach</div>
                    <div class="coach-state" id="coach-state">Ready to help</div>
                </div>
            </div>
            <div class="coach-bubble" id="coach-message" role="status" aria-live="polite">Choose an exercise and I'll briefly explain it before you begin.</div>
            <div class="ask-area">
                <div class="question-row">
                    <input id="question-input" type="text" maxlength="500" placeholder="Ask your coach a question" aria-label="Ask your coach a question">
                    <button class="button" id="ask-button" type="button" disabled>Ask</button>
                </div>
                <div class="voice-controls">
                    <button class="button" id="speak-button" type="button" disabled>Ask by voice</button>
                    <button class="button" id="voice-toggle" type="button" aria-pressed="true">Voice cues on</button>
                    <button class="button" id="finish-button" type="button" disabled>Finish workout</button>
                </div>
                <p class="coach-caption" id="coach-caption">You can type a question or ask by voice. Voice input may be handled by your browser's speech service.</p>
                <p class="error-message" id="error-message" hidden></p>
            </div>
        </aside>
    </div>
    <p class="privacy-note">Your camera is used for live movement cues. This app does not save camera images. Form cues are estimates, not medical advice.</p>
</main>
<script>
(() => {
    const API_BASE = __API_BASE__;
    const AUTH_TOKEN = __AUTH_TOKEN__;
    const root = document.getElementById("livefit-call");
    const video = document.getElementById("camera");
    const overlay = document.getElementById("pose-overlay");
    const context = overlay.getContext("2d");
    const startScreen = document.getElementById("start-screen");
    const startButton = document.getElementById("start-button");
    const finishButton = document.getElementById("finish-button");
    const askButton = document.getElementById("ask-button");
    const speakButton = document.getElementById("speak-button");
    const voiceToggle = document.getElementById("voice-toggle");
    const questionInput = document.getElementById("question-input");
    const coachMessage = document.getElementById("coach-message");
    const coachCaption = document.getElementById("coach-caption");
    const errorMessage = document.getElementById("error-message");
    const coachState = document.getElementById("coach-state");
    const avatar = document.getElementById("avatar");
    const liveIndicator = document.getElementById("live-indicator");
    const repCount = document.getElementById("rep-count");
    const movementPhase = document.getElementById("movement-phase");
    const trackingStatus = document.getElementById("tracking-status");
    const exerciseSelect = document.getElementById("exercise-select");
    const cameraGuidance = document.getElementById("camera-guidance");
    const eyebrow = root.querySelector(".eyebrow");

    let sessionId = null;
    let cameraStream = null;
    let active = false;
    let voiceEnabled = true;
    let lastCueSignature = "";
    let lastCueAt = 0;
    let frameLoop = Promise.resolve();
    let recognition = null;
    const exercises = {
        bodyweight_squat: {
            label: "Bodyweight squat",
            camera: "Side view; keep your full body in frame.",
            startCue: "A squat works your thighs and glutes. Sit your hips back and down, then stand tall.",
        },
        bicep_curl: {
            label: "Bicep curl",
            camera: "Face slightly to the side; keep one shoulder, elbow, and hand in view.",
            startCue: "A curl works the front of your upper arms. Keep your upper arm still and move only your forearm.",
        },
        overhead_triceps_extension: {
            label: "Overhead triceps extension",
            camera: "Face slightly to the side; keep your shoulder, elbow, and hand in view.",
            startCue: "This works the back of your upper arms. Keep your elbows pointing up; bend, then straighten smoothly.",
        },
        shoulder_press: {
            label: "Shoulder press",
            camera: "Face slightly to the side; keep your upper body and hands in view.",
            startCue: "A shoulder press works your shoulders and arms. Press overhead, then lower your hands slowly.",
        },
        lateral_raise: {
            label: "Lateral raise",
            camera: "Face the camera; keep both arms visible from the front.",
            startCue: "A lateral raise works your shoulders. Lift your arms out to the sides, then lower them slowly.",
        },
    };

    const poseLinks = [
        [11, 12], [11, 13], [13, 15], [12, 14], [14, 16],
        [11, 23], [12, 24], [23, 24], [23, 25], [25, 27],
        [24, 26], [26, 28], [27, 29], [29, 31], [28, 30], [30, 32]
    ];

    function setError(message) {
        errorMessage.textContent = message;
        errorMessage.hidden = !message;
    }

    function stopCamera() {
        if (cameraStream) {
            cameraStream.getTracks().forEach((track) => track.stop());
            cameraStream = null;
        }
        video.srcObject = null;
        context.clearRect(0, 0, overlay.width, overlay.height);
    }

    function friendlyStartError(error) {
        if (error && (error.name === "NotAllowedError" || error.name === "PermissionDeniedError")) {
            return "Camera access was blocked. Allow camera access in your browser and try again.";
        }
        if (error && (error.name === "NotFoundError" || error.name === "DevicesNotFoundError")) {
            return "No camera was found. Connect a camera and try again.";
        }
        return "We couldn't start your workout. Check your camera connection and try again.";
    }

    async function request(path, options = {}) {
        const headers = new Headers(options.headers || {});
        headers.set("Authorization", `Bearer ${AUTH_TOKEN}`);
        const response = await fetch(`${API_BASE}${path}`, { ...options, headers });
        const responseText = await response.text();
        let body = {};
        if (responseText) {
            try {
                body = JSON.parse(responseText);
            } catch (_) {
                throw new Error("LiveFit returned an unreadable response.");
            }
        }
        if (!response.ok) {
            throw new Error(typeof body.detail === "string" ? body.detail : "Request failed");
        }
        return body;
    }

    function setLiveState(isLive) {
        liveIndicator.classList.toggle("on", isLive);
        liveIndicator.textContent = isLive ? "Workout live" : "Ready when you are";
        coachState.textContent = isLive ? "Watching your movement" : "Ready to help";
        finishButton.disabled = !isLive;
        askButton.disabled = !isLive;
        speakButton.disabled = !isLive;
    }

    exerciseSelect.addEventListener("change", () => {
        const exercise = exercises[exerciseSelect.value];
        cameraGuidance.textContent = `${exercise.camera} Camera images are used for movement cues and are not saved by this app.`;
        eyebrow.textContent = `Live ${exercise.label.toLowerCase()} coaching`;
        movementPhase.textContent = "Ready";
        coachSays(exercise.startCue);
    });

    let coachVoice = null;
    function selectCoachVoice() {
        if (!("speechSynthesis" in window)) return;
        const voices = window.speechSynthesis.getVoices();
        const englishVoices = voices.filter((voice) => /^en[-_]/i.test(voice.lang));
        const candidates = englishVoices.length ? englishVoices : voices;
        const scoreVoice = (voice) => {
            const name = voice.name.toLowerCase();
            let score = 0;
            if (/natural|neural/.test(name)) score += 100;
            if (/online/.test(name)) score += 40;
            if (/google/.test(name)) score += 30;
            if (/samantha|jenny|aria|zira/.test(name)) score += 20;
            if (/female/.test(name)) score += 10;
            if (/robot|compact/.test(name)) score -= 20;
            return score;
        };
        coachVoice = candidates.sort((first, second) => scoreVoice(second) - scoreVoice(first))[0] || null;
    }

    selectCoachVoice();
    if ("speechSynthesis" in window) {
        window.speechSynthesis.addEventListener("voiceschanged", selectCoachVoice);
    }

    function speak(text) {
        if (!voiceEnabled || !("speechSynthesis" in window) || !text) return;
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        if (coachVoice) {
            utterance.voice = coachVoice;
            utterance.lang = coachVoice.lang;
        }
        utterance.rate = 0.94;
        utterance.pitch = 1.02;
        utterance.onstart = () => avatar.classList.add("speaking");
        utterance.onend = () => avatar.classList.remove("speaking");
        utterance.onerror = () => avatar.classList.remove("speaking");
        window.speechSynthesis.speak(utterance);
    }

    function coachSays(text, shouldSpeak = false) {
        coachMessage.textContent = text;
        coachState.textContent = active ? "Coaching you live" : "Workout complete";
        if (shouldSpeak) speak(text);
    }

    async function startWorkout() {
        startButton.disabled = true;
        setError("");
        coachCaption.textContent = "Connecting your camera...";
        try {
            if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
                throw new Error("Camera access is not available in this browser.");
            }
            cameraStream = await navigator.mediaDevices.getUserMedia({
                audio: false,
                video: { facingMode: "user", width: { ideal: 640 }, height: { ideal: 480 } }
            });
            video.srcObject = cameraStream;
            await video.play();

            coachCaption.textContent = "Getting your coach ready...";
            const created = await request("/api/v1/sessions", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ mode: "live", exercise: exerciseSelect.value })
            });
            sessionId = created.id;
            await request(`/api/v1/sessions/${encodeURIComponent(sessionId)}/start`, { method: "POST" });

            active = true;
            lastCueSignature = "";
            lastCueAt = 0;
            startScreen.hidden = true;
            setLiveState(true);
            coachCaption.textContent = `${exercises[exerciseSelect.value].camera} I'll give you a cue when it helps.`;
            coachSays(exercises[exerciseSelect.value].startCue, true);
            frameLoop = captureLoop();
        } catch (error) {
            stopCamera();
            if (sessionId) {
                request(`/api/v1/sessions/${encodeURIComponent(sessionId)}`, { method: "DELETE" })
                    .catch(() => console.warn("Could not remove an unfinished workout setup."));
                sessionId = null;
            }
            startButton.disabled = false;
            coachCaption.textContent = "Ready when you are.";
            setError(friendlyStartError(error));
        }
    }

    function drawPose(landmarks) {
        const width = video.videoWidth;
        const height = video.videoHeight;
        if (!width || !height) return;
        if (overlay.width !== width || overlay.height !== height) {
            overlay.width = width;
            overlay.height = height;
        }
        context.clearRect(0, 0, width, height);
        context.lineWidth = Math.max(2, width / 320);
        context.strokeStyle = "rgba(255,255,255,.9)";
        context.fillStyle = "#ffffff";
        context.shadowColor = "rgba(0,0,0,.7)";
        context.shadowBlur = 4;

        for (const [start, end] of poseLinks) {
            const a = landmarks[start];
            const b = landmarks[end];
            if (!a || !b || a[3] < .45 || b[3] < .45) continue;
            context.beginPath();
            context.moveTo(a[0] * width, a[1] * height);
            context.lineTo(b[0] * width, b[1] * height);
            context.stroke();
        }
        for (const point of landmarks) {
            if (!point || point[3] < .5) continue;
            context.beginPath();
            context.arc(point[0] * width, point[1] * height, Math.max(2.5, width / 140), 0, Math.PI * 2);
            context.fill();
        }
        context.shadowBlur = 0;
    }

    function friendlyPhase(phase, exercise) {
        if (exercise === "bodyweight_squat") {
            return {
                standing: "Standing tall",
                descending: "Going down",
                bottom: "At the bottom"
            }[phase] || "Keep moving";
        }
        return {
            ready: "Ready",
            extended: "Lowering",
            contracted: "Curling",
            flexed: "Bending",
            bottom: "Ready to press",
            top: "Lowering",
            lowered: "Arms down",
            raised: "Lowering arms"
        }[phase] || "Keep moving";
    }

    function friendlyTracking(status) {
        return {
            usable: "I can see you",
            lost: "Step back",
            uncertain: "Adjust your view",
            unavailable: "Coach paused"
        }[status] || "Finding you";
    }

    async function captureFrame() {
        if (!active || !video.videoWidth || !video.videoHeight) return;
        const scale = Math.min(1, 640 / video.videoWidth);
        const width = Math.round(video.videoWidth * scale);
        const height = Math.round(video.videoHeight * scale);
        const canvas = document.createElement("canvas");
        canvas.width = width;
        canvas.height = height;
        canvas.getContext("2d", { alpha: false }).drawImage(video, 0, 0, width, height);
        const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", .62));
        if (!blob || !active) return;
        const form = new FormData();
        form.append("file", blob, "movement.jpg");
        const result = await request(
            `/api/v1/sessions/${encodeURIComponent(sessionId)}/frame`,
            { method: "POST", body: form }
        );
        if (!active) return;

        repCount.textContent = String(result.rep_count ?? 0);
        movementPhase.textContent = friendlyPhase(result.phase, exerciseSelect.value);
        trackingStatus.textContent = friendlyTracking(result.tracking && result.tracking.status);
        if (result.landmarks && result.landmarks.length) drawPose(result.landmarks);
        else context.clearRect(0, 0, overlay.width, overlay.height);

        const cue = result.cue;
        if (cue && cue.message) {
            const signature = `${cue.id || cue.message}:${result.rep_count}`;
            const now = Date.now();
            if (signature !== lastCueSignature || now - lastCueAt > 10000) {
                lastCueSignature = signature;
                lastCueAt = now;
                coachSays(cue.message, true);
            }
        } else if (result.tracking && result.tracking.status === "usable") {
            setError("");
        }
    }

    async function captureLoop() {
        while (active) {
            try {
                await captureFrame();
            } catch (_) {
                if (active) {
                    setError("I'm having trouble reaching the coach. I'll keep trying while your camera stays on.");
                }
            }
            if (active) await new Promise((resolve) => window.setTimeout(resolve, 300));
        }
    }

    async function finishWorkout() {
        if (!sessionId || !active) return;
        active = false;
        finishButton.disabled = true;
        coachCaption.textContent = "Wrapping up your workout...";
        await frameLoop;
        try {
            const result = await request(
                `/api/v1/sessions/${encodeURIComponent(sessionId)}/finish`,
                {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ source: "live" })
                }
            );
            stopCamera();
            sessionId = null;
            setLiveState(false);
            startScreen.hidden = false;
            startScreen.querySelector("strong").textContent = "Workout complete";
            startButton.textContent = "Start another workout";
            startButton.disabled = false;
            repCount.textContent = String(result.rep_count ?? repCount.textContent);
            movementPhase.textContent = "Finished";
            trackingStatus.textContent = "Done";
            coachCaption.textContent = "Your workout is saved in your history.";
            coachSays(`Nice work. You completed ${result.rep_count ?? 0} reps. Take a moment to recover.`, true);
        } catch (_) {
            stopCamera();
            sessionId = null;
            setLiveState(false);
            startScreen.hidden = false;
            startButton.disabled = false;
            setError("Your workout ended, but we couldn't save the finish just now.");
        }
    }

    async function askCoach(message) {
        const question = message.trim();
        if (!question || !sessionId || !active) return;
        askButton.disabled = true;
        speakButton.disabled = true;
        setError("");
        coachCaption.textContent = "Your coach is thinking...";
        try {
            const result = await request(
                `/api/v1/sessions/${encodeURIComponent(sessionId)}/chat`,
                {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ message: question })
                }
            );
            questionInput.value = "";
            coachCaption.textContent = "Ask another question whenever you like.";
            coachSays(result.message || "I'm here to help. Keep moving at a comfortable pace.", true);
        } catch (_) {
            setError("I couldn't answer just now. Your live movement cues will keep working.");
            coachCaption.textContent = "Try asking again in a moment.";
        } finally {
            askButton.disabled = !active;
            speakButton.disabled = !active;
        }
    }

    startButton.addEventListener("click", startWorkout);
    finishButton.addEventListener("click", finishWorkout);
    askButton.addEventListener("click", () => askCoach(questionInput.value));
    questionInput.addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
            event.preventDefault();
            askCoach(questionInput.value);
        }
    });

    voiceToggle.addEventListener("click", () => {
        voiceEnabled = !voiceEnabled;
        voiceToggle.textContent = voiceEnabled ? "Voice cues on" : "Voice cues off";
        voiceToggle.setAttribute("aria-pressed", String(voiceEnabled));
        if (!voiceEnabled && "speechSynthesis" in window) window.speechSynthesis.cancel();
    });

    speakButton.addEventListener("click", () => {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            coachCaption.textContent = "Voice questions aren't supported in this browser. Type your question instead.";
            questionInput.focus();
            return;
        }
        if (recognition) recognition.abort();
        recognition = new SpeechRecognition();
        recognition.lang = navigator.language || "en-US";
        recognition.interimResults = false;
        recognition.maxAlternatives = 1;
        recognition.onstart = () => {
            coachCaption.textContent = "I'm listening. Ask a short question.";
            speakButton.disabled = true;
            if ("speechSynthesis" in window) window.speechSynthesis.cancel();
        };
        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            coachCaption.textContent = `You asked: "${transcript}"`;
            askCoach(transcript);
        };
        recognition.onerror = () => {
            coachCaption.textContent = "I couldn't hear that. Try again or type your question.";
        };
        recognition.onend = () => {
            speakButton.disabled = !active;
        };
        try { recognition.start(); }
        catch (_) { coachCaption.textContent = "Try again or type your question."; }
    });

    window.addEventListener("pagehide", () => {
        if (!active || !sessionId) return;
        active = false;
        stopCamera();
        if ("speechSynthesis" in window) window.speechSynthesis.cancel();
        fetch(`${API_BASE}/api/v1/sessions/${encodeURIComponent(sessionId)}/finish`, {
            method: "POST",
            headers: { "Authorization": `Bearer ${AUTH_TOKEN}` },
            keepalive: true
        }).catch(() => console.warn("Could not finish the workout while leaving the page."));
    });

    setLiveState(false);
})();
</script>
</body>
</html>"""


def render_live_coach(api_url: str, dark_mode: bool, access_token: str) -> None:
    api_base = json.dumps(api_url.rstrip("/")).replace("<", "\\u003c")
    auth_token = json.dumps(access_token).replace("<", "\\u003c")
    html = (
        _LIVE_COACH_HTML
        .replace("__API_BASE__", api_base)
        .replace("__AUTH_TOKEN__", auth_token)
        .replace("__THEME_CLASS__", "dark" if dark_mode else "")
    )
    components.html(html, height=860, scrolling=True)
