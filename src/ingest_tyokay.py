import time
from datetime import datetime, timezone
from pathlib import Path

import requests

URL = "https://pxdata.stat.fi/PXWeb/api/v1/fi/StatFin/tyokay/115d.px"
RAW_DIR = Path("data/raw")
FETCH_ALL = {"vuosi", "koulutusaste", "pääasiallinen toiminta"}


def call_api(method, url, retries=3, **kwargs):
    for attempt in range(1, retries + 1):
        r = requests.request(method, url, timeout=60, **kwargs)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 * attempt)
            continue
        r.raise_for_status()
        return r
    r.raise_for_status()  # viimeinen yritys epäonnistui


def build_query(meta):
    query = []
    for v in meta["variables"]:
        name = v["text"].lower()
        if name in FETCH_ALL:
            selection = {"filter": "all", "values": ["*"]}
        elif name == "ikä":
            code = next(c for c, t in zip(v["values"], v["valueTexts"]) if "18" in t and "64" in t)
            selection = {"filter": "item", "values": [code]}
        elif v.get("elimination"):
            continue
        else:
            selection = {"filter": "item", "values": [v["values"][0]]}
        query.append({"code": v["code"], "selection": selection})
    return query


def main():
    meta = call_api("GET", URL).json()
    query = build_query(meta)
    resp = call_api("POST", URL, json={"query": query, "response": {"format": "csv"}})

    if not resp.content:
        raise RuntimeError("Rajapinta palautti tyhjän vastauksen")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    path = RAW_DIR / f"tyokay_115d_{stamp}.csv"
    path.write_bytes(resp.content)   # sama päivä korvaa saman tiedoston (idempotentti)
    print(f"Tallennettu {path} ({len(resp.content)} tavua)")


if __name__ == "__main__":
    main()