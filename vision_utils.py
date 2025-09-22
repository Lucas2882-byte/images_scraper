import json
from typing import List, Tuple, Dict, Any

from google.cloud import vision
from google.oauth2 import service_account
import streamlit as st


def _client_from_secrets() -> vision.ImageAnnotatorClient | None:
    """If running on Streamlit Cloud, build a Vision client from st.secrets.[gcp].credentials_json."""
    try:
        creds_json = st.secrets["gcp"]["credentials_json"]
    except Exception:
        return None
    credentials = service_account.Credentials.from_service_account_info(json.loads(creds_json))
    return vision.ImageAnnotatorClient(credentials=credentials)


def get_vision_client() -> vision.ImageAnnotatorClient:
    """Return a Vision client using either Streamlit secrets or default env (GOOGLE_APPLICATION_CREDENTIALS)."""
    client = _client_from_secrets()
    if client is not None:
        return client
    # Falls back to Application Default Credentials (env var or metadata on GCP)
    return vision.ImageAnnotatorClient()


def extract_labels(client: vision.ImageAnnotatorClient, image_bytes: bytes, *, max_labels: int = 10,
                   min_score: float = 0.5, include_web: bool = False) -> tuple[list[str], dict]:
    """Call Vision label detection (and optional web detection) and return a list of keywords + raw details.

    Returns (keywords, details_dict)
    """
    image = vision.Image(content=image_bytes)

    response = client.label_detection(image=image, max_results=max_labels)
    if response.error.message:
        raise RuntimeError(response.error.message)

    labels = [
        (lbl.description.strip(), float(lbl.score))
        for lbl in (response.label_annotations or [])
        if lbl.description and float(lbl.score) >= min_score
    ]

    keywords: list[str] = [name for name, _ in labels]

    web_entities: list[tuple[str, float]] = []
    if include_web:
        web_resp = client.web_detection(image=image)
        if web_resp.error.message:
            raise RuntimeError(web_resp.error.message)
        entities = getattr(web_resp, "web_detection", None)
        if entities and entities.web_entities:
            for ent in entities.web_entities:
                if ent.description and ent.score is not None and float(ent.score) >= min_score:
                    web_entities.append((ent.description.strip(), float(ent.score)))
            # merge, favoring unique words
            for name, score in web_entities:
                if name not in keywords:
                    keywords.append(name)

    details = {
        "labels": [{"description": n, "score": s} for n, s in labels],
        "web_entities": [{"description": n, "score": s} for n, s in web_entities],
    }

    # ensure max total unique keywords roughly respected
    if len(keywords) > max_labels:
        keywords = keywords[:max_labels]

    return keywords, details
