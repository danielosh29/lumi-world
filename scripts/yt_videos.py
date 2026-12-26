"""Fetch description + thumbnail for given video ids (runs on GitHub)."""
import json, re, sys, os, urllib.request, html
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
     "Accept-Language": "en-US,en;q=0.9", "Cookie": "CONSENT=YES+1; SOCS=CAI"}
os.makedirs(".yt", exist_ok=True); out = {}
for vid in sys.argv[1:]:
    try:
        page = urllib.request.urlopen(urllib.request.Request(f"https://www.youtube.com/watch?v={vid}", headers=H), timeout=40).read().decode("utf-8", "ignore")
        i = page.find('shortDescription'); desc = ""
        if i > -1:
            seg = page[i: i + 6000]
            m = re.search(r'shortDescription\\?":\\?"(.*?)\\?",\\?"', seg, re.S)
            raw = m.group(1) if m else seg[:1500]
            try: desc = json.loads('"' + raw.replace('\\\\"', '\\"') + '"')
            except Exception: desc = raw
        else:
            m = re.search(r'<meta name="description" content="([^"]*)"', page); desc = html.unescape(m.group(1)) if m else "(no description found)"
        t = re.search(r'<meta name="title" content="([^"]*)"', page)
        d = re.search(r'"publishDate":"([^"]+)"', page) or re.search(r'itemprop="datePublished" content="([^"]+)"', page)
        out[vid] = {"title": html.unescape(t.group(1)) if t else "", "published": d.group(1)[:10] if d else "", "description": desc}
        for q in ("maxresdefault", "sddefault", "hqdefault"):
            try:
                b = urllib.request.urlopen(f"https://i.ytimg.com/vi/{vid}/{q}.jpg", timeout=30).read()
                if len(b) > 5000: open(f".yt/{vid}.jpg", "wb").write(b); out[vid]["thumb"] = q; break
            except Exception: pass
    except Exception as e:
        out[vid] = {"error": str(e)}
json.dump(out, open(".yt/videos.json", "w"), indent=1, ensure_ascii=False)
