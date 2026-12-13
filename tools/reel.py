"""Helper for collector-agent. No login, no API keys.

reel.py <reel url> ...   download (3 at a time), caption + frames -> data/media/<code>/
reel.py --audio <url>    same, plus local Whisper transcript (slow; only when caption and frames are not enough)
reel.py --dashboard      shared + local reels -> data/dashboard.html, data/catalog.md
reel.py --share          copy your new reels to shared/reels/ (no captions, no names), then commit and push
reel.py --clean          delete data/media
reel.py --site <folder>  public website (index.html) sirf shared/ data se
reel.py --install-helper copy project-helper to ~/.claude/agents with this folder's path
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import add_reel
from add_reel import all_reels, share
from stars import attach

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MEDIA = DATA / "media"
MODEL = os.environ.get("WHISPER_MODEL", "small")
FRAMES = 10


def run(*cmd, timeout=120):
    done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if done.returncode:
        raise RuntimeError((done.stderr.strip().splitlines() or ["command failed"])[-1])
    return done.stdout


def process(url, model):
    match = re.match(r"https://www\.instagram\.com/(?:reel|reels|p)/([A-Za-z0-9_-]+)", url)
    if not match:
        raise RuntimeError("instagram reel link nahi hai")
    out = MEDIA / match.group(1)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)

    info = json.loads(run(
        sys.executable, "-m", "yt_dlp", "--no-playlist", "--no-progress", "--max-filesize", "100M",
        "-S", "res:480", "--merge-output-format", "mp4", "--dump-single-json", "--no-simulate",
        "-o", str(out / "video.%(ext)s"), "--", url,
    ))
    video = next(out.glob("video.*"), None)
    if not video:
        raise RuntimeError("video download nahi hui")

    probe = json.loads(run("ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration", "-of", "json", str(video)))
    duration = float(probe["format"]["duration"])
    has_audio = any(s["codec_type"] == "audio" for s in probe["streams"])

    run("ffmpeg", "-y", "-i", str(video), "-vf", f"fps={FRAMES}/{max(duration, 1)},scale=540:-2",
        "-frames:v", str(FRAMES), str(out / "frame_%02d.jpg"))

    transcript, language = "", ""
    if has_audio and model:
        segments, meta = model.transcribe(str(video), vad_filter=True)
        transcript = " ".join(s.text.strip() for s in segments)
        language = meta.language

    run("ffmpeg", "-y", "-i", str(out / "frame_%02d.jpg"), "-vf", f"scale=360:-2,tile=5x{FRAMES // 5}",
        "-frames:v", "1", str(out / "sheet.jpg"))

    result = {
        "url": url,
        "creator": info.get("channel") or info.get("uploader") or "unknown",
        "caption": info.get("description") or "",
        "durationSec": round(duration),
        "hasAudio": has_audio,
        "language": language,
        "transcript": transcript,
    }
    (out / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    video.unlink()  # videos are not kept
    return out


def catalog(reels):
    """data/catalog.md: one short line per tool, for project-helper (cheaper to read than reels.json)."""
    tools = {}
    for reel in reels:
        for x in reel.get("resources", []):
            key = x["link"].rstrip("/").lower() if x["link"].startswith("http") else x["name"].lower()
            tools.setdefault(key, (x, reel))
    lines = [
        " | ".join([
            x["name"], x.get("pricing", "unknown") + (", open source" if x.get("openSource") else ""),
            " ".join(f'{x.get("can", "")}. {x.get("about", "")}'.split()), x["link"], f'{reel.get("group", "")}: {reel.get("title", "")}',
        ])
        for x, reel in tools.values()
    ]
    head = "# Saved tools (naam | price | kya hai | link | topic: reel)\n"
    (DATA / "catalog.md").write_text(head + "\n".join(sorted(lines, key=str.lower)) + "\n", encoding="utf-8")


def duplicates(reels):
    """Same tool saved under two names, or one name pointing at two links."""
    names, links = {}, {}
    for reel in reels:
        for x in reel.get("resources", []):
            link = x.get("link", "").rstrip("/").lower()
            names.setdefault(x["name"].lower(), set()).add(link)
            if link.startswith("http"):
                links.setdefault(link, set()).add(x["name"])
    return [f"{k}: {sorted(v)}" for found in (names, links) for k, v in found.items() if len(v) > 1]


def install_helper():
    text = (ROOT / "tools" / "agents" / "project-helper.md").read_text(encoding="utf-8")
    if os.name != "nt":
        text = text.replace(".venv/Scripts/python.exe", ".venv/bin/python")
    target = pathlib.Path.home() / ".claude" / "agents" / "project-helper.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text.replace("{{PROJECT}}", ROOT.as_posix()), encoding="utf-8")
    print("installed:", target)


def render(reels):
    """The dashboard page with these reels inside it."""
    data = json.dumps(reels, ensure_ascii=False).replace("<", "\\u003c")
    html, count = re.subn(
        r'(<script id="data" type="application/json">).*?(</script>)',
        lambda m: m.group(1) + data + m.group(2),
        (ROOT / "tools" / "dashboard_template.html").read_text(encoding="utf-8"), count=1, flags=re.S,
    )
    if not count:
        raise RuntimeError("dashboard_template.html me data block nahi mila")
    return html


def site(folder):
    add_reel.DATA = ROOT / "no-private-data"  # public page: never this laptop's captions or names
    out = pathlib.Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    reels = attach(all_reels())
    (out / "index.html").write_text(render(reels), encoding="utf-8")
    print(f"site: {len(reels)} reels -> {out / 'index.html'}")


def dashboard():
    DATA.mkdir(exist_ok=True)
    reels = attach(all_reels())
    (DATA / "dashboard.html").write_text(render(reels), encoding="utf-8")
    catalog(reels)
    print(f"dashboard: {len(reels)} reels")
    for line in duplicates(reels):
        print("DUPLICATE, ek naam aur ek link rakho ->", line)


def main(args):
    if args == ["--dashboard"]:
        return dashboard()
    if len(args) == 2 and args[0] == "--site":
        return site(args[1])
    if args == ["--share"]:
        print(f"shared: {share()} nayi reels. Ab: git add shared && git commit -m \"new reels\" && git push")
        return
    if args == ["--install-helper"]:
        return install_helper()
    if args == ["--clean"]:
        return shutil.rmtree(MEDIA, ignore_errors=True)
    if not args:
        return print(__doc__)

    model = None
    if args[0] == "--audio":
        args = args[1:]
        from faster_whisper import WhisperModel

        model = WhisperModel(MODEL, device="cpu", compute_type="int8")

    def one(url):
        start = time.time()
        try:
            print("OK", url, process(url, model), f"{time.time() - start:.0f}s", flush=True)
        except Exception as error:
            print("FAIL", url, error, f"{time.time() - start:.0f}s", flush=True)

    with ThreadPoolExecutor(max_workers=1 if model else 3) as pool:
        list(pool.map(one, args))


if __name__ == "__main__":
    main(sys.argv[1:])
