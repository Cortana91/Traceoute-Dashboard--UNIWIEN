import ujson
import requests
import time
from pathlib import Path

INPUT = "data/output_agg_11076369.jsonl"
OUTPUT = Path("data/output_agg_asn_11076369.jsonl")

CACHE = {}
API = "https://stat.ripe.net/data/prefix-overview/data.json?resource="

def get_asn(ip):
    if ip in CACHE:
        return CACHE[ip]

    try:
        r = requests.get(API + ip, timeout=10)
        j = r.json()
        asns = j.get("data", {}).get("asns", [])
        if asns:
            asn = asns[0]
            res = {
                "asn": asn.get("asn"),
                "as_name": asn.get("holder"),
                "as_prefix": asn.get("prefix")
            }
        else:
            res = {"asn": None, "as_name": None, "as_prefix": None}
    except Exception:
        res = {"asn": None, "as_name": None, "as_prefix": None}

    CACHE[ip] = res
    time.sleep(0.2)  # rate limit
    return res

count = 0
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with open(INPUT, "r", encoding="utf-8") as f, \
     open(OUTPUT, "w", encoding="utf-8") as out:

    for line in f:
        doc = ujson.loads(line)
        ip = doc.get("hop_ip")
        if not ip:
            continue

        asn_info = get_asn(ip)
        doc.update(asn_info)
        out.write(ujson.dumps(doc) + "\n")
        count += 1

print(f"OK - wrote {count} ASN-enriched docs -> {OUTPUT}")
