"""Baut geplante_zonen.geojson: geplante Parkzonen als Näherung aus den offiziellen
LOR-Planungsräumen (Geoportal Berlin), abzüglich bereits bewirtschafteter Flächen.
Die Abgrenzung ist ungefähr – maßgeblich sind die Angaben der Bezirke."""
import json, sys, urllib.request, datetime
from shapely.geometry import shape, mapping, box
from shapely.ops import unary_union

URL = ("https://gdi.berlin.de/services/wfs/lor_2021?service=WFS&version=1.1.0&request=GetFeature"
       "&typeName=lor_2021:a_lor_plr_2021&outputFormat=application/json&srsName=EPSG:4326")
MEHRINGDAMM = 13.3887  # Trennlinie zwischen Zone 59 (westlich) und 62 (östlich)

# zone, name, LOR-Planungsräume (Teilstring), Start (ISO oder None), Startangabe, Bezirk, Gebühr, Zeiten, Teil
PLANNED = [
    ("31", "Samariterviertel", ["Samariterviertel"], "2026-12-01", "1. Dez. 2026", "Friedrichshain-Kreuzberg", "3,00 Euro", "Mo-So 9-24 Uhr", None),
    ("62", "Blücherstraße", ["Rathaus Yorckstr", "Urbanstr"], "2027-12-01", "voraussichtlich Dez. 2027", "Friedrichshain-Kreuzberg", None, None, "east"),
    ("59", "Rathaus Yorckstraße", ["Rathaus Yorckstr"], None, "voraussichtlich 2028", "Friedrichshain-Kreuzberg", None, None, "west"),
    ("53", "Richard-Sorge-Viertel", ["Richard-Sorge"], None, "2027/2028", "Friedrichshain-Kreuzberg", None, None, None),
    ("32", "Hausburgviertel", ["Hausburg"], None, "2027/2028", "Friedrichshain-Kreuzberg", None, None, None),
    ("52", "Alt-Stralau", ["Stralauer Halbinsel"], None, "2027/2028", "Friedrichshain-Kreuzberg", None, None, None),
    ("97", "Schillerplatz", ["Schillerplatz"], None, "2027", "Tempelhof-Schöneberg", None, None, None),
]

def fix(c):  # lat/lon -> lon/lat falls nötig
    if isinstance(c[0], (int, float)): return [c[1], c[0]] if c[0] > 40 else c
    return [fix(x) for x in c]

def rnd(c):
    return [round(c[0], 6), round(c[1], 6)] if isinstance(c[0], (int, float)) else [rnd(x) for x in c]

lor = json.load(urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "parkzonen-berlin"}), timeout=180))
feats = lor["features"]
namekey = next(k for k, v in feats[0]["properties"].items() if isinstance(v, str) and not v.isdigit() and len(v) > 3)
print("LOR:", len(feats), "Planungsräume, Namensfeld:", namekey)
print("Friedenau-Umfeld:", sorted({f["properties"][namekey] for f in feats if any(k in str(f["properties"][namekey]) for k in ["Fried","Rhein","Stuben","Grazer","Ceci","Cosima","Schiller","Bundesplatz","Südwest","Insbruck","Innsbruck","Lauter","Wagner"])}))
for f in feats: f["geometry"]["coordinates"] = fix(f["geometry"]["coordinates"])

zones = json.load(open("parkzonen.geojson"))["features"]
existing = unary_union([shape(z["geometry"]).buffer(0) for z in zones])
live_ids = {str(z["properties"].get("parkzone")) for z in zones}
today = datetime.date.today().isoformat()

out = []
for zid, name, lors, start, start_txt, bezirk, gebuehr, zeiten, part in PLANNED:
    if zid in live_ids and (start is None or start <= today):
        print(f"Zone {zid} ist inzwischen in Betrieb – übersprungen"); continue
    hits = [f for f in feats if any(l.lower() in str(f["properties"][namekey]).lower() for l in lors)]
    if not hits:
        print(f"WARNUNG: kein Planungsraum für Zone {zid} ({lors})"); continue
    g = unary_union([shape(f["geometry"]).buffer(0) for f in hits]).difference(existing.buffer(0.00015))
    if part == "east": g = g.intersection(box(MEHRINGDAMM, 52, 14, 53))
    if part == "west": g = g.intersection(box(13, 52, MEHRINGDAMM, 53))
    g = g.buffer(-0.00005).buffer(0.00005).simplify(0.00003)
    if g.is_empty or g.area < 2e-6:
        print(f"Zone {zid}: keine freie Fläche übrig – übersprungen"); continue
    print(f"Zone {zid} {name}: aus {[f['properties'][namekey] for f in hits]}, ~{g.area*111000*68000/1e4:.0f} ha")
    geom = mapping(g); geom = {"type": geom["type"], "coordinates": rnd(json.loads(json.dumps(geom["coordinates"])))}
    out.append({"type": "Feature", "geometry": geom, "properties": {
        "parkzone": zid, "name": name, "bezirk": bezirk, "start": start, "start_text": start_txt,
        "gebuehr": gebuehr, "zeiten": zeiten, "geplant": True}})

json.dump({"type": "FeatureCollection", "fetched": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes"),
           "hinweis": "Ungefähre Abgrenzung aus LOR-Planungsräumen; Quelle Planung: Bezirksämter Friedrichshain-Kreuzberg und Tempelhof-Schöneberg",
           "features": out}, open("geplante_zonen.geojson", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "geplante Zonen gespeichert")
