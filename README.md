# DigitalSense — Interactive digital literacy simulator

Django implementation aligned with the **DigitalSense** project brief: scenario-based simulations, instant feedback, scoring, user dashboard (Chart.js), and an admin panel to manage scenarios and categories.

## Quick start

```bash
cd /Users/johnieaaradhana/Desktop/MYWEB
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_scenarios
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

- **Simulations** — guest play works; **register** to record attempts on the dashboard.
- **Admin** — add/edit scenarios, choices, explanations, categories, and view attempt analytics.

## Project structure (MVT)

- `digitalsense/` — project settings and root URLs.
- `simulator/` — models (`Scenario`, `Choice`, `Attempt`), views, templates, static CSS, seed command.

## Note on the PDF filename

The document describes **DigitalSense** (digital literacy), not mathematics — the implementation follows that specification.
