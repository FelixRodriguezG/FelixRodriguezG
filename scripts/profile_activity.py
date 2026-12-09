import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

user = os.environ["PROFILE_USER"]
headers = {"Accept": "application/vnd.github+json", "Authorization": "Bearer " + os.environ["GH_TOKEN"], "User-Agent": "profile-activity"}
def get(path):
    req = urllib.request.Request("https://api.github.com" + path, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

profile = get("/users/" + user)
repos = []
for page in range(1, 21):
    batch = get(f"/users/{user}/repos?per_page=100&page={page}&type=owner")
    repos.extend(batch)
    if len(batch) < 100:
        break
else:
    raise RuntimeError("Repository pagination limit exceeded")
original = [r for r in repos if not r["fork"]]
active = [r for r in original if not r["archived"]]
rows = [
    ("public repositories", profile["public_repos"]),
    ("active non-fork repositories", len(active)),
    ("stars on non-fork repositories", sum(r["stargazers_count"] for r in original)),
    ("followers", profile["followers"]),
]
lines = "".join(f'<text x="24" y="{72+i*25}" fill="#a9b1d6">{escape(label)}</text><text x="475" y="{72+i*25}" text-anchor="end" fill="#7dcfff">{value}</text>' for i,(label,value) in enumerate(rows))
date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="500" height="185" viewBox="0 0 500 185" role="img"><title>Public GitHub activity</title><rect x="1" y="1" width="498" height="183" rx="8" fill="#1a1b26" stroke="#414868"/><g font-family="monospace" font-size="13"><text x="24" y="30" fill="#9ece6a">$ github --public</text>{lines}<text x="24" y="171" fill="#a9b1d6" font-size="10">Updated {date} UTC · public data only</text></g></svg>'''
Path("img/github-activity.svg").write_text(svg, encoding="utf-8")
