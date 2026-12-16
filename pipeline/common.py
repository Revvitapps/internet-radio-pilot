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
    parts = SENT_RE.split(text)[:sentences]
    # Never read a sentence cut in half: drop extra sentences that run long,
    # and skip the line entirely if even the first one is too long.
    while parts and len(" ".join(parts)) > max_chars:
        parts.pop()
    s = " ".join(parts)
    # Datelines alone ("Jerusalén.", "WASHINGTON (AP) -") are not a line worth reading.
    if len(s) < 40:
        return ""
    if s[-1] not in ".!?":
        s += "."
    return s


# Items that are not news for a newscast: lottery results, horoscopes, live blogs, deals.
SKIP_RE = re.compile(
    r"(loter[ií]a|mega millions|powerball|horóscopo|horoscope|\bsorteo|resultados .* en vivo|en vivo:|"
    r"live updates|cupones|ofertas del d[ií]a)",
    re.IGNORECASE,
)


def is_newsworthy(item) -> bool:
    return not SKIP_RE.search(item.get("title", ""))


def norm_title(t: str) -> str:
    return re.sub(r"[^a-z0-9áéíóúñü ]", "", clean(t).lower())[:80]
