import os

from flask import Flask, request, jsonify, render_template_string
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)

# Render terminates TLS at its proxy and forwards traffic internally.
# ProxyFix makes the app see the original scheme/host so that generated
# URLs stay https:// and redirects keep working behind the proxy.
app.wsgi_app = ProxyFix(
    app.wsgi_app,
    x_for=1,
    x_proto=1,
    x_host=1
)

PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <meta name="theme-color" content="#088395">
    <meta name="description" content="Time Twin AI - a smart study time tracker with a live camera, daily goal progress, and saved session history.">
    <title>Time Twin AI · Smart Study Time Tracker</title>

    <style>
        /* ---------- Base / mobile first ---------- */
        *,
        *::before,
        *::after {
            box-sizing: border-box;
        }

        html {
            -webkit-text-size-adjust: 100%;
            text-size-adjust: 100%;
            scroll-behavior: smooth;
        }

        body {
            margin: 0;
            min-height: 100vh;
            min-height: 100dvh;
            font-family: Arial, Helvetica, sans-serif;
            line-height: 1.5;
            color: #ffffff;
            background:
                radial-gradient(circle at 12% 8%, rgba(124, 255, 203, 0.16), transparent 34%),
                radial-gradient(circle at 88% 92%, rgba(8, 131, 149, 0.4), transparent 40%),
                linear-gradient(135deg, #071952, #088395, #35A29F);
            background-repeat: no-repeat;
            overflow-x: hidden;
            padding:
                max(16px, env(safe-area-inset-top))
                max(14px, env(safe-area-inset-right))
                max(24px, env(safe-area-inset-bottom))
                max(14px, env(safe-area-inset-left));
        }

        .container {
            width: 100%;
            max-width: 850px;
            margin: 0 auto;
            position: relative;
            z-index: 1;
        }

        .header {
            text-align: center;
            margin-bottom: clamp(18px, 4vw, 28px);
        }

        .header h1 {
            margin: 0 0 0.35em;
            font-size: clamp(1.75rem, 6.5vw, 2.625rem);
            line-height: 1.15;
            color: #ffffff;
            text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
            overflow-wrap: break-word;
        }

        .header p {
            margin: 0;
            font-size: clamp(0.95rem, 2.6vw, 1.125rem);
            color: #dffcff;
        }

        .card {
            background: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: clamp(14px, 3.5vw, 20px);
            padding: clamp(18px, 5vw, 30px);
            margin-bottom: clamp(14px, 3vw, 20px);
            text-align: center;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.25);
        }

        .card h2 {
            margin: 0 0 clamp(10px, 2vw, 16px);
            font-size: clamp(1.15rem, 3.5vw, 1.5rem);
            line-height: 1.25;
            color: #ffffff;
        }

        .card > p {
            margin: 0 0 clamp(12px, 3vw, 16px);
            font-size: clamp(0.92rem, 2.4vw, 1rem);
        }

        /* ---------- Goal input ---------- */
        #goal {
            display: block;
            width: 100%;
            max-width: 260px;
            margin: 0 auto;
            padding: clamp(12px, 3vw, 14px);
            border: none;
            border-radius: 12px;
            font-family: inherit;
            font-size: 16px; /* prevents auto-zoom on iOS */
            text-align: center;
            color: #071952;
            background: #ffffff;
            outline: none;
        }

        #goal:focus-visible {
            outline: 3px solid #7CFFCB;
            outline-offset: 3px;
        }

        .goal-hint {
            margin: 10px 0 0;
            min-height: 1.4em;
            font-size: clamp(0.8rem, 2.2vw, 0.9rem);
            color: #bdeff0;
        }

        /* ---------- Study details ---------- */
        .details-grid {
            display: grid;
            grid-template-columns: minmax(0, 1fr);
            gap: clamp(12px, 2.5vw, 18px);
            width: 100%;
            max-width: 560px;
            margin: 0 auto;
            text-align: left;
        }

        .field {
            min-width: 0;
        }

        .field label {
            display: block;
            margin-bottom: 6px;
            font-size: clamp(0.85rem, 2.3vw, 0.95rem);
            font-weight: bold;
            color: #dffcff;
        }

        .field input {
            width: 100%;
            max-width: 100%;
            min-width: 0;
            padding: clamp(12px, 3vw, 14px);
            border: none;
            border-radius: 12px;
            font-family: inherit;
            font-size: 16px; /* prevents auto-zoom on iOS */
            color: #071952;
            background: #ffffff;
            outline: none;
        }

        #studyDate {
            color-scheme: light;
        }

        .field input:focus-visible {
            outline: 3px solid #7CFFCB;
            outline-offset: 3px;
        }

        /* ---------- Camera card ---------- */
        .study-card {
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        .camera-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            margin-left: 6px;
            padding: 2px 9px;
            border-radius: 999px;
            background: rgba(0, 0, 0, 0.28);
            color: #dffcff;
            font-size: 0.62em;
            font-weight: bold;
            letter-spacing: 0;
            vertical-align: middle;
            white-space: nowrap;
        }

        .camera-badge::before {
            content: "";
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: #f59e0b;
            box-shadow: 0 0 7px rgba(245, 158, 11, 0.7);
        }

        .camera-badge.is-live::before {
            background: #7CFFCB;
            box-shadow: 0 0 8px rgba(124, 255, 203, 0.9);
        }

        .camera-stage {
            width: 100%;
            max-width: 650px;
        }

        video {
            display: block;
            width: 100%;
            max-width: 100%;
            height: auto;
            aspect-ratio: 4 / 3;
            margin: 0 auto;
            background: #000000;
            border-radius: clamp(12px, 3vw, 15px);
            object-fit: cover;
        }

        .camera-controls {
            display: flex;
            flex-direction: column;
            align-items: center;
            width: 100%;
            min-width: 0;
        }

        #timer {
            margin: clamp(12px, 3vw, 20px) 0;
            font-size: clamp(2rem, 9vw, 3.125rem);
            font-weight: bold;
            line-height: 1.1;
            letter-spacing: 0.02em;
            color: #7CFFCB;
            font-variant-numeric: tabular-nums;
            overflow-wrap: anywhere;
        }

        .live-progress {
            width: 100%;
            max-width: 420px;
            margin: 0 0 clamp(12px, 2.5vw, 16px);
            text-align: left;
        }

        .live-progress-head {
            display: flex;
            align-items: baseline;
            justify-content: space-between;
            gap: 10px;
            margin-bottom: 6px;
            font-size: clamp(0.8rem, 2.2vw, 0.9rem);
            color: #dffcff;
        }

        .live-progress-head strong {
            color: #7CFFCB;
            font-size: 1.05em;
        }

        .progress-track {
            height: 10px;
            border-radius: 999px;
            background: rgba(0, 0, 0, 0.28);
            overflow: hidden;
        }

        .progress-fill {
            width: 0%;
            height: 100%;
            border-radius: inherit;
            background: linear-gradient(90deg, #16a34a, #7CFFCB);
            box-shadow: 0 0 12px rgba(124, 255, 203, 0.45);
            transition: width 0.4s ease;
        }

        .live-progress-note {
            margin: 6px 0 0;
            font-size: clamp(0.78rem, 2.1vw, 0.86rem);
            line-height: 1.4;
            color: #bdeff0;
        }

        .controls {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: clamp(6px, 2vw, 10px);
            width: 100%;
            max-width: 420px;
        }

        button {
            width: 100%;
            min-height: 48px;
            padding: 13px clamp(8px, 2.5vw, 20px);
            border: none;
            border-radius: 10px;
            color: #ffffff;
            font-family: inherit;
            font-size: clamp(0.9rem, 2.6vw, 1rem);
            font-weight: bold;
            line-height: 1.2;
            cursor: pointer;
            touch-action: manipulation;
            -webkit-tap-highlight-color: transparent;
            transition: opacity 0.2s ease, transform 0.2s ease;
        }

        #startBtn {
            background: #16a34a;
        }

        #stopBtn {
            background: #f59e0b;
        }

        #endBtn {
            background: #dc2626;
        }

        button:disabled {
            opacity: 0.45;
            cursor: not-allowed;
        }

        button:focus-visible {
            outline: 3px solid #ffffff;
            outline-offset: 3px;
        }

        #status {
            max-width: 420px;
            margin: clamp(10px, 2.5vw, 15px) 0 0;
            font-size: clamp(0.88rem, 2.4vw, 1rem);
            line-height: 1.45;
            color: #dffcff;
            overflow-wrap: break-word;
        }

        #cameraBtn {
            width: auto;
            max-width: 100%;
            min-height: 44px;
            margin-top: 12px;
            padding: 10px 20px;
            background: #0e7490;
            font-size: clamp(0.85rem, 2.3vw, 0.95rem);
        }

        /* ---------- Results ---------- */
        #result {
            display: none;
            scroll-margin-top: 16px;
            animation: resultIn 0.5s ease both;
        }

        @keyframes resultIn {
            from {
                opacity: 0;
                transform: translateY(14px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        #percentage {
            position: relative;
            display: grid;
            place-items: center;
            width: clamp(120px, 36vw, 170px);
            aspect-ratio: 1;
            margin: clamp(16px, 4vw, 25px) auto;
            border-radius: 50%;
            background: transparent;
            color: #7CFFCB;
            font-weight: bold;
            line-height: 1;
        }

        #percentage svg {
            position: absolute;
            inset: 0;
            width: 100%;
            height: 100%;
            transform: rotate(-90deg);
            overflow: visible;
        }

        .ring-bg,
        .ring-fill {
            fill: none;
            stroke-width: 8;
        }

        .ring-bg {
            stroke: rgba(255, 255, 255, 0.18);
        }

        .ring-fill {
            stroke: #7CFFCB;
            stroke-linecap: round;
            stroke-dasharray: 326.73;
            stroke-dashoffset: 326.73;
            filter: drop-shadow(0 0 5px rgba(124, 255, 203, 0.45));
            transition: stroke-dashoffset 1s cubic-bezier(0.22, 1, 0.36, 1);
        }

        #percentageText {
            position: relative;
            z-index: 1;
            font-size: clamp(1.6rem, 7vw, 2.625rem);
        }

        .result-stats {
            display: grid;
            grid-template-columns: minmax(0, 1fr);
            gap: 10px;
            width: 100%;
            max-width: 520px;
            margin: 0 auto;
        }

        .result-box {
            min-width: 0;
            padding: clamp(14px, 3.5vw, 18px);
            border-radius: 15px;
            background: rgba(0, 0, 0, 0.25);
        }

        .result-box p {
            margin: 0 0 6px;
            font-size: clamp(0.85rem, 2.4vw, 0.95rem);
            color: #bdeff0;
        }

        .result-box strong {
            font-size: clamp(1.15rem, 4vw, 1.5rem);
            overflow-wrap: break-word;
        }

        #message {
            margin: clamp(14px, 3vw, 20px) 0 0;
            font-size: clamp(1rem, 3vw, 1.19rem);
            line-height: 1.45;
            color: #7CFFCB;
        }

        #studentSummary {
            display: none;
            width: 100%;
            max-width: 520px;
            margin: clamp(14px, 3vw, 18px) auto 0;
            padding: clamp(10px, 2.5vw, 14px) clamp(12px, 3vw, 16px);
            border-radius: 12px;
            background: rgba(255, 255, 255, 0.1);
            color: #dffcff;
            font-size: clamp(0.92rem, 2.4vw, 1.02rem);
            line-height: 1.5;
            overflow-wrap: break-word;
        }

        #studentSummary.is-visible {
            display: block;
        }

        /* ---------- Session history ---------- */
        #historyCard {
            display: none;
            text-align: left;
        }

        #historyCard.is-visible {
            display: block;
            animation: resultIn 0.5s ease both;
        }

        .history-summary {
            margin: -4px 0 clamp(14px, 3vw, 18px);
            text-align: center;
            font-size: clamp(0.86rem, 2.3vw, 0.95rem);
            color: #bdeff0;
        }

        .history-list {
            display: grid;
            grid-template-columns: minmax(0, 1fr);
            gap: 10px;
        }

        .history-item {
            min-width: 0;
            padding: clamp(12px, 3vw, 15px);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 14px;
            background: rgba(0, 0, 0, 0.2);
        }

        .history-item-top {
            display: flex;
            align-items: baseline;
            justify-content: space-between;
            gap: 10px;
        }

        .history-item-top strong {
            font-size: clamp(1rem, 3vw, 1.1rem);
            color: #ffffff;
        }

        .history-percentage {
            flex-shrink: 0;
            color: #7CFFCB;
            font-size: clamp(0.82rem, 2.2vw, 0.9rem);
            font-weight: bold;
        }

        .history-item-meta {
            margin: 4px 0 9px;
            font-size: clamp(0.78rem, 2.1vw, 0.84rem);
            line-height: 1.45;
            color: #bdeff0;
            overflow-wrap: break-word;
        }

        .history-bar {
            height: 6px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.12);
            overflow: hidden;
        }

        .history-bar span {
            display: block;
            height: 100%;
            border-radius: inherit;
            background: linear-gradient(90deg, #16a34a, #7CFFCB);
        }

        #clearHistoryBtn {
            display: block;
            width: auto;
            max-width: 100%;
            min-height: 42px;
            margin: clamp(14px, 3vw, 18px) auto 0;
            padding: 9px 18px;
            border: 1px solid rgba(255, 255, 255, 0.22);
            background: rgba(255, 255, 255, 0.1);
            color: #dffcff;
            font-size: clamp(0.82rem, 2.2vw, 0.9rem);
        }

        /* ---------- Larger phones / small tablets ---------- */
        @media (min-width: 480px) {
            .result-stats {
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: clamp(10px, 2vw, 16px);
            }
        }

        @media (min-width: 600px) {
            body {
                padding:
                    max(24px, env(safe-area-inset-top))
                    max(24px, env(safe-area-inset-right))
                    max(32px, env(safe-area-inset-bottom))
                    max(24px, env(safe-area-inset-left));
            }

            video {
                aspect-ratio: 16 / 9;
            }

            .details-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }

        /* ---------- Tablets / laptops: camera beside controls ---------- */
        @media (min-width: 900px) {
            body {
                padding:
                    max(32px, env(safe-area-inset-top))
                    max(32px, env(safe-area-inset-right))
                    max(40px, env(safe-area-inset-bottom))
                    max(32px, env(safe-area-inset-left));
            }

            .container {
                max-width: 960px;
            }

            .study-card {
                display: grid;
                grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr);
                align-items: center;
                column-gap: clamp(20px, 3vw, 32px);
                row-gap: 0;
            }

            .study-card h2 {
                grid-column: 1 / -1;
                text-align: center;
            }

            .camera-stage {
                max-width: none;
            }

            #timer {
                margin-top: 0;
            }
        }

        /* ---------- Large desktops ---------- */
        @media (min-width: 1400px) {
            .container {
                max-width: 1040px;
            }

            .header h1 {
                font-size: 2.75rem;
            }
        }

        /* ---------- Very small phones ---------- */
        @media (max-width: 359px) {
            .header h1 {
                font-size: 1.55rem;
            }

            #timer {
                font-size: 1.9rem;
            }

            .controls {
                grid-template-columns: minmax(0, 1fr);
            }

            button {
                min-height: 46px;
            }
        }

        /* ---------- Landscape phones ---------- */
        @media (orientation: landscape) and (max-height: 520px) {
            .header {
                margin-bottom: 14px;
            }

            .header h1 {
                font-size: 1.6rem;
            }

            .header p {
                font-size: 0.9rem;
            }

            #timer {
                margin: 10px 0;
            }
        }

        @media (hover: hover) and (pointer: fine) {
            button:hover:not(:disabled) {
                opacity: 0.85;
                transform: translateY(-1px);
            }
        }

        button:active:not(:disabled) {
            transform: translateY(1px);
        }

        @media (prefers-reduced-motion: reduce) {
            html {
                scroll-behavior: auto;
            }

            button,
            .progress-fill,
            .ring-fill,
            #result,
            #historyCard {
                transition: none;
                animation: none;
            }
        }
    </style>
</head>

<body>

<div class="container">

    <div class="header">
        <h1>⏳ Time Twin AI</h1>
        <p>Smart Study Time Tracker</p>
    </div>

    <div class="card">

        <h2>🎯 Daily Study Goal</h2>

        <p>Enter your daily study goal in hours</p>

        <input
            type="number"
            id="goal"
            placeholder="Example: 4"
            min="0.5"
            max="24"
            step="0.5"
        >

        <p class="goal-hint" id="goalHint">
            Set a goal between 0.5 and 24 hours.
        </p>

    </div>

    <div class="card">

        <h2>👤 Study Details</h2>

        <div class="details-grid">

            <div class="field">
                <label for="studentName">Student name</label>
                <input
                    type="text"
                    id="studentName"
                    placeholder="Enter your name"
                    autocomplete="name"
                    maxlength="40"
                >
            </div>

            <div class="field">
                <label for="studyDate">Study date</label>
                <input
                    type="date"
                    id="studyDate"
                >
            </div>

        </div>

    </div>

    <div class="card study-card">

        <h2>
            📷 Study Camera
            <span class="camera-badge" id="cameraBadge">Camera off</span>
        </h2>

        <div class="camera-stage">

            <video
                id="camera"
                autoplay
                muted
                playsinline>
            </video>

        </div>

        <div class="camera-controls">

            <div id="timer">00:00:00</div>

            <div class="live-progress">

                <div class="live-progress-head">
                    <span>Today's progress</span>
                    <strong id="liveProgressText">0%</strong>
                </div>

                <div
                    class="progress-track"
                    id="liveProgressBar"
                    role="progressbar"
                    aria-label="Daily study goal progress"
                    aria-valuemin="0"
                    aria-valuemax="100"
                    aria-valuenow="0">
                    <div class="progress-fill" id="progressFill"></div>
                </div>

                <p class="live-progress-note" id="liveProgressNote">
                    Enter a daily goal to see your progress.
                </p>

            </div>

            <div class="controls">

                <button
                    id="startBtn"
                    onclick="startStudy()">
                    ▶ Start
                </button>

                <button
                    id="stopBtn"
                    onclick="stopStudy()"
                    disabled>
                    ⏸ Stop
                </button>

                <button
                    id="endBtn"
                    onclick="endStudy()"
                    disabled>
                    ⏹ End
                </button>

            </div>

            <p id="status">
                Camera starting...
            </p>

            <button
                id="cameraBtn"
                onclick="openCamera()"
                hidden>
                🎥 Enable Camera
            </button>

        </div>

    </div>

    <div class="card" id="result">

        <h2>🎉 Your Study Result</h2>

        <div id="percentage">
            <svg viewBox="0 0 120 120" aria-hidden="true">
                <circle class="ring-bg" cx="60" cy="60" r="52"></circle>
                <circle class="ring-fill" id="ringFill" cx="60" cy="60" r="52"></circle>
            </svg>
            <span id="percentageText">0%</span>
        </div>

        <div class="result-stats">

            <div class="result-box">
                <p>📚 Study Time</p>
                <strong>
                    <span id="studyTime">0</span> minutes
                </strong>
            </div>

            <div class="result-box">
                <p>🎯 Daily Goal</p>
                <strong>
                    <span id="goalTime">0</span> hours
                </strong>
            </div>

            <div class="result-box">
                <p>⏸ Pauses</p>
                <strong>
                    <span id="pauseTotal">0</span>
                </strong>
            </div>

            <div class="result-box">
                <p>⏳ Remaining</p>
                <strong>
                    <span id="remainingTime">0</span> min
                </strong>
            </div>

        </div>

        <p id="studentSummary"></p>

        <p id="message"></p>

    </div>

    <div class="card" id="historyCard">

        <h2>🕘 Recent Sessions</h2>

        <p class="history-summary" id="historySummary"></p>

        <div class="history-list" id="historyList"></div>

        <button
            id="clearHistoryBtn"
            type="button"
            onclick="clearHistory()">
            🗑 Clear History
        </button>

    </div>

</div>


<script>

let startTime = 0;
let totalSeconds = 0;
let timerInterval = null;
let studying = false;
let cameraStream = null;
let cameraRequesting = false;
let cameraRequestId = 0;
let pauseCount = 0;
let sessionEnded = true;
let sessionStartedAt = null;

const HISTORY_KEY = "timetwin-history-v1";
const MAX_HISTORY = 8;
const RING_CIRCUMFERENCE = 2 * Math.PI * 52;


function formatStudyDate(value) {

    const parts = value.split("-");

    if (parts.length !== 3) {
        return value;
    }

    const date = new Date(
        Number(parts[0]),
        Number(parts[1]) - 1,
        Number(parts[2])
    );

    if (isNaN(date.getTime())) {
        return value;
    }

    return date.toLocaleDateString(
        undefined,
        {
            day: "numeric",
            month: "short",
            year: "numeric"
        }
    );
}


function setDefaultStudyDate() {

    const dateInput =
        document.getElementById("studyDate");

    if (dateInput.value) {
        return;
    }

    const now = new Date();

    const local = new Date(
        now.getTime()
        - now.getTimezoneOffset() * 60000
    );

    dateInput.value =
        local.toISOString().slice(0, 10);
}


function getCurrentSeconds() {

    let seconds = totalSeconds;

    if (studying) {

        seconds +=
            Math.floor(
                (Date.now() - startTime) / 1000
            );
    }

    return seconds;
}


function formatDuration(seconds) {

    const totalMinutes =
        Math.max(0, Math.round(seconds / 60));

    const hours =
        Math.floor(totalMinutes / 60);

    const minutes =
        totalMinutes % 60;

    if (hours > 0 && minutes > 0) {
        return hours + "h " + minutes + "m";
    }

    if (hours > 0) {
        return hours + "h";
    }

    return minutes + "m";
}


function updateGoalHint() {

    const goal =
        parseFloat(
            document.getElementById("goal").value
        );

    const hint =
        document.getElementById("goalHint");

    if (!goal || goal <= 0) {

        hint.innerText =
            "Set a goal between 0.5 and 24 hours.";

        return;
    }

    const minutes =
        Math.round(goal * 60);

    hint.innerText =
        "= " + minutes + " minute"
        + (minutes === 1 ? "" : "s")
        + " per day";
}


function updateLiveProgress() {

    const goal =
        parseFloat(
            document.getElementById("goal").value
        );

    const fill =
        document.getElementById("progressFill");

    const text =
        document.getElementById("liveProgressText");

    const bar =
        document.getElementById("liveProgressBar");

    const note =
        document.getElementById("liveProgressNote");

    const seconds =
        getCurrentSeconds();

    if (!goal || goal <= 0) {

        fill.style.width = "0%";
        text.innerText = "0%";
        bar.setAttribute("aria-valuenow", "0");

        note.innerText =
            "Enter a daily goal to see your progress.";

        return;
    }

    const percent =
        Math.min(
            100,
            (seconds / (goal * 3600)) * 100
        );

    const rounded =
        Math.min(100, Math.round(percent));

    fill.style.width = percent + "%";
    text.innerText = rounded + "%";
    bar.setAttribute("aria-valuenow", String(rounded));

    if (percent >= 100) {

        note.innerText =
            "🎉 Daily goal complete!";

    } else if (studying) {

        note.innerText =
            formatDuration(goal * 3600 - seconds)
            + " left to reach your goal.";

    } else if (seconds > 0) {

        note.innerText =
            "⏸ Paused • "
            + formatDuration(goal * 3600 - seconds)
            + " left to reach your goal.";

    } else {

        note.innerText =
            "Ready when you are. Press Start.";
    }
}


function setCameraBadge(label, live) {

    const badge =
        document.getElementById("cameraBadge");

    badge.innerText = label;

    badge.classList.toggle(
        "is-live",
        Boolean(live)
    );
}


function readHistory() {

    try {

        const raw =
            localStorage.getItem(HISTORY_KEY);

        const parsed =
            raw ? JSON.parse(raw) : [];

        return Array.isArray(parsed)
            ? parsed
            : [];

    } catch (error) {

        console.log(error);

        return [];
    }
}


function saveHistoryRecord(record) {

    try {

        const history = readHistory();

        history.unshift(record);

        localStorage.setItem(
            HISTORY_KEY,
            JSON.stringify(
                history.slice(0, MAX_HISTORY)
            )
        );

    } catch (error) {

        console.log(error);
    }
}


function makeHistoryItem(record) {

    const item =
        document.createElement("article");

    item.className = "history-item";

    const top =
        document.createElement("div");

    top.className = "history-item-top";

    const duration =
        document.createElement("strong");

    duration.innerText =
        formatDuration(Number(record.seconds) || 0);

    const percentage =
        document.createElement("span");

    percentage.className = "history-percentage";

    const percentValue =
        Math.max(
            0,
            Math.min(100, Number(record.percentage) || 0)
        );

    percentage.innerText =
        (Math.round(percentValue * 10) / 10) + "%";

    top.append(duration, percentage);

    const meta =
        document.createElement("p");

    meta.className = "history-item-meta";

    const metaParts = [];

    if (record.name) {
        metaParts.push("👤 " + record.name);
    }

    if (record.date) {

        metaParts.push(
            "📅 " + formatStudyDate(record.date)
        );

    } else if (record.completedAt) {

        const completed =
            new Date(record.completedAt);

        if (!isNaN(completed.getTime())) {

            metaParts.push(
                "📅 " + completed.toLocaleDateString()
            );
        }
    }

    const pauses =
        Number(record.pauses) || 0;

    if (pauses > 0) {

        metaParts.push(
            "⏸ " + pauses
            + " pause" + (pauses === 1 ? "" : "s")
        );
    }

    meta.innerText =
        metaParts.length > 0
            ? metaParts.join("  •  ")
            : "Study session";

    const bar =
        document.createElement("div");

    bar.className = "history-bar";

    const barFill =
        document.createElement("span");

    barFill.style.width = percentValue + "%";

    bar.append(barFill);

    item.append(top, meta, bar);

    return item;
}


function renderHistory() {

    const card =
        document.getElementById("historyCard");

    const list =
        document.getElementById("historyList");

    const summary =
        document.getElementById("historySummary");

    const history =
        readHistory();

    list.replaceChildren();

    if (history.length === 0) {

        card.classList.remove("is-visible");
        summary.innerText = "";

        return;
    }

    let totalFocusSeconds = 0;

    history.forEach(function (record) {

        totalFocusSeconds +=
            Number(record.seconds) || 0;

        list.append(
            makeHistoryItem(record)
        );
    });

    summary.innerText =
        history.length
        + (history.length === 1 ? " session" : " sessions")
        + " • "
        + formatDuration(totalFocusSeconds)
        + " focused";

    card.classList.add("is-visible");
}


function clearHistory() {

    if (!window.confirm(
        "Clear all saved study sessions from this browser?"
    )) {
        return;
    }

    try {
        localStorage.removeItem(HISTORY_KEY);
    } catch (error) {
        console.log(error);
    }

    renderHistory();
}


async function initCamera() {

    const status = document.getElementById("status");
    const cameraBtn = document.getElementById("cameraBtn");

    cameraBtn.hidden = false;
    cameraBtn.innerText = "🎥 Enable Camera";

    setCameraBadge("Camera off", false);

    if (!navigator.permissions || !navigator.permissions.query) {

        openCamera();

        return;
    }

    try {

        const permission =
            await navigator.permissions.query({ name: "camera" });

        if (permission.state === "granted") {

            cameraBtn.hidden = true;

            openCamera();

        } else if (permission.state === "denied") {

            status.innerText =
                "Camera access is blocked. Allow camera access for this site in your browser settings, then click Try Camera Again.";

            cameraBtn.innerText = "🎥 Try Camera Again";

            setCameraBadge("Blocked", false);

        } else {

            status.innerText =
                "Camera is off. Click Enable Camera to start.";
        }

    } catch (error) {

        openCamera();
    }
}


function getCameraErrorMessage(error) {

    const name = error && error.name;

    if (name === "NotAllowedError" || name === "SecurityError") {

        return "Camera access is blocked. Allow camera access for this site in your browser settings, then click Try Camera Again.";
    }

    if (name === "NotFoundError" || name === "DevicesNotFoundError") {

        return "No camera was found. Connect a webcam and click Try Camera Again.";
    }

    if (name === "NotReadableError" || name === "TrackStartError") {

        return "The camera is being used by another app. Close it and click Try Camera Again.";
    }

    if (name === "OverconstrainedError" || name === "ConstraintNotSatisfiedError") {

        return "The selected camera is not available. Click Try Camera Again.";
    }

    return "Camera could not start. Check browser permissions and click Try Camera Again.";
}


async function openCamera() {

    const video = document.getElementById("camera");
    const status = document.getElementById("status");
    const cameraBtn = document.getElementById("cameraBtn");

    if (cameraRequesting) {
        return;
    }

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {

        status.innerText = window.isSecureContext
            ? "This browser does not support camera access. Try Chrome or Edge."
            : "Camera needs a secure connection. Open the app at localhost or over HTTPS.";

        cameraBtn.hidden = false;

        setCameraBadge("Unsupported", false);

        return;
    }

    cameraRequesting = true;

    const requestId = ++cameraRequestId;
    let cameraTimeout = null;

    cameraBtn.disabled = true;
    cameraBtn.innerText = "Starting camera...";

    setCameraBadge("Starting", false);

    status.innerText = "Requesting camera permission...";

    cameraTimeout = setTimeout(function () {

        if (requestId !== cameraRequestId || video.srcObject) {
            return;
        }

        cameraRequesting = false;

        status.innerText =
            "Camera permission is not responding. Allow camera access in your browser, or open this page in Chrome/Edge, then click Try Camera Again.";

        cameraBtn.hidden = false;
        cameraBtn.disabled = false;
        cameraBtn.innerText = "🎥 Try Camera Again";

        setCameraBadge("No access", false);

    }, 10000);

    try {

        const stream =
            await navigator.mediaDevices.getUserMedia({
                video: {
                    facingMode: "user",
                    width: { ideal: 1280 },
                    height: { ideal: 720 }
                },
                audio: false
            });

        if (requestId !== cameraRequestId) {

            stream
                .getTracks()
                .forEach(track => track.stop());

            return;
        }

        if (cameraStream) {

            cameraStream
                .getTracks()
                .forEach(track => track.stop());
        }

        cameraStream = stream;
        video.srcObject = stream;

        try {
            await video.play();
        } catch (playError) {
            console.log(playError);
        }

        status.innerText =
            "Camera ready. Enter your goal.";

        cameraBtn.hidden = true;
        cameraBtn.innerText = "🎥 Enable Camera";

        setCameraBadge("Live", true);

    } catch (error) {

        if (requestId !== cameraRequestId) {
            return;
        }

        console.log(error);

        status.innerText =
            getCameraErrorMessage(error);

        cameraBtn.hidden = false;
        cameraBtn.innerText = "🎥 Try Camera Again";

        setCameraBadge("Camera off", false);

    } finally {

        clearTimeout(cameraTimeout);

        if (requestId === cameraRequestId) {

            cameraRequesting = false;
            cameraBtn.disabled = false;
        }
    }
}


function startStudy() {

    const goal =
        parseFloat(
            document.getElementById("goal").value
        );

    if (!goal || goal <= 0) {

        alert("Please enter your daily study goal.");

        return;
    }

    if (studying) {
        return;
    }

    if (sessionEnded) {

        totalSeconds = 0;
        pauseCount = 0;
        sessionStartedAt = new Date();
        sessionEnded = false;

        document.getElementById("result").style.display =
            "none";
    }

    startTime = Date.now();

    studying = true;

    document.getElementById("startBtn").disabled = true;

    document.getElementById("stopBtn").disabled = false;

    document.getElementById("endBtn").disabled = false;

    document.getElementById("status").innerText =
        "🔴 Study session running...";

    timerInterval =
        setInterval(updateTimer, 1000);

    updateTimer();
}


function stopStudy() {

    if (!studying) {
        return;
    }

    totalSeconds +=
        Math.floor(
            (Date.now() - startTime) / 1000
        );

    pauseCount += 1;

    studying = false;

    clearInterval(timerInterval);

    timerInterval = null;

    document.getElementById("startBtn").disabled = false;

    document.getElementById("stopBtn").disabled = true;

    document.getElementById("status").innerText =
        "⏸ Study paused. Press Start to continue.";

    updateTimer();
}


function endStudy() {

    if (studying) {

        totalSeconds +=
            Math.floor(
                (Date.now() - startTime) / 1000
            );

        studying = false;
    }

    if (timerInterval !== null) {

        clearInterval(timerInterval);

        timerInterval = null;
    }

    document.getElementById("startBtn").disabled = false;

    document.getElementById("stopBtn").disabled = true;

    document.getElementById("endBtn").disabled = true;

    document.getElementById("status").innerText =
        "✅ Study session ended.";

    updateTimer();

    showResult();

    sessionEnded = true;
}


function updateTimer() {

    const seconds =
        getCurrentSeconds();

    const hours =
        Math.floor(seconds / 3600);

    const minutes =
        Math.floor(
            (seconds % 3600) / 60
        );

    const secs =
        seconds % 60;

    document.getElementById("timer").innerText =
        String(hours).padStart(2, "0")
        + ":"
        + String(minutes).padStart(2, "0")
        + ":"
        + String(secs).padStart(2, "0");

    updateLiveProgress();
}


function showResult() {

    const goal =
        parseFloat(
            document.getElementById("goal").value
        );

    if (!goal || goal <= 0) {

        alert("Please enter your study goal.");

        return;
    }

    const studyMinutes =
        totalSeconds / 60;

    const goalMinutes =
        goal * 60;

    let percentage =
        (studyMinutes / goalMinutes) * 100;

    percentage =
        Math.min(percentage, 100);

    percentage =
        Math.round(percentage * 10) / 10;

    document.getElementById("percentageText").innerText =
        percentage + "%";

    document.getElementById("studyTime").innerText =
        Math.round(studyMinutes * 10) / 10;

    document.getElementById("goalTime").innerText =
        goal;

    document.getElementById("pauseTotal").innerText =
        pauseCount;

    document.getElementById("remainingTime").innerText =
        Math.max(0, Math.ceil(goalMinutes - studyMinutes));

    const studentName =
        document.getElementById("studentName").value.trim();

    const studyDate =
        document.getElementById("studyDate").value;

    const summaryParts = [];

    if (studentName) {
        summaryParts.push("👤 " + studentName);
    }

    if (studyDate) {
        summaryParts.push(
            "📅 " + formatStudyDate(studyDate)
        );
    }

    const summary =
        document.getElementById("studentSummary");

    summary.innerText =
        summaryParts.join("  •  ");

    summary.classList.toggle(
        "is-visible",
        summaryParts.length > 0
    );

    if (totalSeconds > 0) {

        saveHistoryRecord({
            name: studentName,
            date: studyDate,
            seconds: totalSeconds,
            goalHours: goal,
            pauses: pauseCount,
            percentage: percentage,
            startedAt: sessionStartedAt
                ? sessionStartedAt.toISOString()
                : null,
            completedAt: new Date().toISOString()
        });
    }

    renderHistory();


    if (percentage >= 100) {

        document.getElementById("message").innerText =
            "🎉 Excellent! You completed your study goal!";

    } else if (percentage >= 75) {

        document.getElementById("message").innerText =
            "👏 Great progress! You are almost there.";

    } else if (percentage >= 50) {

        document.getElementById("message").innerText =
            "💪 Good job! Keep going consistently.";

    } else {

        document.getElementById("message").innerText =
            "📚 Keep studying! You can reach your goal.";

    }


    const ring =
        document.getElementById("ringFill");

    const ringOffset =
        RING_CIRCUMFERENCE
        * (1 - percentage / 100);

    const result =
        document.getElementById("result");

    result.style.display = "block";

    ring.style.transition = "none";
    ring.style.strokeDashoffset =
        RING_CIRCUMFERENCE;

    void ring.getBoundingClientRect();

    ring.style.transition = "";

    requestAnimationFrame(function () {

        ring.style.strokeDashoffset =
            ringOffset;
    });


    result.scrollIntoView({
        behavior: "smooth"
    });
}


window.addEventListener(
    "load",
    function () {

        setDefaultStudyDate();
        updateGoalHint();
        updateLiveProgress();
        renderHistory();

        const ring =
            document.getElementById("ringFill");

        ring.style.strokeDasharray =
            RING_CIRCUMFERENCE;

        ring.style.strokeDashoffset =
            RING_CIRCUMFERENCE;

        document
            .getElementById("goal")
            .addEventListener("input", function () {

                updateGoalHint();
                updateLiveProgress();
            });

        initCamera();
    }
);

</script>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(PAGE)


@app.route("/save_result", methods=["POST"])
def save_result():

    data = request.get_json(silent=True)

    if data is None:
        return jsonify({
            "status": "error",
            "message": "No data received"
        }), 400

    return jsonify({
        "status": "success"
    })


@app.route("/healthz")
def healthz():
    """Lightweight liveness probe used by Render health checks."""
    return jsonify({
        "status": "ok"
    })


if __name__ == "__main__":
    # Local development only. In production Render runs the app through
    # gunicorn (see Procfile / render.yaml), which binds to $PORT on 0.0.0.0.
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )

