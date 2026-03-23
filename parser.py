import ujson
from datetime import datetime, timezone
from pathlib import Path

INPUT = "sample_dump.json"          
OUTPUT = Path("data/output_11076369.jsonl")  

def to_iso_from_ts(ts):
    try:
        return datetime.fromtimestamp(int(ts), tz=timezone.utc).isoformat()
    except Exception:
        return datetime.now(timezone.utc).isoformat()

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

count = 0
bad_lines = 0

with open(INPUT, "r", encoding="utf-8", errors="ignore") as f, \
     open(OUTPUT, "w", encoding="utf-8") as out:

    for line_no, line in enumerate(f, start=1):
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

        ts_iso = to_iso_from_ts(tr.get("timestamp"))

        hops = tr.get("result") or []
        for hop in hops:
            hop_num = hop.get("hop")
            hop_results = hop.get("result") or []

            for r in hop_results:
                hop_ip = r.get("from")
                rtt = r.get("rtt")

                if not hop_ip or rtt is None:
                    continue

                doc = {
                    "ts": ts_iso,
                    "msm_id": msm_id,
                    "probe_id": probe_id,
                    "dst_addr": dst,
                    "hop": hop_num,
                    "hop_ip": hop_ip,
                    "rtt_ms": float(rtt),
                }
                out.write(ujson.dumps(doc) + "\n")
                count += 1

print(f"OK - wrote {count} docs -> {OUTPUT}")
print(f"Skipped bad lines: {bad_lines}")
