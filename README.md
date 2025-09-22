# Photo Keywords (Google Vision + Streamlit)

Upload a photo → get keywords/labels describing what’s inside, powered by Google Cloud Vision. Built with Streamlit.

## Features
- Upload JPG/PNG/WEBP
- Adjustable max keywords & min confidence
- Optional Web Detection entities
- Copy-ready hashtags

## Setup
1. Create a GCP project → enable **Vision API**
2. Create a **service account** → download a **JSON key**
3. Local dev credentials:
   - macOS/Linux: `export GOOGLE_APPLICATION_CREDENTIALS=/abs/path/key.json`
   - Windows (PowerShell): `$env:GOOGLE_APPLICATION_CREDENTIALS="C:\\path\\to\\key.json"`
4. Install & run:
   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   streamlit run streamlit_app.py
   ```

## Streamlit Community Cloud (optional)
- Push to GitHub. App file: `streamlit_app.py`
- In **App > Settings > Secrets**, add:
  ```toml
  [gcp]
  credentials_json = """
  { ... your service account JSON ... }
  """
  ```

## Notes
- **Billing/quotas**: Vision Label Detection is billable after free tier.
- **Privacy**: Images are sent to Google for analysis. Avoid sensitive content.
- **Common errors**
  - `UNAUTHENTICATED` → credentials not set correctly
  - `PermissionDenied` → missing role like `roles/visionai.user`
