from Components.Converter.Converter import Converter
from Components.Converter.Poll import Poll
from Components.Element import cached
from enigma import iServiceInformation
import os

class MizOSBarInfo(Poll, Converter):
    FREQ = 0
    ECM = 1

    def __init__(self, type):
        Converter.__init__(self, type)
        Poll.__init__(self)
        t = (type or "").strip().lower()
        self.type = self.ECM if ("ecm" in t or "cam" in t) else self.FREQ
        self.poll_interval = 1000
        self.poll_enabled = True

    def _get_freq(self):
        try:
            service = self.source.service
            info = service and service.info()
            if not info:
                return ""
            tp = info.getInfoObject(iServiceInformation.sTransponderData)
            if not tp:
                return "IPTV / Stream"
            ttype = tp.get("tuner_type", "")
            if ttype == "DVB-S":
                freq = tp.get("frequency", 0) // 1000
                sr = tp.get("symbol_rate", 0) // 1000
                pol = {0: "H", 1: "V", 2: "L", 3: "R"}.get(tp.get("polarization", 0), "")
                fec = {0: "Auto", 1: "1/2", 2: "2/3", 3: "3/4", 4: "5/6", 5: "7/8",
                       6: "8/9", 7: "3/5", 8: "4/5", 9: "9/10", 10: "6/7"}.get(tp.get("fec_inner", 0), "")
                orb = tp.get("orbital_position", 0)
                pos = (f"{(3600 - orb) / 10:.1f}W" if orb > 1800 else f"{orb / 10:.1f}E") if orb else ""
                parts = [f"{freq} {pol} {sr}"]
                if fec:
                    parts.append(fec)
                if pos:
                    parts.append(pos)
                return " | ".join(parts)
            if ttype in ("DVB-T", "DVB-C"):
                return f"{ttype} {tp.get('frequency', 0) // 1000} MHz"
            return str(ttype)
        except Exception:
            return ""

    def _get_ecm(self):
        try:
            if not os.path.exists("/tmp/ecm.info"):
                return "FTA"
            raw = open("/tmp/ecm.info", "r", encoding="utf-8", errors="ignore").read(2000)
            if not raw.strip():
                return "FTA"
            d = {}
            for line in raw.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    d[k.strip().lower()] = v.strip()
            proto = d.get("protocol", "")
            if proto.lower() == "cccam":
                cam = "CCcam"
            elif proto.lower() == "newcamd":
                cam = "Newcamd"
            elif "oscam" in raw.lower():
                cam = "OSCam"
            elif "ncam" in raw.lower():
                cam = "NCam"
            elif proto:
                cam = proto.upper()
            else:
                cam = d.get("using", "CAM")
            parts = [cam]
            reader = d.get("reader", "")
            if reader:
                parts.append(reader[:16])
            caid = d.get("caid", "")
            if caid:
                parts.append(caid)
            hops = d.get("hops", "")
            if hops:
                parts.append(f"H{hops}")
            et = d.get("ecm time", "")
            if et:
                parts.append(et if "s" in et.lower() else f"{et}s")
            return " | ".join(parts)
        except Exception:
            return "FTA"

    @cached
    def getText(self):
        return self._get_ecm() if self.type == self.ECM else self._get_freq()

    text = property(getText)

    def changed(self, what):
        if what[0] == self.CHANGED_POLL:
            self.downstream_elements.changed(what)
        elif not self.suspended:
            Converter.changed(self, what)
