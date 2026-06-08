"""
app.py — Streamlit UI and entry point for the library cataloging tool.

Run with:
    streamlit run app.py

Orchestrates the six-stage pipeline for one item at a time:
    Stage 1  Upload      — operator uploads 3 photos (cover, first page, abstract)
    Stage 2  Preprocess  — clean and base64-encode the images
    Stage 3  Extract     — vision model returns structured fields
    Stage 4  Review       — HUMAN GATE: operator verifies/edits the fields
    Stage 5  Submit      — Playwright enters approved data into Midad
    Stage 6  Log         — persist the result to SQLite

The UI is in Arabic and rendered right-to-left. All core logic lives in the
`core` package so this Streamlit layer stays a thin, replaceable shell.

STATUS: Skeleton only — the full UI is built in Step 5 (Midad wiring in Step 6).
"""

import streamlit as st

import config
from core import database


def main() -> None:
    """Render the Streamlit app and run the pipeline. Implemented in Step 5."""
    # init_db() will run here on startup so the records table always exists.
    raise NotImplementedError("Implemented in build Step 5.")


# Streamlit executes this module top-to-bottom with __name__ == "__main__".
if __name__ == "__main__":
    main()
