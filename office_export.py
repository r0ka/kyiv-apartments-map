#!/usr/bin/env python3
"""Export Kyiv commercial properties (business centres, separate buildings, coworkings, commercial premises in ЖК)
from office.com.ua.

The home page embeds the full map list as JSON (<script class="js-gmap-data">), so ONE request is enough.
robots.txt: "Allow: /" with Content-Signal "ai-train=no" -- this is not AI training.

Output: office_data.js -> window.OFFICES = [[lat, lon, name, address, class, area_m2, district, url_path,
                                            price_from_usd_m2, transaction], ...]
        office_properties.csv (same data, for Excel)
"""
import csv, json, re, urllib.request

URL = "https://office.com.ua/"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": UA, "Accept-Language": "uk"})
    html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    raw = re.search(r'<script class="js-gmap-data" type="application/json">(.*?)</script>', html, re.S)
    items = json.loads(raw.group(1))
    out = []
    for x in items:
        c = x.get("coordinates") or {}
        if not c.get("lat"):
            continue
        out.append([round(float(c["lat"]), 6), round(float(c["lng"]), 6), x.get("name", "").strip(),
                    " ".join((x.get("address") or "").split()), x.get("class", ""), int(x.get("total_area") or 0),
                    x.get("district", ""), (x.get("url") or "").replace("https://office.com.ua", ""),
                    x.get("cost"), x.get("transactions_text", "")])
    with open("office_data.js", "w", encoding="utf-8") as f:
        f.write("window.OFFICES=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
    with open("office_properties.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["lat", "lon", "name", "address", "class", "area_m2", "district", "url", "price_from_usd_m2", "transaction"])
        w.writerows([r[:7] + ["https://office.com.ua" + r[7]] + r[8:] for r in out])
    print(len(out), "properties,", sum(r[5] for r in out), "m² total")


if __name__ == "__main__":
    main()
