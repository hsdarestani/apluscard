import re

from PIL import Image, ImageOps
from django.conf import settings


ANDROID_NAME = "Lounge Rewards"
ANDROID_ART = "/static/android/play-icon.png?v=lr-20261229"


def android_client(user_agent):
    """Brand all Android clients alike, including existing installs and web links.

    A presentation hint only. Never use it to authorize, filter records or change features.
    """
    return bool(re.search(r"\bAndroid\b|\bLoungeRewardsAndroid/", user_agent or "", re.I))


def app_name(request):
    return ANDROID_NAME if android_client(request.META.get("HTTP_USER_AGENT")) else settings.APP_NAME


def android_notice(value):
    """Translate legacy app labels only. Keep actual venue names and message content."""
    return {
        "SAMS Push funktioniert": "Lounge Rewards · Push funktioniert",
        "SAMS Push-Test erfolgreich": "Lounge Rewards · Push-Test erfolgreich",
        "Diese Test-Mitteilung wurde sicher vom SAMS Server an dein Gerät gesendet.":
            "Diese Test-Mitteilung wurde sicher von Lounge Rewards an dein Gerät gesendet.",
        "Die Push-Verbindung zum neuen SAMS-Server wurde erfolgreich geprüft.":
            "Die Push-Verbindung zu Lounge Rewards wurde erfolgreich geprüft.",
        "SAMS Mitteilungen": "Lounge Rewards · Mitteilungen",
        "SAMS Nachricht": "Lounge Rewards · Nachricht",
        "SAMS Card": ANDROID_NAME,
        "Sams Club Lounge": ANDROID_NAME,
        "SAMS CLUB LOUNGE": ANDROID_NAME,
        "SAMS Club Lounge": ANDROID_NAME,
        "SCL": ANDROID_NAME,
    }.get(value, value)


BRAND_ICON_RELATIVE_PATH = ("mobile", "assets", "icon-only.png")
BRAND_ASSET_VERSION = "scl-20260725"


def load_brand_icon(size):
    """Load the exact store/native icon and resize it without redesigning it."""
    path = settings.BASE_DIR.joinpath(*BRAND_ICON_RELATIVE_PATH)
    try:
        with Image.open(path) as source:
            return ImageOps.fit(
                source.convert("RGBA"),
                (size, size),
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.5),
            )
    except (FileNotFoundError, OSError):
        return None
