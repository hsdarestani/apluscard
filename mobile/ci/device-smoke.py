"""Black-box checks on the signed universal APK, with no production credentials."""
from pathlib import Path
import re
import subprocess
import time
from xml.etree import ElementTree as ET

PKG = "de.aplussolution.samscard"
OUT = Path("device-evidence")
OUT.mkdir(exist_ok=True)


def adb(*args, binary=False):
    return subprocess.check_output(["adb", *map(str, args)], timeout=25, text=not binary)


def shell(*args):
    return adb("shell", *args).strip()


def capture(name):
    data = adb("exec-out", "screencap", "-p", binary=True)
    assert data.startswith(b"\x89PNG")
    (OUT / f"{name}.png").write_bytes(data)


def ui():
    shell("uiautomator", "dump", "/sdcard/window.xml")
    return ET.fromstring(adb("exec-out", "cat", "/sdcard/window.xml", binary=True))


def labels(tree):
    return " ".join((n.get("text", "") + " " + n.get("content-desc", "")).strip() for n in tree.iter())


def wait_for(pattern, name, seconds=55):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            tree = ui()
            if re.search(pattern, labels(tree), re.I):
                capture(name)
                return tree
        except (ET.ParseError, subprocess.SubprocessError):
            pass
        time.sleep(1)
    capture(name + "-failed")
    raise AssertionError("Missing " + name)


def tap(tree, label):
    for node in tree.iter():
        if label.casefold() in (node.get("text", "").casefold(), node.get("content-desc", "").casefold()):
            x1, y1, x2, y2 = map(int, re.findall(r"\d+", node.get("bounds")))
            if x2 > x1 and y2 > y1:
                shell("input", "tap", (x1 + x2) // 2, (y1 + y2) // 2)
                return
    raise AssertionError("No accessible " + label)


def run():
    assert "Success" in adb("install", "-r", "release/universal.apk")
    identity = shell("dumpsys", "package", PKG)
    assert re.search(r"\bversionCode=7\b", identity) and "versionName=1.0.4" in identity
    print("Installed", PKG, "1.0.4 (7)", flush=True)
    shell("input", "keyevent", "KEYCODE_WAKEUP")
    shell("wm", "dismiss-keyguard")
    shell("am", "start", "-W", "-a", "android.settings.APPLICATION_DETAILS_SETTINGS", "-d", "package:" + PKG)
    wait_for("Lounge Rewards", "01-installed", 24)
    shell("input", "keyevent", "HOME")
    time.sleep(2)
    width, height = map(int, re.findall(r"\d+", shell("wm", "size"))[-2:])
    shell("input", "swipe", width // 2, int(height * .85), width // 2, int(height * .14), 350)
    time.sleep(2)
    drawer = wait_for("Lounge Re", "02-launcher", 20)
    shell("am", "force-stop", PKG)
    shell("am", "start", "-a", "android.intent.action.MAIN", "-c", "android.intent.category.LAUNCHER",
          "-n", PKG + "/.MainActivity")
    for frame in range(7):
        capture(f"03-cold-launch-{frame}")
    landing = wait_for("Dein Abend|Mitglied werden|Deine Lounge", "04-landing")
    tap(landing, "Anmelden")
    login = wait_for("Passwort|E-Mail-Adresse oder Benutzername|Willkommen zurück", "05-login")
    assert PKG in shell("dumpsys", "activity", "top")
    assert "Lounge Rewards" in labels(landing) or "LOUNGE REWARDS" in labels(landing)
    assert "lounge rewards" in labels(login).casefold()
    assert not re.search(r"\bsam['’]?s\s+club|\bSCL\b", labels(login), re.I)
    print("Signed app launcher, landing and login displayed with Android branding.", flush=True)
    # No account data or credentials in screenshots. Exercise form validation only.
    tap(login, "Bei Lounge Rewards anmelden")
    time.sleep(1)
    capture("06-login-required-fields")
    shell("am", "force-stop", PKG)


if __name__ == "__main__":
    run()
