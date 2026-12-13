"""Chalao: python tools/selftest.py  (asli data ko nahi chhedta)"""
import json
import os
import pathlib
import tempfile

temp = pathlib.Path(tempfile.mkdtemp())
os.environ["REEL_DATA"], os.environ["REEL_SHARED"] = str(temp / "data"), str(temp / "shared")
import add_reel as a  # noqa: E402  (env pehle set hona chahiye)

tool = {"name": "X", "can": "c", "category": "3D", "where": "Website", "link": "https://x.dev", "pricing": "free"}
record = {"url": "https://www.instagram.com/reel/AAA/", "title": "t", "summary": "s", "group": "g",
          "caption": "private caption", "seenOnScreen": "screen", "sharedBy": "friend", "resources": [tool]}


def fails(bad):
    try:
        a.save(bad)
    except SystemExit:
        return True
    return False


a.save(dict(record), "card1.jpg")
assert len(a.all_reels()) == 1
assert fails(dict(record)), "same reel twice"
assert fails({**record, "url": "https://www.instagram.com/reel/BBB/", "resources": [{"name": "Y"}]}), "incomplete tool"
a.save({**record, "url": "https://www.instagram.com/reel/CCC/", "resources": [dict(tool, name="x")]})
assert len(a.all_reels()) == 1, "duplicate tool must be skipped"
assert {"card1.jpg", "AAA", "CCC"} <= a.seen()

assert a.share() == 1 and a.share() == 0
text = (temp / "shared" / "AAA.json").read_text(encoding="utf-8")
assert not any(word in text for word in ("private caption", "screen", "friend")), "private field shared"
assert a.all_reels()[0]["caption"] == "private caption", "local copy wins"
(temp / "data" / "reels.json").write_text("[]", encoding="utf-8")  # a friend: only the shared folder
assert [r["title"] for r in a.all_reels()] == ["t"] and "AAA" in a.seen()
assert fails(dict(record)), "friend must not add a shared reel again"
print("selftest OK")
