# XTTS Mac Local Demo

A small local XTTS demo for macOS with:
- Apple Silicon acceleration through PyTorch MPS when available
- FastAPI backend
- Simple browser UI
- One CLI to launch the app

## What it does

- Detects `mps` on Apple Silicon and uses it automatically
- Loads `xtts_v2`
- Lets you upload a speaker WAV file
- Generates speech and returns a playable/downloadable WAV

## Notes

- Best on Apple Silicon Macs (M1/M2/M3/M4)
- First model load can take a while because weights need to download
- Use Python 3.11.x for this repo. `TTS==0.22.0` does not install cleanly on Python 3.9 here, and it does not publish wheels for Python 3.12.
- If MPS gives trouble on your machine, set `XTTS_DEVICE=cpu` before launch.

## Quick start

```bash
PYENV_VERSION=3.11.11 pyenv exec python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

If your shell is already using Python 3.11, a regular `python3 -m venv .venv` is fine too.

Then open:

```text
http://127.0.0.1:8000
```

## Force CPU

```bash
XTTS_DEVICE=cpu python app.py
```

## Change host/port

```bash
python app.py --host 0.0.0.0 --port 8080
```

## Files

- `app.py` — one-command launcher
- `xtts_web_demo/server.py` — FastAPI app and XTTS inference
- `xtts_web_demo/static/index.html` — simple UI
