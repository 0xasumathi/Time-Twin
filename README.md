# Time Twin AI

A smart study time tracker built with Flask and a single self-contained page.
It times study sessions against a daily goal, shows a live progress bar and
camera preview, and keeps recent sessions in the browser's local storage.

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python timetwin.py
```

Open <http://127.0.0.1:5000>.

> The camera only works on `localhost` or over HTTPS. Browsers block
> `getUserMedia()` on plain HTTP addresses such as `http://192.168.x.x:5000`.

## Deploy on Render (gunicorn)

The repo is already configured for Render. Two ways to deploy:

### Option A - Blueprint (recommended)

1. Push this repo to GitHub.
2. In the Render Dashboard choose **New → Blueprint** and select the repo.
3. Render reads `render.yaml` and creates the web service automatically.

### Option B - Manual web service

Create a **New → Web Service** and use:

| Setting          | Value                                                                            |
| ---------------- | -------------------------------------------------------------------------------- |
| Language         | Python 3                                                                          |
| Build Command    | `pip install -r requirements.txt`                                                 |
| Start Command    | `gunicorn timetwin:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60` |
| Health Check Path| `/healthz`                                                                        |

Render injects `PORT` (default `10000`), so gunicorn must bind to
`0.0.0.0:$PORT`. The `Procfile` contains the same start command for hosts that
read it.

### Notes

- The Python version is pinned in `.python-version` (`3.13`).
- The app has no database or server-side storage; session history lives in the
  visitor's browser via `localStorage`. No persistent disk is needed.
- Render serves the app over HTTPS, so the camera works on the deployed URL.
- On the free plan the service sleeps after inactivity; the first request after
  that takes a few seconds to wake it up.

## Project files

| File               | Purpose                                        |
| ------------------ | ---------------------------------------------- |
| `timetwin.py`      | Flask app, HTML, CSS and JavaScript            |
| `requirements.txt` | Flask and gunicorn pins                        |
| `Procfile`         | Production start command (gunicorn)            |
| `render.yaml`      | Render Blueprint / deployment settings         |
| `.python-version`  | Python version for Render and local managers   |
