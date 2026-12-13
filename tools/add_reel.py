"""Records jodta hai, taaki agent ko reels.json padhna ya caption dobara likhna na pade.

add_reel.py new <code|url|card> ...            jo abhi tak dekhe nahi gaye, sirf wahi print
add_reel.py save <record.json> [--card X]      record jodo (caption/creator result.json se khud bharta hai)
add_reel.py skip <url> "<wajah>" [--card X] [--failed]

data/ sirf is laptop ka hai; shared/reels/ (git me) sab ka hai. Dono milkar dashboard banate hain.
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import sys

DATA = pathlib.Path(os.environ.get("REEL_DATA") or pathlib.Path(__file__).resolve().parent.parent / "data")
SHARED = pathlib.Path(os.environ.get("REEL_SHARED") or pathlib.Path(__file__).resolve().parent.parent / "shared" / "reels")
PRIVATE = ("caption", "seenOnScreen", "sharedBy", "creator")  # never leave this laptop
CODE = re.compile(r"/(?:reel|reels|p)/([A-Za-z0-9_-]+)")
PRICES = {"free", "freemium", "paid", "unknown"}


def read(name):
    path = DATA / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def write(name, value):
    DATA.mkdir(parents=True, exist_ok=True)
    temp = DATA / (name + ".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(DATA / name)  # a stopped run never leaves half a file


def code(text):
    match = CODE.search(text)
    return match.group(1) if match else text


def all_reels():
    """Shared reels plus this laptop's own; the local copy wins (it has the caption). Oldest first."""
    reels = {}
    for path in sorted(SHARED.glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        reels[code(record["url"])] = record
    for record in read("reels.json"):
        reels[code(record["url"])] = record
    return sorted(reels.values(), key=lambda r: r.get("addedAt", ""))


def share():
    """One file per reel, so two people adding reels never conflict in git."""
    SHARED.mkdir(parents=True, exist_ok=True)
    added = 0
    for record in read("reels.json"):
        path = SHARED / f"{code(record['url'])}.json"
        text = json.dumps({k: v for k, v in record.items() if k not in PRIVATE}, ensure_ascii=False, indent=2) + "\n"
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            added += not path.exists()
            path.write_text(text, encoding="utf-8")
    return added


def seen():
    keys = set()
    for item in read("seen.json"):
        keys |= {item.get("code"), item.get("card")}
    keys |= {code(r["url"]) for r in all_reels()} | {code(r.get("url", "")) for r in read("skipped.json")}
    return keys - {None, ""}


def mark(url, card, result):
    items = [x for x in read("seen.json") if x.get("code") != code(url)]
    write("seen.json", items + [{"code": code(url), "card": card, "result": result}])


def skip(url, reason, card="", failed=False):
    write("skipped.json", [x for x in read("skipped.json") if code(x.get("url", "")) != code(url)] + [{"url": url, "reason": reason}])
    mark(url, card, "failed" if failed else "skipped")


def same(a, b):
    link = lambda x: x.get("link", "").rstrip("/").lower()
    return a["name"].lower() == b["name"].lower() or (link(a).startswith("http") and link(a) == link(b))


def save(record, card=""):
    for field in ("url", "title", "summary", "group", "resources"):
        if field not in record or (field != "resources" and not record[field]):
            raise SystemExit(f"ERROR: '{field}' chahiye")
    if not CODE.search(record["url"]):
        raise SystemExit("ERROR: url instagram reel/post ka nahi hai")
    reels, everyone = read("reels.json"), all_reels()
    if any(code(r["url"]) == code(record["url"]) for r in everyone):
        raise SystemExit("ERROR: ye reel pehle se saved hai")

    saved = [x for r in everyone for x in r.get("resources", [])]
    fresh, repeats = [], []
    for x in record["resources"]:
        missing = [f for f in ("name", "can", "category", "where", "link", "pricing") if not x.get(f)]
        if missing or x["pricing"] not in PRICES:
            raise SystemExit(f"ERROR: tool {x.get('name')!r} me ye theek karo: {missing or 'pricing (free|freemium|paid|unknown)'}")
        old = next((s for s in saved + fresh if same(s, x)), None)
        (repeats.append(old["name"]) if old else fresh.append(x))
    if record["resources"] and not fresh:
        skip(record["url"], "already saved: " + ", ".join(repeats), card)
        print("SKIP (pehle se saved):", ", ".join(repeats))
        return

    result = DATA / "media" / code(record["url"]) / "result.json"
    if result.exists():
        info = json.loads(result.read_text(encoding="utf-8"))
        record["caption"] = record.get("caption") or info.get("caption", "")
        record["creator"] = record.get("creator") or info.get("creator", "")
    record["resources"] = fresh
    record.setdefault("addedAt", datetime.date.today().isoformat())
    write("reels.json", reels + [record])
    mark(record["url"], card, "saved")
    print(f"SAVED: {record['title']} ({len(fresh)} tools)" + (f" | pehle se saved, dobara nahi joda: {', '.join(repeats)}" if repeats else ""))


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=["new", "save", "skip"])
    parser.add_argument("items", nargs="+")
    parser.add_argument("--card", default="")
    parser.add_argument("--failed", action="store_true")
    args = parser.parse_args(argv)
    if args.action == "new":
        known = seen()
        print("\n".join(x for x in args.items if code(x) not in known) or "kuch naya nahi")
    elif args.action == "save":
        save(json.loads(pathlib.Path(args.items[0]).read_text(encoding="utf-8")), args.card)
    else:
        if len(args.items) != 2:
            raise SystemExit('ERROR: skip <url> "<wajah>"')
        skip(args.items[0], args.items[1], args.card, args.failed)
        print("SKIPPED")


if __name__ == "__main__":
    main()
