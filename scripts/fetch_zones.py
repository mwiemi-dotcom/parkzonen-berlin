"""Lädt die Berliner Parkzonen vom Geoportal (WFS) und speichert sie als parkzonen.geojson."""
import json, sys, urllib.request, datetime

URL = ("https://gdi.berlin.de/services/wfs/parkraumbewirtschaftung?service=WFS&version=1.1.0"
       "&request=GetFeature&typeName=parkraumbewirtschaftung:parkzonen"
       "&outputFormat=application/json&srsName=EPSG:4326")

def rnd(c):
    return [round(c[0], 6), round(c[1], 6)] if isinstance(c[0], (int, float)) else [rnd(x) for x in c]

def first(c):
    while not isinstance(c[0], (int, float)):
        c = c[0]
    return c

with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "parkzonen-berlin"}), timeout=120) as r:
    gj = json.load(r)

feats = [f for f in gj.get("features", []) if f.get("geometry")]
if len(feats) < 50:
    sys.exit(f"Zu wenige Zonen ({len(feats)}) – Abbruch, alte Datei bleibt bestehen.")

swap = first(feats[0]["geometry"]["coordinates"])[0] > 40  # lat/lon statt lon/lat?
for f in feats:
    g = f["geometry"]
    if swap:
        def sw(c): return [c[1], c[0]] if isinstance(c[0], (int, float)) else [sw(x) for x in c]
        g["coordinates"] = sw(g["coordinates"])
    g["coordinates"] = rnd(g["coordinates"])
    f["properties"] = {k: (" ".join(v.split()) if isinstance(v, str) else v) for k, v in f["properties"].items()}
    f.pop("id", None); f.pop("geometry_name", None); f.pop("bbox", None)

out = {"type": "FeatureCollection",
       "fetched": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes"),
       "source": "Geoportal Berlin / Parkraumbewirtschaftung (dl-de/zero-2-0)",
       "features": sorted(feats, key=lambda f: str(f["properties"].get("parkzone")))}

try:
    old = json.load(open("parkzonen.geojson"))
    if old.get("features") == out["features"]:
        print("Keine Änderungen."); sys.exit(0)
except FileNotFoundError:
    pass
json.dump(out, open("parkzonen.geojson", "w"), ensure_ascii=False, separators=(",", ":"))
print(f"{len(feats)} Zonen gespeichert.")
