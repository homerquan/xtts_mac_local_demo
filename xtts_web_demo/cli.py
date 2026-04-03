from __future__ import annotations

import argparse
import sys
import webbrowser

import uvicorn


def _validate_python() -> None:
    version = sys.version_info
    if version < (3, 11) or version >= (3, 12):
        current = f"{version.major}.{version.minor}.{version.micro}"
        raise SystemExit(
            "XTTS Mac Local Demo requires Python 3.11.x because Coqui TTS 0.22 "
            f"does not install reliably on {current}. Recreate your venv with Python 3.11 "
            "and run pip install -r requirements.txt again."
        )


def main() -> None:
    _validate_python()
    parser = argparse.ArgumentParser(description="Launch the XTTS local web demo")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind")
    parser.add_argument("--no-browser", action="store_true", help="Do not open a browser tab")
    args = parser.parse_args()

    if not args.no_browser:
        webbrowser.open(f"http://{args.host}:{args.port}")

    uvicorn.run(
        "xtts_web_demo.server:app",
        host=args.host,
        port=args.port,
        reload=False,
        log_level="info",
    )


if __name__ == "__main__":
    main()
