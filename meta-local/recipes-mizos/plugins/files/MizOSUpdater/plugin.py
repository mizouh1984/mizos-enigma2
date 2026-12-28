import time
import glob, os, re, shutil, subprocess, urllib.request
from enigma import eTimer
from Components.Language import language
from Plugins.Plugin import PluginDescriptor
from Screens.MessageBox import MessageBox

FEED_PACKAGES_URL = "https://mizouh1984.github.io/mizos-feeds/all/Packages"
WATCH_DIRS = ("/usr/bin", "/usr/softcams", "/usr/local/bin", "/etc/init.d", "/tmp")
CAM_KEYWORDS = ("oscam", "ncam", "cccam", "wicardd", "mgcamd", "gbox", "doscam", "supcam", "evocamd", "camd3")

_ota_timer = None
_repeat_timer = None
_cam_timer = None
_last_sig = None
_notified_ver = None


def _dirs_signature():
    sig = []
    for d in WATCH_DIRS:
        try:
            sig.append((d, os.path.getmtime(d)))
        except Exception:
            sig.append((d, 0))
    return tuple(sig)


def _is_cam_binary(path):
    if not os.path.isfile(path) or not os.access(path, os.X_OK):
        return False
    name = os.path.basename(path).lower()
    if name.endswith((".py", ".pyc", ".sh", ".cfg", ".conf", ".ipk", ".txt")):
        return False
    return any(k in name for k in CAM_KEYWORDS)


def _cleanup_stale_scripts():
    for s in glob.glob("/etc/init.d/softcam.*"):
        base = os.path.basename(s)
        if base == "softcam.None" or not os.path.isfile(s):
            continue
        try:
            txt = open(s, "r", errors="ignore").read()
            m = re.search(r'(/usr/(?:bin|softcams|local/bin)/[^\s"\']+)', txt)
            if m and not os.path.exists(m.group(1)):
                os.remove(s)
        except Exception:
            pass


def fix_softcams(force=False):
    global _last_sig
    sig = _dirs_signature()
    if not force and sig == _last_sig:
        return
    _last_sig = sig

    _cleanup_stale_scripts()

    for cand in (
        glob.glob("/tmp/*/openpli/etc/init.d/softcam.*")
        + glob.glob("/tmp/*/openatv/etc/init.d/softcam.*")
        + glob.glob("/tmp/*/*/etc/init.d/softcam.*")
    ):
        base = os.path.basename(cand)
        if base == "softcam.None" or not os.path.isfile(cand):
            continue
        dst = os.path.join("/etc/init.d", base)
        if not os.path.exists(dst):
            try:
                txt = open(cand, "r", errors="ignore").read()
                m = re.search(r'(/usr/(?:bin|softcams|local/bin)/[^\s"\']+)', txt)
                if not m or os.path.exists(m.group(1)):
                    shutil.copy2(cand, dst)
                    os.chmod(dst, 0o755)
            except Exception:
                pass

    for bdir in ("/usr/bin", "/usr/softcams", "/usr/local/bin"):
        if not os.path.isdir(bdir):
            continue
        try:
            entries = sorted(os.listdir(bdir))
        except Exception:
            continue
        for entry in entries:
            full = os.path.join(bdir, entry)
            if not _is_cam_binary(full):
                continue
            target = "/etc/init.d/softcam." + entry
            if not os.path.exists(target):
                low = entry.lower()
                flags = "-b -r 2 -c /etc/tuxbox/config" if ("oscam" in low or "ncam" in low or "doscam" in low) else ""
                script = (
                    "#!/bin/sh\n"
                    f'BIN="{full}"\n'
                    f'NAME="{entry}"\n'
                    'case "$1" in\n'
                    "  start)\n"
                    f'    [ -x "$BIN" ] && "$BIN" {flags} >/dev/null 2>&1 &\n'
                    "    ;;\n"
                    "  stop)\n"
                    '    killall -9 "$NAME" >/dev/null 2>&1 || true\n'
                    "    ;;\n"
                    "  restart)\n"
                    '    "$0" stop\n'
                    "    sleep 1\n"
                    '    "$0" start\n'
                    "    ;;\n"
                    "  info)\n"
                    '    echo "$NAME"\n'
                    "    ;;\n"
                    "esac\n"
                    "exit 0\n"
                )
                try:
                    with open(target, "w") as f:
                        f.write(script)
                    os.chmod(target, 0o755)
                except Exception:
                    pass

    link = "/etc/init.d/softcam"
    candidates = sorted(
        x for x in glob.glob("/etc/init.d/softcam.*")
        if os.path.basename(x) != "softcam.None"
    )
    need_link = not os.path.islink(link) and not os.path.exists(link)
    if os.path.islink(link):
        try:
            dest = os.path.basename(os.readlink(link))
            if dest == "softcam.None" or not os.path.exists(os.path.join("/etc/init.d", dest)):
                need_link = True
        except Exception:
            need_link = True
    if need_link:
        target_name = os.path.basename(candidates[0]) if candidates else "softcam.None"
        try:
            if os.path.lexists(link):
                os.remove(link)
            os.symlink(target_name, link)
        except Exception:
            pass


def _parse_ver(v):
    return tuple(int(x) for x in re.findall(r"\d+", v))


def _installed_ver():
    try:
        out = subprocess.check_output(["opkg", "status", "mizos-update"]).decode("utf-8", "ignore")
        m = re.search(r"^Version:\s*(\S+)", out, re.M)
        return m.group(1) if m else "0"
    except Exception:
        return "0"


def _remote_ver():
    urls = (
        f"{FEED_PACKAGES_URL}?t={int(time.time())}",
        f"https://raw.githubusercontent.com/mizouh1984/mizos-feeds/main/all/Packages?t={int(time.time())}",
    )
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "MizOS", "Cache-Control": "no-cache"})
            text = urllib.request.urlopen(req, timeout=10).read().decode("utf-8", "ignore")
            for block in re.split(r"\n\s*\n", text):
                if re.search(r"^Package:\s*mizos-update\s*$", block, re.M):
                    m = re.search(r"^Version:\s*(\S+)", block, re.M)
                    if m:
                        return m.group(1)
        except Exception:
            continue
    return None

def _do_update(session, answer):
    if not answer:
        return
    ver = _notified_ver or _remote_ver()
    if ver:
        url = f"https://raw.githubusercontent.com/mizouh1984/mizos-feeds/main/all/mizos-update_{ver}_all.ipk"
        cmd = f"wget -qO /tmp/mizos-ota.ipk '{url}' >/tmp/mizos-ota.log 2>&1 && opkg install --force-overwrite /tmp/mizos-ota.ipk >>/tmp/mizos-ota.log 2>&1 && rm -f /tmp/mizos-ota.ipk && killall -9 enigma2"
    else:
        cmd = "opkg update >/tmp/mizos-ota.log 2>&1 && opkg upgrade --force-overwrite mizos-update >>/tmp/mizos-ota.log 2>&1 && killall -9 enigma2"
    os.system(cmd)


def _check_ota(session, manual=False):
    global _notified_ver
    cur = _installed_ver()
    rem = _remote_ver()
    if rem is not None and _repeat_timer:
        _repeat_timer.start(900000, False)
    lang = (language.getLanguage() or "en")[:2]
    if rem and _parse_ver(rem) > _parse_ver(cur):
        if not manual and _notified_ver == rem:
            return
        _notified_ver = rem
        if lang == "ar":
            msg = f"يتوفر تحديث جديد لنظام MizOS ({rem}). هل تريد التثبيت الآن وإعادة تشغيل الواجهة؟"
        elif lang == "fr":
            msg = f"Une nouvelle mise à jour MizOS ({rem}) est disponible. Installer maintenant ?"
        else:
            msg = f"A new MizOS update ({rem}) is available. Install now and restart GUI?"
        session.openWithCallback(lambda ans: _do_update(session, ans), MessageBox, msg, MessageBox.TYPE_YESNO)
    elif manual:
        if lang == "ar":
            msg = f"النظام محدّث لآخر إصدار ({cur})."
        elif lang == "fr":
            msg = f"MizOS est déjà à jour ({cur})."
        else:
            msg = f"MizOS is already up to date ({cur})."
        session.open(MessageBox, msg, MessageBox.TYPE_INFO, timeout=5)


def _watch_tick():
    try:
        fix_softcams(False)
    except Exception:
        pass


def open_manual(session, **kwargs):
    _check_ota(session, manual=True)


def autostart(reason, **kwargs):
    global _ota_timer, _repeat_timer, _cam_timer
    if reason == 0 and "session" in kwargs:
        session = kwargs["session"]
        try:
            fix_softcams(True)
        except Exception:
            pass
        _cam_timer = eTimer()
        _cam_timer.callback.append(_watch_tick)
        _cam_timer.start(5000, False)

        _ota_timer = eTimer()
        _ota_timer.callback.append(lambda: _check_ota(session, manual=False))
        _ota_timer.start(20000, True)

        _repeat_timer = eTimer()
        _repeat_timer.callback.append(lambda: _check_ota(session, manual=False))
        _repeat_timer.start(60000, False)


def Plugins(**kwargs):
    return [
        PluginDescriptor(
            name="MizOS Updater",
            description="MizOS OTA updater & live Softcam watcher",
            where=PluginDescriptor.WHERE_SESSIONSTART,
            fnc=autostart,
        ),
        PluginDescriptor(
            name="MizOS Update",
            description="Check and install MizOS online updates",
            where=PluginDescriptor.WHERE_PLUGINMENU,
            fnc=open_manual,
        ),
    ]
