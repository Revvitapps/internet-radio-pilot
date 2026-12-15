"""Shared helpers for the Revvit Radio pipeline."""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
WEB_STATIONS = ROOT / "web" / "public" / "stations"


def load_stations():
    return json.loads((ROOT / "web" / "data" / "stations.json").read_text())


TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")
JUNK_RE = re.compile(
    r"(The post .*? appeared first on .*?\.?$|Read more.*$|Leer m[aá]s.*$|Seguir leyendo.*$|\[…\]|\[\.\.\.\]|…$)",
    re.IGNORECASE,
)


def clean(text: str) -> str:
    """Strip HTML, entities, feed boilerplate and extra whitespace."""
    if not text:
        return ""
    text = html.unescape(TAG_RE.sub(" ", text))
    text = WS_RE.sub(" ", text).strip()
    text = JUNK_RE.sub("", text).strip()
    return text


SENT_RE = re.compile(r"(?<=[.!?])\s+")


def first_sentence(text: str, max_chars: int = 220, sentences: int = 1) -> str:
    """A short line from a summary: the first sentence(s), cut at a word if too long."""
    text = clean(text)
    if not text:
        return ""
    s = " ".join(SENT_RE.split(text)[:sentences])
    if len(s) > max_chars:
        s = s[:max_chars].rsplit(" ", 1)[0].rstrip(",;:") + "."
    if s and s[-1] not in ".!?":
        s += "."
    return s


def norm_title(t: str) -> str:
    return re.sub(r"[^a-z0-9áéíóúñü ]", "", clean(t).lower())[:80]
