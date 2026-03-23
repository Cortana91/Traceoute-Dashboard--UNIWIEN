import ujson
import ipaddress
from datetime import datetime, timezone
from pathlib import Path
import hashlib

INPUT = "sample_dump.json"
OUTPUT = Path("data/output_path_11076369.jsonl")

def is_public_ip(ip):
    try:
        a = ipaddress.ip_address(ip)
        return not (a.is_private or a.is_loopback or a.is_link_local or a.is_multicast or a.is_reserved)
    except Exception:
        return False

def ts_to_iso(ts):
    try:
        return datetime.fromtimestamp(int(ts), tz=timezone.utc).isoformat()
    except Exception:
        return datetime.now(timezone.utc).isoformat()

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
count = 0

with open(INPUT, "r", encoding="utf-8", errors="ignore") as f, \
     open(OUTPUT, "w", encoding="utf-8") as out:

    for line in f:
        line = line.strip()
        if not line:
            continue

        try:
            tr = ujson.loads(line)
        except Exception:
            continue

        msm_id = tr.get("msm_id")
        probe_id = tr.get("prb_id") or tr.get("probe_id")
        dst = tr.get("dst_addr") or tr.get("dst_name")
        ts_iso = ts_to_iso(tr.get("timestamp"))

        path = []

        for hop in sorted(tr.get("result") or [], key=lambda x: x.get("hop", 0)):
            for r in hop.get("result") or []:
                ip = r.get("from")
                if ip and is_public_ip(ip):
                    path.append(ip)
                    break   

        if not path:
            continue

        path_string = "|".join(path)
        path_hash = hashlib.sha1(path_string.encode()).hexdigest()

        doc = {
            "ts": ts_iso,
            "msm_id": msm_id,
            "probe_id": probe_id,
            "dst_addr": dst,
            "path_len": len(path),
            "path_string": path_string,
            "path_hash": path_hash,
        }

        out.write(ujson.dumps(doc) + "\n")
        count += 1

print(f"OK - wrote {count} path docs -> {OUTPUT}")
