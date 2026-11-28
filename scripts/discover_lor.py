import urllib.request, re, json
for svc in ["lor_2021","lor_2023","lor","lor_planungsraeume_2021"]:
    u=f"https://gdi.berlin.de/services/wfs/{svc}?service=WFS&request=GetCapabilities"
    try:
        t=urllib.request.urlopen(u,timeout=60).read().decode()
        print("OK",svc,re.findall(r"<(?:wfs:)?Name>([^<]+)</(?:wfs:)?Name>",t)[:20])
    except Exception as e: print("FAIL",svc,e)
