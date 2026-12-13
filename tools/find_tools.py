"""Saved tools me search. Sirf padhta hai, stdlib only.

find_tools.py video subtitle caption      best matches (English keywords)
find_tools.py --free video edit           sirf free / free-limit wale
find_tools.py -n 15 mcp                   zyada results (default 8)
find_tools.py --info "whisperX"           ek tool ki poori detail
find_tools.py --topics                    topics aur unme kitne tools
"""
import argparse
import collections
import re
import sys

from add_reel import all_reels
from stars import attach

RANK = {"free": 0, "freemium": 1, "unknown": 2, "paid": 3}
STOP = {"the", "a", "for", "of", "to", "and", "in", "tool", "tools", "free", "best", "ke", "liye", "ka", "se", "me", "wala"}


def load():
    """One entry per tool; a tool saved from two reels is merged."""
    tools = {}
    for reel in attach(all_reels()):
        for x in reel.get("resources", []):
            link = x.get("link", "")
            key = link.rstrip("/").lower() if link.startswith("http") else x["name"].lower()
            tools.setdefault(key, (x, reel))
    return list(tools.values())


def score(terms, x, reel):
    # The reel's own text only counts when the reel is about 1-2 tools, else every tool in a list matches.
    story = " ".join(reel.get(k, "") for k in ("summary", "caption", "seenOnScreen")) if len(reel["resources"]) <= 2 else ""
    fields = [(x["name"], 5), (x.get("can", ""), 4), (x.get("tags", ""), 4), (x.get("category", ""), 2), (x.get("use", ""), 3), (x.get("about", ""), 3), (reel.get("title", ""), 2), (reel.get("group", ""), 2), (story, 1)]
    hits = [max((w for text, w in fields if re.search(r"\b" + re.escape(t), text, re.I)), default=0) for t in terms]
    return sum(1 for h in hits if h), sum(hits)


def price(x):
    stars = f", {x['stars']} stars" if "stars" in x else ""
    return x.get("pricing", "unknown") + (", open source" if x.get("openSource") else "") + stars + (", ARCHIVED" if x.get("archived") else "")


def short(text, size=140):
    text = " ".join((text or "").split())
    return text if len(text) <= size else text[:size].rsplit(" ", 1)[0] + "..."


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("words", nargs="*")
    parser.add_argument("--free", action="store_true")
    parser.add_argument("--info")
    parser.add_argument("--topics", action="store_true")
    parser.add_argument("-n", type=int, default=8)
    args = parser.parse_args()
    tools = load()

    if args.topics:
        for group, count in collections.Counter(reel.get("group", "") for _, reel in tools).most_common():
            print(f"{group}: {count}")
        return
    if args.info:
        found = [t for t in tools if args.info.lower() in t[0]["name"].lower()]
        found.sort(key=lambda t: not t[0]["name"].lower().startswith(args.info.lower()))
        for x, reel in found[:3]:
            print(f"{x['name']} [{price(x)}]\ncategory: {x.get('category', 'unknown')} | kahan: {x.get('where', 'unknown')}\nkya kar sakta hai: {x.get('can', 'unknown')}\nkis kaam me: {x.get('use', 'likha nahi')}\n{x.get('about', '')}\nlink: {x.get('link')}\nsource: {x.get('source')}"
                  f"\nverified: {x.get('verified')} | saved: {reel.get('addedAt')} | reel: {reel.get('url')}"
                  f"\nreel summary: {short(reel.get('summary'), 500)}\n")
        if not found:
            print("is naam ka tool nahi mila")
        return

    terms = [w.lower() for w in args.words if w.lower() not in STOP]
    if not terms:
        return parser.print_help()
    ranked = []
    for x, reel in tools:
        if args.free and x.get("pricing") not in ("free", "freemium"):
            continue
        matched, points = score(terms, x, reel)
        if points > 1:  # a single passing mention in reel text is noise
            ranked.append((-matched, -points, RANK.get(x.get("pricing"), 2), x["name"].lower(), x, reel))
    ranked.sort(key=lambda r: r[:4])
    print(f"{len(ranked)} match, top {min(args.n, len(ranked))} (kul {len(tools)} tools)")
    for matched, _, _, _, x, reel in ranked[: args.n]:
        print(f"{x['name']} | {price(x)} | {-matched}/{len(terms)} words | {x.get('where', '?')} | {short(x.get('can') or x.get('about'))} | {x.get('link')}")


if __name__ == "__main__":
    main()
