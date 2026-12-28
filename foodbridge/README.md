# FoodBridge AI

AI prototype for **UN SDG 12 (Responsible Consumption and Production)**: predict surplus food
and redistribute it to NGOs while it is still safe.

## Features
- Surplus prediction (Random Forest)
- One-sentence donation entry (rule-based text parsing)
- "Collect before" safety window; expired food is blocked
- NGO matching and ranking, claim and collection tracking
- Assistant (TF-IDF intent matching)
- Impact dashboard

## Run
Needs Python 3.10 or newer.

    python -m venv venv
    source venv/bin/activate        # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    python seed.py                  # optional sample data
    python app.py                   # open http://127.0.0.1:5000

On macOS, if port 5000 is busy: `PORT=5001 python app.py`.

## Test

    python -m pytest -q

## Layout
`app.py` routes · `core/` AI and logic · `templates/`, `static/` interface · `tests/` · `docs/` report builder and screenshots

## Limitations
Training data is synthetic, NGOs are fictional samples, safety windows and impact figures are
estimates, and there is no login. Do not use it to decide whether real food is safe to eat.

## Licence
MIT
