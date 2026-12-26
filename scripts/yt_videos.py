"""Fetch description + thumbnail for given video ids (runs on GitHub)."""
import json, re, sys, os, urllib.request, html
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
     "Accept-Language": "en-US,en;q=0.9", "Cookie": "CONSENT=YES+1; SOCS=CAI"}
os.makedirs(".yt", exist_ok=True); out = {}
for vid in sys.argv[1:]:
    try:
        page = urllib.request.urlopen(urllib.request.Request(f"https://www.youtube.com/watch?v={vid}", headers=H), timeout=40).read().decode("utf-8", "ignore")
        m = re.search(r'"shortDescription":"((?:[^"\\]|\\.)*)"', page)
        desc = json.loads('"' + m.group(1) + '"') if m else ""
        t = re.search(r'"title":"((?:[^"\\]|\\.)*)"', page)
        d = re.search(r'"publishDate":"([^"]+)"', page)
        out[vid] = {"title": json.loads('"' + t.group(1) + '"') if t else "", "published": d.group(1)[:10] if d else "", "description": desc}
        for q in ("maxresdefault", "sddefault", "hqdefault"):
            try:
                b = urllib.request.urlopen(f"https://i.ytimg.com/vi/{vid}/{q}.jpg", timeout=30).read()
                if len(b) > 5000: open(f".yt/{vid}.jpg", "wb").write(b); out[vid]["thumb"] = q; break
            except Exception: pass
    except Exception as e:
        out[vid] = {"error": str(e)}
json.dump(out, open(".yt/videos.json", "w"), indent=1, ensure_ascii=False)
