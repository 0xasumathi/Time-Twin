
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Time Twin AI</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            min-height: 100vh;
            background: linear-gradient(135deg, #071952, #088395, #35A29F);
            color: white;
            padding: 25px;
        }

        .container {
            max-width: 850px;
            margin: auto;
        }

        .header {
            text-align: center;
            margin-bottom: 25px;
        }

        .header h1 {
            font-size: 42px;
            color: #ffffff;
            margin-bottom: 8px;
        }

        .header p {
            color: #dffcff;
            font-size: 18px;
        }

        .card {
            background: rgba(255, 255, 255, 0.12);
            border-radius: 20px;
            padding: 25px;
            margin-bottom: 20px;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.25);
        }

        .card h2 {
            margin-top: 0;
            color: #ffffff;
        }

        input {
            width: 230px;
            padding: 13px;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            text-align: center;
            outline: none;
        }

        video {
            width: 100%;
            max-width: 650px;
            height: 350px;
            background: black;
            border-radius: 15px;
            object-fit: cover;
            margin: 15px 0;
        }

        #timer {
            font-size: 50px;
            font-weight: bold;
            color: #7CFFCB;
            margin: 20px;
        }

        button {
            border: none;
            border-radius: 10px;
            padding: 14px 25px;
            margin: 6px;
            color: white;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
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

        button:hover {
            opacity: 0.85;
        }

        button:disabled {
            opacity: 0.45;
            cursor: not-allowed;
        }

        #status {
            color: #dffcff;
            margin-top: 15px;
        }

        #result {
            display: none;
        }

        #percentage {
            width: 170px;
            height: 170px;
            border-radius: 50%;
            border: 10px solid #7CFFCB;
            background: #071952;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 25px auto;
            font-size: 42px;
            font-weight: bold;
            color: #7CFFCB;
        }

        .result-box {
            display: inline-block;
            background: rgba(0, 0, 0, 0.25);
            padding: 18px;
            border-radius: 15px;
            margin: 8px;
            min-width: 190px;
        }

        .result-box p {
            color: #bdeff0;
        }

        .result-box strong {
            font-size: 24px;
        }

        #message {
            font-size: 19px;
            color: #7CFFCB;
            margin-top: 15px;
        }

        @media (max-width: 600px) {
            body {
                padding: 12px;
            }

            .header h1 {
                font-size: 30px;
            }

            video {
                height: 260px;
            }

            #timer {
                font-size: 38px;
            }

            button {
                width: 90%;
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

    </div>

    <div class="card">

        <h2>📷 Study Camera</h2>

        <video
            id="camera"
            autoplay
            muted
            playsinline>
        </video>

        <div id="timer">00:00:00</div>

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

        <p id="status">
            Camera starting...
        </p>

    </div>

    <div class="card" id="result">

        <h2>🎉 Your Study Result</h2>

        <div id="percentage">0%</div>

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

        <p id="message"></p>

    </div>

</div>


<script>

let startTime = 0;
let totalSeconds = 0;
let timerInterval = null;
let studying = false;


async function openCamera() {

    const video = document.getElementById("camera");
    const status = document.getElementById("status");

    try {

        const stream =
            await navigator.mediaDevices.getUserMedia({
                video: true,
                audio: false
            });

        video.srcObject = stream;

        status.innerText =
            "Camera ready. Enter your goal.";

    } catch (error) {

        console.log(error);

        status.innerText =
            "Camera permission denied. Timer still works.";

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
}


function updateTimer() {

    let seconds = totalSeconds;

    if (studying) {

        seconds +=
            Math.floor(
                (Date.now() - startTime) / 1000
            );
    }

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

    document.getElementById("percentage").innerText =
        percentage + "%";

    document.getElementById("studyTime").innerText =
        Math.round(studyMinutes * 10) / 10;

    document.getElementById("goalTime").innerText =
        goal;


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


    document.getElementById("result").style.display =
        "block";


    document.getElementById("result").scrollIntoView({
        behavior: "smooth"
    });
}


window.addEventListener(
    "load",
    openCamera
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


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )

