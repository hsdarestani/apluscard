from django import template

from ..branding import android_notice

register = template.Library()

LABELS = {
    "OWNER": "Inhaber",
    "MANAGER": "Leitung",
    "STAFF": "Mitarbeiter",
    "ACTIVE": "Aktiv",
    "BLOCKED": "Gesperrt",
    "CLOSED": "Geschlossen",
    "SILVER": "Silber",
    "GOLD": "Gold",
    "PLATINUM": "Platin",
    "TOPUP": "Aufladung",
    "PURCHASE": "Zahlung",
    "TIP": "Trinkgeld",
    "REFUND": "Erstattung",
    "BONUS": "Bonus",
    "ADJUSTMENT": "Korrektur",
    "PENDING": "Wartet auf Bestätigung",
    "CONFIRMED": "Bestätigt",
    "CANCELLED": "Storniert",
    "EXPIRED": "Abgelaufen",
    "ALL": "Alle",
    "WEB": "Browser",
}


@register.filter
def sams_label(value):
    return LABELS.get(str(value), value)


@register.filter
def notice_text(value, android):
    return android_notice(value) if android else value
