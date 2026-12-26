"""Collect the channel's current videos and playlists (runs on GitHub, where YouTube is reachable)."""
import json, re, sys, urllib.request, html
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
     "Accept-Language": "en-US,en;q=0.9", "Cookie": "CONSENT=YES+1; SOCS=CAI"}
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=40).read().decode("utf-8", "ignore")
def rss(url):
    x = get(url); out = []
    for m in re.finditer(r"<entry>(.*?)</entry>", x, re.S):
        e = m.group(1)
        out.append({"id": re.search(r"<yt:videoId>([^<]+)", e).group(1),
                    "title": html.unescape(re.search(r"<title>([^<]*)", e).group(1)),
                    "published": re.search(r"<published>([^<]+)", e).group(1)[:10],
                    "description": html.unescape((re.search(r"<media:description>([^<]*)", e) or [None, ""])[1] if re.search(r"<media:description>", e) else "")})
    return out
out = {"errors": []}
import traceback
def step(name, fn):
    try: return fn()
    except Exception: out["errors"].append(name + ": " + traceback.format_exc()[-600:]); return None
page = step("videos page", lambda: get("https://www.youtube.com/@lumiandthemagicalworld/videos")) or ""
m = re.search(r'"channelId":"(UC[^"]+)"', page) or re.search(r'channel_id=(UC[\w-]+)', page) or re.search(r'"externalId":"(UC[^"]+)"', page)
cid = m.group(1) if m else None; out["channelId"] = cid; out["page_len"] = len(page)
if cid: out["recent"] = step("channel rss", lambda: rss(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"))
pl = step("playlists page", lambda: get("https://www.youtube.com/@lumiandthemagicalworld/playlists")) or ""
seen = {}
for m in re.finditer(r'"playlistId":"(PL[^"]+)"', pl): seen.setdefault(m.group(1), None)
# titles: look for each id followed by a title nearby
for pid in list(seen):
    i = pl.find(f'"playlistId":"{pid}"')
    seg = pl[max(0, i-3000): i+3000]
    t = re.findall(r'"title":\{"simpleText":"([^"]+)"\}', seg) or re.findall(r'"title":"([^"]+)"', seg)
    seen[pid] = html.unescape(t[0]) if t else None
out["playlists"] = {}
for pid, title in seen.items():
    try:
        out["playlists"][pid] = {"title": title, "videos": rss(f"https://www.youtube.com/feeds/videos.xml?playlist_id={pid}")}
    except Exception as e:
        out["playlists"][pid] = {"title": title, "error": str(e)}
import os; os.makedirs(".yt", exist_ok=True); json.dump(out, open(".yt/sync.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False)[:3000])
