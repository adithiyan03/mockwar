"""WSGI entry point for the Flask application."""

from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()

from app.factory import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
