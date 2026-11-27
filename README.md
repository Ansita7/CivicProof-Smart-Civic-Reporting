# CivicProof – Smart Civic Reporting

A mobile-first civic issue reporting prototype. Citizens can submit a report by text or browser speech recognition, attach a photo, add a landmark or GPS coordinates, and track a complaint ID. A separate demo authority dashboard lists reports and allows status updates.

## Features

- Citizen reporting with text, optional photo, and voice-to-text (where supported by the browser).
- Language selection for English, Hindi and Odia speech-recognition locale hints. Actual language accuracy depends on the browser speech service and device.
- Editable transcript: users review the recognized words before submission.
- Basic keyword-based issue categorization.
- Basic nearby duplicate flagging when GPS coordinates are available.
- SQLite storage and complaint IDs.
- Authority dashboard with report counts and status updates.
- Complaint tracking by ID.

## Run locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000

For microphone and geolocation access, browsers generally require localhost or HTTPS. Allow microphone/location permissions when prompted.

## GitHub upload

1. Create a new GitHub repository named `civicproof`.
2. Extract this ZIP.
3. Upload the files and folders to the repository, or run:

```bash
git init
git add .
git commit -m "Initial CivicProof prototype"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/civicproof.git
git push -u origin main
```

## Important prototype limitations

This is a working MVP scaffold, not a production municipal platform.

- Speech recognition uses the browser's Web Speech API when available. It may send audio to the browser vendor's speech service; check the browser's privacy behavior before using real citizen data.
- The current category classifier is keyword-based, not a trained AI model.
- Duplicate detection is a simple coordinate-radius check, not semantic image/text matching.
- SQLite is suitable for a local demo. Use PostgreSQL + PostGIS for a deployed multi-user service.
- There is no real municipal authority integration, identity verification, moderation, or secure admin login. The demo dashboard is not protected.
- Do not upload sensitive personal information. Use synthetic/demo reports during presentations.

## Suggested next upgrades

1. Add secure citizen/admin authentication and role-based access.
2. Replace keyword classification with a tested multilingual model.
3. Add proper Odia/Hindi speech recognition with confidence scores and confirmation.
4. Use PostGIS and distance-based duplicate clustering.
5. Add moderation, audit logs, rate limiting, and privacy/retention controls.
6. Add verified resolution evidence and citizen feedback.
