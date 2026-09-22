"""Fetch YouTube transcripts into sources/transcripts/ (private working input, never shared).
Usage (always in the conda env "datasci"):
  conda run -n datasci python sources/fetch_transcripts.py <name>=<video_id> [...]
"""
import sys
from pathlib import Path
from youtube_transcript_api import IpBlocked, RequestBlocked, YouTubeTranscriptApi

OUT = Path(__file__).resolve().parent / "transcripts"
OUT.mkdir(exist_ok=True)

def fetch(video_id):
    try:  # library v1.x
        return [(s.start, s.text) for s in YouTubeTranscriptApi().fetch(video_id, languages=["en"])]
    except AttributeError:  # older versions
        return [(d["start"], d["text"]) for d in YouTubeTranscriptApi.get_transcript(video_id, languages=["en"])]

def stamp(sec):
    sec = int(sec)
    return f"{sec // 3600:d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"

for arg in sys.argv[1:]:
    name, vid = arg.split("=", 1)
    try:
        rows = fetch(vid)
    except (IpBlocked, RequestBlocked) as e:
        # Stop the whole batch, not just this video: retrying the rest immediately would hit the same
        # block harder. Never work around this - wait and retry later, slowly.
        print(f"{name}: BLOCKED ({type(e).__name__}) - stopping here, not trying the rest of this batch")
        break
    except Exception as e:
        print(f"{name}: FAILED ({type(e).__name__})")
        continue
    lines = [f"# {name}  https://www.youtube.com/watch?v={vid}", ""]
    lines += [f"[{stamp(t)}] {txt.replace(chr(10), ' ')}" for t, txt in rows]
    path = OUT / f"{name}.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    words = sum(len(t.split()) for _, t in rows)
    print(f"{name}: {len(rows)} lines, {words} words, length {stamp(rows[-1][0]) if rows else '0'} -> {path.relative_to(OUT.parent.parent)}")
