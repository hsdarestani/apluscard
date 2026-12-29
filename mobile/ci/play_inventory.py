"""Inspect the existing app via an empty Publisher edit. Never upload or commit."""
import base64
import json
import os
import re
from urllib.parse import quote

from google.auth.transport.requests import AuthorizedSession
from google.oauth2.service_account import Credentials

PACKAGE = "de.aplussolution.samscard"
BASE = f"https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{PACKAGE}/edits"
SCOPE = "https://www.googleapis.com/auth/androidpublisher"
OLD = re.compile(r"\bsam[’']?s\b|\bscl\b", re.I)


def report(session):
    def call(method, url, **kwargs):
        response = session.request(method, url, timeout=30, **kwargs)
        if not response.ok:
            error = response.json().get("error", {})
            message = error.get("message", "").replace("\n", " ")[:220]
            raise RuntimeError(f"Play {method} returned {response.status_code} {message}")
        return response.json() if response.content else {}

    edit = call("POST", BASE, json={})
    root = BASE + "/" + quote(edit["id"], safe="")
    try:
        codes = set()
        for kind in ("bundles", "apks"):
            found = sorted(int(item["versionCode"]) for item in call("GET", root + "/" + kind).get(kind, []))
            codes.update(found)
            print(f"{kind} codes {found}")
        for i, track in enumerate(call("GET", root + "/tracks").get("tracks", [])):
            name = track["track"]
            public_name = name if name in {"production", "alpha", "beta", "internal"} else f"custom-{i}"
            releases = []
            for release in track.get("releases", []):
                versions = sorted(int(code) for code in release.get("versionCodes", []))
                codes.update(versions)
                releases.append((release.get("status"), versions))
            print(f"Track {public_name} {releases}")
        if not codes:
            raise RuntimeError("No current Play codes returned")
        print(f"Maximum returned by Play {max(codes)}. Next code {max(codes) + 1}.", flush=True)
        for listing in call("GET", root + "/listings").get("listings", []):
            lang = quote(listing["language"], safe="")
            fields = ["title", "shortDescription", "fullDescription"]
            flags = [f for f in fields if OLD.search(listing.get(f, ""))]
            print(f"{lang} title matches {listing.get('title') == 'Lounge Rewards'}, legacy fields {flags}")
            for kind in ("icon", "featureGraphic", "phoneScreenshots", "sevenInchScreenshots", "tenInchScreenshots"):
                images = call("GET", f"{root}/listings/{lang}/{kind}").get("images", [])
                print(f"{kind} {len(images)} hashes {[im.get('sha256', '') for im in images]}")
    finally:
        call("DELETE", root)
        print("Discarded empty inventory edit.")


if __name__ == "__main__":
    info = json.loads(base64.b64decode(os.environ["GOOGLE_PLAY_SERVICE_ACCOUNT_JSON_BASE64"]))
    credentials = Credentials.from_service_account_info(info, scopes=[SCOPE])
    with AuthorizedSession(credentials) as session:
        report(session)
