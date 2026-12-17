"""Write: Claude turns the collected items into an ORIGINAL newscast script.

Why: reading an outlet's article text aloud is republishing it. Facts are free to
use, so the writer reports what happened in our own words, merges the same story
from several outlets, and credits every outlet by name on air (and links them on
the site). US government text (VOA, USCIS, Federal Register) is public domain.

Needs ANTHROPIC_API_KEY. Without it, build.py falls back to the headline format.
"""
import json
import os

import anthropic
from pydantic import BaseModel

from common import is_newsworthy

MODEL = os.environ.get("REVVIT_WRITER_MODEL") or "claude-haiku-5-5"
EFFORT = os.environ.get("REVVIT_WRITER_EFFORT", "medium")
MAX_HOME, MAX_IMM = 45, 25  # newest items sent per bucket


class Story(BaseModel):
    text: str  # the spoken story, 50 to 110 words
    item_ids: list[int]  # every collected item this story draws on


class Script(BaseModel):
    headlines: list[str]  # 3 short spoken headlines, our own words
    home: list[Story]
    immigration: list[Story]


LANG = {"es": "Spanish (neutral Latin American, as spoken on US Spanish-language radio)", "en": "English"}

SYSTEM = """You write news bulletins for Revvit Radio, an internet radio service for immigrant families in the United States who want news from home in their own language. Your script is read aloud by a text-to-speech voice.

Copyright rules (these matter most):
- Report the facts in your own words. Never copy sentences or distinctive phrasing from an item; no more than five words in a row from any item, except names, titles and official quotes from items marked public_domain.
- Items marked public_domain (US government sources such as VOA, USCIS, the Federal Register) may be followed closely.
- Use only facts stated in the items. Never add facts, numbers, causes or context from your own knowledge. If an item is too thin to say anything beyond its headline, either combine it with other items on the same event or leave it out.
- Credit every story on air: name the outlet or outlets it comes from ("según La Jornada y Proceso", "Border Report reports"). When several outlets cover the same event, merge them into one story and credit all of them.

Editorial rules:
- Pick the stories that matter most to someone from this region now living in the US: politics, economy, safety, migration, remittances, public health, big local events. Skip lottery results, horoscopes, celebrity gossip, sports scores, ads and deals.
- Editorials and opinion columns: only if clearly attributed as opinion ("en un editorial, La Jornada sostiene que...").
- Neutral, calm, factual tone. No speculation and no advice.
- Write for the ear: short sentences, no URLs, no parentheses, no bullet symbols, no abbreviations a voice would misread. Write numbers and dates the way a newsreader says them.
- Do not repeat the same story in the home and immigration sections.
- Return item_ids for every item each story draws on, using the ids given."""

BRIEF = """Station: {name} ({region})
Language for every word of the script: {lang}

Write:
- headlines: exactly 3 short spoken headlines for the top of the hour.
- home: {home_n} stories of news from {region}, most important first, each 60 to 110 words.
- immigration: {imm_n} stories for the immigration desk (US immigration policy, courts, enforcement, consulates, life for immigrants in the US), each 50 to 100 words.
If there are not enough good items, write fewer stories rather than padding.

Items (JSON, newest first):
{items}"""


def _items(data):
    out = []
    for bucket, cap in (("home", MAX_HOME), ("immigration", MAX_IMM)):
        for it in [i for i in data[bucket] if is_newsworthy(i)][:cap]:
            out.append({
                "id": len(out),
                "bucket": bucket,
                "source": it["source"],
                "public_domain": it.get("public_domain", False),
                "published": it["published"][:16],
                "title": it["title"],
                "summary": it["summary"][:700],
                "_link": it["link"],
            })
    return out


def write_station(station, data, home_n=12, imm_n=6):
    """Returns (script, items) or raises. items keep their links for the credits."""
    items = _items(data)
    if not items:
        raise ValueError("no items collected")
    visible = [{k: v for k, v in it.items() if k != "_link"} for it in items]
    client = anthropic.Anthropic()
    # Server-side refusal fallbacks exist for Opus/Sonnet/Fable, not Haiku 5.5;
    # on a Haiku refusal build.py uses the headline format for that run.
    extra = {} if "haiku" in MODEL else {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}
    resp = client.beta.messages.parse(
        model=MODEL,
        max_tokens=16000,
        **extra,
        output_config={"effort": EFFORT},
        system=SYSTEM,
        messages=[{"role": "user", "content": BRIEF.format(
            name=station["name"], region=station["region"], lang=LANG[station["lang"]],
            home_n=home_n, imm_n=imm_n, items=json.dumps(visible, ensure_ascii=False),
        )}],
        output_format=Script,
    )
    if resp.stop_reason != "end_turn" or resp.parsed_output is None:
        raise RuntimeError(f"writer stopped: {resp.stop_reason}")
    u = resp.usage
    print(f"   writer {resp.model}: {u.input_tokens} in / {u.output_tokens} out tokens")
    return resp.parsed_output, items
