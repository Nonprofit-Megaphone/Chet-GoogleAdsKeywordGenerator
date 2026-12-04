"""Template for keys.py, which is gitignored and never committed.

Copy to keys.py and fill in the placeholder values before deploying.

The Google Ads part is NOT a placeholder: those credentials are read from Secret
Manager at import time and must not be pasted in here. Before 2026-12-04 this file
built the client from a google-ads.yaml sitting next to it, which held one person's
refresh token. When that person's account closed, every Google Ads call in the app
started failing with TWO_STEP_VERIFICATION_NOT_ENROLLED -- and because the app
catches the exception and still returns HTTP 200, nothing alerted and the request
logs looked healthy for weeks.

The secret is shared with the Automated Stats and Compliance Report jobs, since all
three talk to MCC 9136996873. Granting a new deployment access to it:

    gcloud secrets add-iam-policy-binding google-ads-credentials \
      --project=npm-automated-stats-ads \
      --member="serviceAccount:<service-account>" \
      --role="roles/secretmanager.secretAccessor"
"""
import base64
import json
import os

import google.auth
from google.auth.transport.requests import AuthorizedSession
from google.ads.googleads.client import GoogleAdsClient

ADS_SECRET_PROJECT = os.environ.get("ADS_SECRET_PROJECT", "npm-automated-stats-ads")
ADS_SECRET_ID = os.environ.get("ADS_SECRET_ID", "google-ads-credentials")


def _load_ads_config():
    creds, _ = google.auth.default(
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    url = (
        f"https://secretmanager.googleapis.com/v1/projects/{ADS_SECRET_PROJECT}"
        f"/secrets/{ADS_SECRET_ID}/versions/latest:access"
    )
    response = AuthorizedSession(creds).get(url, timeout=30)
    response.raise_for_status()
    payload = base64.b64decode(response.json()["payload"]["data"]).decode("utf-8")
    config = json.loads(payload)
    config.setdefault("use_proto_plus", True)
    return config


client = GoogleAdsClient.load_from_dict(_load_ads_config())

# Everything below is still a local value. Fill these in.
open_ai_key = "sk-REPLACE-ME"
spyfu_key = "REPLACE-ME"
secret_key = "REPLACE-ME"  # Flask session key
oxy_creds = "REPLACE-ME", "REPLACE-ME"  # Oxylabs user, password
