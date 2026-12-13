"""GitHub stars aur last update laata hai -> shared/stars.json (dashboard isse padhta hai).

stars.py    saare saved GitHub repos ke liye. `gh` login ho to tez; warna bina login 60 per ghanta.
"""
import json
import re
import subprocess
import urllib.request

from add_reel import SHARED, all_reels

FILE = SHARED.parent / "stars.json"
REPO = re.compile(r"https?://github\.com/([\w.-]+)/([\w.-]+)", re.I)


def repo_of(link):
    match = REPO.match(link or "")
    return f"{match[1]}/{match[2].removesuffix('.git')}".lower() if match else ""


def attach(reels):
    """Puts saved star counts on each tool (in memory only)."""
    stars = json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {}
    for reel in reels:
        for x in reel.get("resources", []):
            x.update(stars.get(repo_of(x.get("link")), {}))
    return reels


def fetch(repo):
    try:
        done = subprocess.run(["gh", "api", f"repos/{repo}"], capture_output=True, text=True, encoding="utf-8", timeout=30)
        if done.returncode == 0:
            return json.loads(done.stdout)
    except FileNotFoundError:
        pass
    with urllib.request.urlopen(f"https://api.github.com/repos/{repo}", timeout=30) as reply:
        return json.load(reply)


def main():
    stars = json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {}
    repos = sorted({repo_of(x.get("link")) for r in all_reels() for x in r.get("resources", [])} - {""})
    failed = []
    for repo in repos:
        try:
            info = fetch(repo)
            stars[repo] = {"stars": info["stargazers_count"], "updated": info["pushed_at"][:10], "archived": info["archived"]}
        except Exception as error:  # purani value rehne do
            failed.append(f"{repo} ({error})")
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(json.dumps(stars, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"stars: {len(repos) - len(failed)}/{len(repos)} repos")
    for line in failed:
        print("FAIL", line)


if __name__ == "__main__":
    main()
