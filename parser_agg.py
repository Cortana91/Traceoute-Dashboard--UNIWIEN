import ujson
import ipaddress
from datetime import datetime, timezone
from pathlib import Path

INPUT = "sample_dump.json"
OUTPUT = Path("data/output_agg_11076369.jsonl")

def is_public_ip(ip: str) -> bool:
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

# key: (ts_iso, msm_id, probe_id, dst_addr, hop, hop_ip)
bucket = {}
bad_lines = 0
skipped_private = 0

with open(INPUT, "r", encoding="utf-8", errors="ignore") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            tr = ujson.loads(line)
        except Exception:
            bad_lines += 1
            continue

        msm_id = tr.get("msm_id")
        probe_id = tr.get("prb_id") or tr.get("probe_id")
        dst = tr.get("dst_addr") or tr.get("dst_name")
        ts_iso = ts_to_iso(tr.get("timestamp"))

        for hop in (tr.get("result") or []):
            hop_num = hop.get("hop")
            for r in (hop.get("result") or []):
                hop_ip = r.get("from")
                rtt = r.get("rtt")
                if not hop_ip or rtt is None:
                    continue
                if not is_public_ip(hop_ip):
                    skipped_private += 1
                    continue

                key = (ts_iso, msm_id, probe_id, dst, hop_num, hop_ip)
                bucket.setdefault(key, []).append(float(rtt))

count = 0
with open(OUTPUT, "w", encoding="utf-8") as out:
    for (ts_iso, msm_id, probe_id, dst, hop_num, hop_ip), rtts in bucket.items():
        rtts.sort()
        doc = {
            "ts": ts_iso,
            "msm_id": msm_id,
            "probe_id": probe_id,
            "dst_addr": dst,
            "hop": hop_num,
            "hop_ip": hop_ip,
            "rtt_samples": len(rtts),
            "rtt_min_ms": rtts[0],
            "rtt_max_ms": rtts[-1],
            "rtt_avg_ms": sum(rtts) / len(rtts),
        }
        out.write(ujson.dumps(doc) + "\n")
        count += 1

print(f"OK - wrote {count} aggregated docs -> {OUTPUT}")
print(f"Skipped private/non-public hops: {skipped_private}")
print(f"Skipped bad lines: {bad_lines}")
