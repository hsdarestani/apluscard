"""Continuation: capture the real cold launch and exercise test-only authenticated UI.

The APK is not rebuilt. No authenticated screenshot, QR token, password or user
data is written to the evidence artifact. Never use a real customer account.
"""
import os
import re
import shlex
import subprocess
import threading
import time
from pathlib import Path
from xml.etree import ElementTree as ET

PKG = "de.aplussolution.samscard"
OUT = Path("device-evidence")
OUT.mkdir(exist_ok=True)


def adb(*args, binary=False):
    # A failure during input must not expose the command line or credentials.
    result = subprocess.run(["adb", *map(str, args)], timeout=45,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=not binary)
    if result.returncode:
        raise RuntimeError("ADB operation failed")
    return result.stdout


def shell(*args):
    return adb("shell", *args).strip()


def ui():
    shell("uiautomator", "dump", "/sdcard/window.xml")
    return ET.fromstring(adb("exec-out", "cat", "/sdcard/window.xml", binary=True))


def labels(tree):
    return " ".join((n.get("text", "") + " " + n.get("content-desc", "")).strip() for n in tree.iter())


def tap(node):
    x1, y1, x2, y2 = map(int, re.findall(r"\d+", node.get("bounds", "")))
    shell("input", "tap", (x1 + x2) // 2, (y1 + y2) // 2)


def find(tree, pattern):
    return next((n for n in tree.iter() if re.search(pattern, n.get("text", "")+" "+n.get("content-desc", ""), re.I)), None)


def wait(pattern, seconds=70):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        try:
            tree = ui()
            if re.search(pattern, labels(tree), re.I):
                return tree
            allow = find(tree, r"^(Allow|Zulassen)\s*$")
            if allow is not None:
                tap(allow)
        except (RuntimeError, ET.ParseError, subprocess.SubprocessError):
            pass
        time.sleep(1)
    raise AssertionError("Expected authenticated UI state not reached")


def type_text(value):
    shell("input", "text", shlex.quote(value.replace(" ", "%s")))


def scroll():
    width, height = map(int, re.findall(r"\d+", shell("wm", "size"))[-2:])
    shell("input", "swipe", width // 2, int(height * .76), width // 2, int(height * .32), 400)


def cold_launch():
    assert "Success" in adb("install", "-r", "release/universal.apk")
    identity = shell("dumpsys", "package", PKG)
    assert re.search(r"\bversionCode=7\b", identity) and "versionName=1.0.4" in identity
    shell("input", "keyevent", "KEYCODE_WAKEUP")
    shell("wm", "dismiss-keyguard")
    shell("am", "force-stop", PKG)
    shell("input", "keyevent", "HOME")
    # Take frames continuously while triggering the start, using a separate ADB process.
    # screenrecord can stall with software GPU encoding; the frame series is independent.
    def frames():
        deadline = time.monotonic() + 10
        index = 0
        while time.monotonic() < deadline and index < 40:
            try:
                data = adb("exec-out", "screencap", "-p", binary=True)
                if data.startswith(b"\\x89PNG"):
                    (OUT / f"launch-{index:02}.png").write_bytes(data)
                    index += 1
            except (RuntimeError, subprocess.SubprocessError):
                break

    capture = threading.Thread(target=frames, daemon=True)
    capture.start()
    time.sleep(.15)
    shell("am", "start", "-a", "android.intent.action.MAIN",
          "-c", "android.intent.category.LAUNCHER", "-n", PKG + "/.MainActivity")
    capture.join(timeout=25)
    assert not capture.is_alive()
    assert len(list(OUT.glob("launch-*.png"))) >= 3, "Insufficient pre-launch/cold-start frames"
    print("Captured pre-launch and cold-start frame sequence from exact installed APK", flush=True)


def authenticated():
    username = os.environ.get("LOUNGE_QA_USERNAME", "")
    password = os.environ.get("LOUNGE_QA_PASSWORD", "")
    if not username or not password or os.environ.get("QA_MARKER_VERIFIED") != "yes":
        print("BLOCKED: authenticated device checks need a verified marked test-only customer and both QA secrets")
        return
    landing = wait("Dein Abend|Mitglied werden|Deine Lounge")
    login_button = find(landing, r"^Anmelden\s*$")
    assert login_button is not None
    tap(login_button)
    login = wait("Passwort|E-Mail-Adresse oder Benutzername")
    fields = [n for n in login.iter() if n.get("class") == "android.widget.EditText"]
    assert len(fields) >= 2, "Login input controls not accessible"
    tap(fields[0]); type_text(username)
    tap(fields[1]); type_text(password)
    shell("input", "keyevent", "KEYCODE_BACK")
    login = wait("Bei Lounge Rewards anmelden")
    submit = find(login, r"Bei Lounge Rewards anmelden")
    assert submit is not None
    tap(submit)
    tree = wait("Wo möchtest du|Standort auswählen|Verfügbares Guthaben|QR-Code der Mitgliedskarte")
    if re.search("Wo möchtest du|Standort auswählen", labels(tree), re.I):
        choice = find(tree, r"auswählen")
        assert choice is not None
        tap(choice)
        tree = wait("Verfügbares Guthaben|QR-Code der Mitgliedskarte")
    assert PKG in shell("dumpsys", "activity", "top")
    print("Authenticated signed app reached customer card", flush=True)
    for _ in range(5):
        if find(tree, r"QR-Code der Mitgliedskarte|Mitglieds-QR") is not None:
            break
        scroll()
        tree = ui()
    else:
        raise AssertionError("Customer QR not found")
    print("Customer-card QR element displayed in signed app; no QR value captured", flush=True)
    for _ in range(5):
        notice = find(tree, r"^Mitteilungen\s*$")
        if notice is not None:
            tap(notice)
            break
        shell("input", "swipe", 500, 300, 500, 1800, 400)
        tree = ui()
    else:
        raise AssertionError("Notification center navigation not found")
    wait("Mitteilungen|Nachrichten")
    print("In-app notification center displayed; no customer information captured", flush=True)
    shell("am", "force-stop", PKG)


if __name__ == "__main__":
    cold_launch()
    authenticated()
