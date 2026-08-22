"""
core package — the building blocks of the cataloging pipeline.

Each module here is single-purpose and decoupled from the Streamlit UI so the
same logic can be reused if the app is later ported to a desktop framework:

    image_processing  — Stage 2: clean and base64-encode uploaded photos.
    extraction        — Stage 3: call the vision model and validate its JSON.
    midad_automation  — Stage 5: drive the Midad web form with Playwright.
    database          — Stage 6: persist every processed item to SQLite,
                        plus the local single account (V2 Step 23).
    auth              — password hashing/verification only (pure, no I/O).
"""
