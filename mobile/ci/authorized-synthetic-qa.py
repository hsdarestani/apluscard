"""Authorized, isolated signed Android acceptance. Never operate on a real wallet."""
import json
import os
import re
import secrets
import subprocess
import sys
import time
from pathlib import Path
from xml.etree import ElementTree as ET

PKG = "de.aplussolution.samscard"
USERNAME = "loungeqa20261229p0"
EMAIL = "loungeqa20261229p0@example.invalid"
MARKER = "Synthetic QA customer: Lounge Rewards P0 Android recovery 2026-12-29; owner authorized"
RUN = os.environ.get("GITHUB_RUN_ID", "local") + "-" + os.environ.get("GITHUB_RUN_ATTEMPT", "1")
TITLE = "Lounge Rewards QA " + RUN
EVIDENCE = Path("device-evidence")
EVIDENCE.mkdir(exist_ok=True)
results = {"run": RUN, "package": PKG, "version": "1.0.4 (7)", "signed_apk_sha256": "9d84d81011f214a8eebb578e94a66b9645a48a73ac60a6a237b025738e70fe9a"}
REMOTE = r'''
import json
from decimal import Decimal
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from cards.models import Business, BusinessSettings, Wallet, MemberProfile, Membership, PushDevice, AppNotification
from cards.compliance_models import TestWalletMarker
from cards.compliance_qr import resolve_identity_qr, resolve_payment_qr
from cards.push_models import PushDelivery
from cards.legal_models import LegalConfiguration

User = get_user_model()
def guarded(user, marker, email):
    assert user.email == email and not user.is_staff and not user.is_superuser
    assert not Membership.objects.filter(user=user).exists()
    wallets = Wallet.objects.filter(owner=user)
    assert wallets.count() == 1
    w = wallets.get()
    assert TestWalletMarker.objects.filter(wallet=w, reason=marker).count() == 1
    assert w.balance == Decimal("0.00") and w.monthly_topup_total == Decimal("0.00")
    assert not w.ledger_entries.exists() and not w.payment_requests.exists()
    return w

def execute(p):
    u = User.objects.filter(username=p["username"]).first()
    if p["action"] == "cleanup" and u is None:
        return {"created": False, "deactivated": True}
    if p["action"] == "provision":
        with transaction.atomic():
            if u is None:
                assert not User.objects.filter(email__iexact=p["email"]).exists()
                b = Business.objects.get(slug=settings.DEFAULT_BUSINESS_SLUG, is_active=True)
                assert BusinessSettings.objects.filter(business=b).exists()
                assert LegalConfiguration.objects.filter(business=b).exists()
                u = User.objects.create_user(username=p["username"], email=p["email"],
                    first_name="Synthetic Lounge", last_name="QA Only", password=p["password"])
                MemberProfile.objects.create(user=u, age_confirmed=True, email_verified=True,
                    email_verified_at=timezone.now())
                w = Wallet.objects.create(business=b, owner=u, display_name="Synthetic Lounge QA Only",
                    email=p["email"])
                TestWalletMarker.objects.create(wallet=w, reason=p["marker"])
            else:
                w = guarded(u, p["marker"], p["email"])
                assert not u.is_active and w.status == Wallet.Status.CLOSED
                assert not PushDevice.objects.filter(user=u, is_active=True).exists()
                u.is_active = True
                u.set_password(p["password"])
                u.save(update_fields=["is_active","password"])
                w.status = Wallet.Status.ACTIVE
                w.save(update_fields=["status","updated_at"])
            w = guarded(u, p["marker"], p["email"])
            assert u.is_active and w.status == Wallet.Status.ACTIVE
            return {"marked": True, "zero_balance": True, "real_transactions": 0}
    assert u is not None
    w = guarded(u, p["marker"], p["email"])
    action = p["action"]
    if action == "cleanup":
        with transaction.atomic():
            u.is_active = False
            u.set_unusable_password()
            u.save(update_fields=["is_active","password"])
            w.status = Wallet.Status.CLOSED
            w.save(update_fields=["status","updated_at"])
            PushDevice.objects.filter(user=u).update(is_active=False)
            # Cancel only any unfinished test notification for this exact synthetic user.
            PushDelivery.objects.filter(notification__recipient=u,
                notification__data__qa_marker=p["marker"],
                status__in=[PushDelivery.Status.PENDING, PushDelivery.Status.RETRY]).update(
                status=PushDelivery.Status.SKIPPED, processed_at=timezone.now(),
                last_error="Synthetic QA account deactivated")
        u.refresh_from_db(); w.refresh_from_db()
        guarded(u, p["marker"], p["email"])
        assert not u.is_active and not u.has_usable_password() and w.status == Wallet.Status.CLOSED
        assert not PushDevice.objects.filter(user=u, is_active=True).exists()
        assert resolve_identity_qr(str(w.qr_token), business=w.business) is None
        return {"created": True, "marked": True, "deactivated": True, "wallet_closed": True,
                "zero_balance": True, "ledger_entries": 0, "payment_requests": 0, "active_devices": 0,
                "qr_resolves_after_deactivation": False}
    assert u.is_active and w.status == Wallet.Status.ACTIVE
    if action == "qr":
        code = p["code"]
        assert resolve_identity_qr(code, business=w.business).pk == w.pk
        assert resolve_payment_qr(code, business=w.business).pk == w.pk
        return {"decoded_native_qr_matches_marked_wallet": True, "identity_resolver": True, "payment_resolver_read_only": True}
    devices = PushDevice.objects.filter(user=u, is_active=True)
    if action == "devices":
        return {"android": devices.filter(platform=PushDevice.Platform.ANDROID).count(), "total": devices.count()}
    if action == "send":
        assert devices.count() == 1 and devices.filter(platform=PushDevice.Platform.ANDROID).count() == 1
        assert not AppNotification.objects.filter(recipient=u, data__qa_run=p["run"]).exists()
        n = AppNotification.objects.create(recipient=u, business=w.business,
            kind=AppNotification.Kind.SYSTEM, title=p["title"],
            body="Synthetic QA notification only. No payment or balance change.",
            data={"url":"/mitteilungen/", "qa_marker":p["marker"], "qa_run":p["run"]})
        return {"notification_created": True, "target_android_count": 1, "notification_id": n.pk}
    if action == "delivery":
        n = AppNotification.objects.get(recipient=u, data__qa_run=p["run"], data__qa_marker=p["marker"])
        d = PushDelivery.objects.filter(notification=n).first()
        if d is None:
            return {"status":"QUEUING"}
        return {"status":d.status, "sent_count":d.sent_count, "attempts":d.attempts,
                "notification_id":n.pk, "error_present":bool(d.last_error)}
    raise AssertionError("Unknown QA action")

print("QA_RESULT:" + json.dumps(execute(payload), sort_keys=True))
'''

def save():
    (EVIDENCE / "acceptance.json").write_text(json.dumps(results, indent=2, sort_keys=True))

def record(key, value):
    results[key] = value
    save()
    print("QA " + key + ": " + json.dumps(value, sort_keys=True), flush=True)

def remote(action, **extra):
    payload = dict(username=USERNAME, email=EMAIL, marker=MARKER, action=action, run=RUN, title=TITLE, **extra)
    script = "payload = " + repr(payload) + "\n" + REMOTE
    host = os.environ["SSH_HOST"]
    assert host == "217.160.50.71"
    cmd = ["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=15",
        "-i", str(Path.home()/".ssh"/"strato_sams"), "-p", "22", "root@" + host,
        "cd /root/apluscard && docker compose exec -T web python manage.py shell"]
    result = subprocess.run(cmd, input=script, text=True, capture_output=True, timeout=60)
    # Never log remote script, QR token, password, or raw exception output.
    match = re.search(r"QA_RESULT:(\{[^\n]+\})", result.stdout)
    if result.returncode or not match:
        raise RuntimeError("Guarded production phase failed: " + action)
    return json.loads(match.group(1))

def adb(*args, binary=False):
    p = subprocess.run(["adb", *map(str,args)], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=not binary, timeout=35)
    if p.returncode:
        raise RuntimeError("ADB operation failed")
    return p.stdout

def shell(*args):
    return adb("shell", *args).strip()

def ui():
    shell("uiautomator","dump","/sdcard/window.xml")
    return ET.fromstring(adb("exec-out","cat","/sdcard/window.xml",binary=True))

def label(n):
    return (n.get("text","") + " " + n.get("content-desc","")).strip()

def labels(t):
    return " ".join(label(n) for n in t.iter())

def bounds(n):
    return tuple(map(int,re.findall(r"\d+",n.get("bounds",""))))

def visible(n):
    b=bounds(n)
    return len(b)==4 and b[2]>b[0] and b[3]>b[1]

def find(t, pattern):
    candidates=[n for n in t.iter() if visible(n) and re.search(pattern,label(n),re.I)]
    return next((n for n in candidates if n.get("clickable")=="true"), candidates[0] if candidates else None)

def tap(n):
    assert n is not None and visible(n), "Accessible control not found"
    x1,y1,x2,y2=bounds(n)
    shell("input","tap",(x1+x2)//2,(y1+y2)//2)

def wait(pattern, stage, seconds=100):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        try:
            t=ui()
            allow=find(t,r"^(Allow|Zulassen)$")
            if allow is not None:
                tap(allow); time.sleep(.8); continue
            if re.search(pattern,labels(t),re.I):
                return t
        except (RuntimeError,ET.ParseError,subprocess.TimeoutExpired):
            pass
        time.sleep(1)
    try:
        print("QA UI timeout stage="+stage+" emulator_devices="+str(len([x for x in adb("devices").splitlines() if "\tdevice" in x])),flush=True)
        t=ui()
        print("QA UI diagnostic markers: "+json.dumps({k:bool(re.search(v,labels(t),re.I)) for k,v in {"landing":"Dein Abend|Mitglied werden|Deine Lounge","login":"Passwort|Bei Lounge Rewards anmelden","legal":"Bitte kurz bestätigen","card":"Verfügbares Guthaben|QR-Code der Mitgliedskarte","error":"Fehler|nicht möglich|not responding","launcher":"Lounge Rewards|Gmail|Google"}.items()}),flush=True)
    except Exception:
        print("QA UI diagnostics unavailable; emulator connection may be lost",flush=True)
    raise AssertionError("UI state missing: " + stage)

def swipe(up=True):
    w,h=map(int,re.findall(r"\d+",shell("wm","size"))[-2:])
    y1,y2=(int(h*.78),int(h*.32)) if up else (int(h*.32),int(h*.78))
    shell("input","swipe",w//2,y1,w//2,y2,400)
    time.sleep(.5)

def screenshot():
    return adb("exec-out","screencap","-p",binary=True)

def hide_keyboard():
    status=shell("dumpsys","input_method")
    if re.search(r"mInputShown=true|mShowRequested=true|isInputViewShown=true",status):
        shell("input","keyevent","KEYCODE_BACK")
    time.sleep(.4)

def launch():
    assert "Success" in adb("install","-r","release/universal.apk")
    identity=shell("dumpsys","package",PKG)
    assert re.search(r"\bversionCode=7\b",identity) and "versionName=1.0.4" in identity
    record("installed_exact_version", True)
    shell("input","keyevent","KEYCODE_WAKEUP")
    shell("wm","dismiss-keyguard")
    # Match the previously successful installed-app acceptance path.
    shell("am","start","-W","-a","android.settings.APPLICATION_DETAILS_SETTINGS","-d","package:"+PKG)
    wait("Lounge Rewards","installed app info",40)
    shell("input","keyevent","HOME")
    time.sleep(2)
    shell("am","force-stop",PKG)
    shell("am","start","-a","android.intent.action.MAIN","-c","android.intent.category.LAUNCHER","-n",PKG+"/.MainActivity")
    try:
        t=wait("Dein Abend|Mitglied werden|Deine Lounge","landing",120)
    except Exception:
        try: (EVIDENCE/"preauth-launch-failed.png").write_bytes(screenshot())
        except Exception: pass
        raise
    record("original_apk_landing",True)
    shell("pm","grant",PKG,"android.permission.POST_NOTIFICATIONS")
    return t

def ratio_tap(x,y):
    width,height=map(int,re.findall(r"\d+",shell("wm","size"))[-2:])
    shell("input","tap",round(width*x),round(height*y))

def open_login(t):
    # Use the same first matching exact label as the verified device-smoke run.
    n=next((n for n in t.iter() if visible(n) and any(x.casefold()=="anmelden"
        for x in (n.get("text",""),n.get("content-desc","")))),None)
    tap(n)
    t=wait("Passwort|E-Mail-Adresse oder Benutzername|Willkommen zurück","login",65)
    time.sleep(2)
    t=ui()
    assert re.search("Lounge Rewards|LOUNGE REWARDS",labels(t),re.I)
    assert re.search("Passwort|E-Mail-Adresse oder Benutzername",labels(t),re.I)
    (EVIDENCE/"preauth-login.png").write_bytes(screenshot())
    record("original_apk_login_screen",True)
    return t

def input_fields(t):
    return [n for n in t.iter() if visible(n) and
        ("EditText" in n.get("class","") or "AutoCompleteTextView" in n.get("class",""))]

def login(password,t):
    # On a release WebView the accessibility tree can omit HTML inputs. The
    # fallback uses the actual verified 1080x2400 login capture, not a bypass.
    fields=input_fields(t)
    record("login_input_method","accessible" if len(fields)>=2 else "verified-layout-coordinate")
    if len(fields)>=2: tap(fields[0])
    else: ratio_tap(.50,.668)
    shell("input","text",USERNAME)
    hide_keyboard()
    t=wait("Passwort|E-Mail-Adresse oder Benutzername","username entered")
    fields=input_fields(t)
    if len(fields)>=2: tap(fields[1])
    else: ratio_tap(.50,.764)
    shell("input","text",password)
    hide_keyboard()
    t=wait("Bei Lounge Rewards anmelden","password entered")
    submit=find(t,r"^Bei Lounge Rewards anmelden$")
    if submit is not None: tap(submit)
    else: ratio_tap(.50,.835)
    t=wait("Bitte kurz bestätigen|Bestätigen und fortfahren|Wo möchtest du|Standort auswählen|Verfügbares Guthaben|QR-Code der Mitgliedskarte","authenticated")
    if re.search("Bitte kurz bestätigen|Bestätigen und fortfahren",labels(t),re.I):
        # The signed client performs ordinary required acceptance for the synthetic identity only.
        for _ in range(5):
            boxes=[n for n in t.iter() if n.get("class")=="android.widget.CheckBox" and visible(n) and n.get("checked")=="false"]
            if boxes:
                tap(boxes[0]); time.sleep(.4); t=ui(); continue
            submit=find(t,r"Bestätigen und fortfahren")
            if submit is not None:
                tap(submit); break
            swipe(); t=ui()
        t=wait("Wo möchtest du|Standort auswählen|Verfügbares Guthaben|QR-Code der Mitgliedskarte","post-legal onboarding")
        record("synthetic_required_legal_confirmations",True)
    if re.search("Wo möchtest du|Standort auswählen",labels(t),re.I) and not re.search("Verfügbares Guthaben",labels(t),re.I):
        tap(find(t,r"auswählen"))
        t=wait("Verfügbares Guthaben|QR-Code der Mitgliedskarte","customer card")
    assert "Synthetic Lounge QA Only" in labels(t), "Synthetic identity not visible"
    assert PKG in shell("dumpsys","activity","top")
    record("authenticated_customer_card", True)
    # Check displayed zero balance before scrolling away.
    assert re.search(r"0[,.]00",labels(t)), "Expected zero balance not visible"
    record("zero_balance_displayed", True)
    return t

def qr_test(t):
    import cv2
    import numpy as np
    detector=cv2.QRCodeDetector()
    for _ in range(10):
        frame=cv2.imdecode(np.frombuffer(screenshot(),np.uint8),cv2.IMREAD_COLOR)
        candidates=[]
        n=find(t,r"QR-Code der Mitgliedskarte")
        if n is not None:
            x1,y1,x2,y2=bounds(n)
            h,w=frame.shape[:2]
            if x2>x1 and y2>y1:
                candidates.append(frame[max(0,y1-25):min(h,y2+25),max(0,x1-25):min(w,x2+25)])
        candidates.append(frame)
        for candidate in candidates:
            if not candidate.size: continue
            for scale in (1,2):
                img=candidate if scale==1 else cv2.resize(candidate,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
                try:
                    code,_,_=detector.detectAndDecode(img)
                except cv2.error:
                    continue
                if re.fullmatch(r"[a-fA-F0-9-]{36}",code or ""):
                    record("qr_validation",remote("qr",code=code))
                    return
        swipe(); t=ui()
    raise AssertionError("Native screen QR could not be decoded")

def push_test():
    end=time.monotonic()+100
    while time.monotonic()<end:
        d=remote("devices")
        if d=={"android":1,"total":1}: break
        assert d["total"]<=1 and d["android"]==d["total"], "Unexpected target device set"
        time.sleep(5)
    else:
        # Use the actual app notification enable button, if registration did not happen automatically.
        for _ in range(7):
            t=ui(); n=find(t,r"Mitteilungen")
            if n is not None:
                tap(n); break
            swipe(False)
        t=wait("Mitteilungen|Nachrichten","notification center")
        n=find(t,r"Push.*aktivieren|Mitteilungen aktivieren")
        if n is not None: tap(n)
        end=time.monotonic()+75
        while time.monotonic()<end:
            d=remote("devices")
            if d=={"android":1,"total":1}: break
            assert d["total"]<=1 and d["android"]==d["total"]
            time.sleep(5)
        else: raise AssertionError("No test-only native Android device registered")
    record("native_device_registration",d)
    # Background the app without force-stopping so FCM performs real OS delivery.
    shell("input","keyevent","HOME")
    time.sleep(2)
    record("synthetic_notification",remote("send"))
    deadline=time.monotonic()+100
    while time.monotonic()<deadline:
        d=remote("delivery")
        if d.get("status")=="SENT":
            assert d["sent_count"]==1 and not d["error_present"]
            record("production_push_delivery",d); break
        if d.get("status") in ("FAILED","SKIPPED"): raise AssertionError("Test push did not deliver")
        time.sleep(4)
    else: raise AssertionError("Production push processing timed out")
    # The unique test title must be visible in the actual emulator notification shade.
    shell("cmd","statusbar","expand-notifications")
    t=wait(re.escape(TITLE),"native notification shade",100)
    record("actual_android_notification_receipt",True)
    tap(find(t,re.escape(TITLE)))
    t=wait(re.escape(TITLE),"notification opened in app",90)
    assert PKG in shell("dumpsys","activity","top")
    record("notification_tap_opened_signed_app",True)

def main():
    if len(sys.argv)>1 and sys.argv[1]=="cleanup":
        if (EVIDENCE / "acceptance.json").exists():
            results.update(json.loads((EVIDENCE / "acceptance.json").read_text()))
        record("cleanup",remote("cleanup")); return
    password="Qa"+secrets.token_hex(18)+"7Z"
    print("::add-mask::"+password,flush=True)
    try:
        t=open_login(launch())
        record("provision",remote("provision",password=password))
        t=login(password,t)
        qr_test(t)
        push_test()
        record("complete",True)
    finally:
        record("cleanup",remote("cleanup"))
        try:
            shell("am","force-stop",PKG)
        except Exception:
            pass

if __name__=="__main__":
    main()
