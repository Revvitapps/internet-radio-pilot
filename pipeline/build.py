"""Build: turn collected items into an hourly bulletin script for each station.

No AI writing in this version: each story is its headline plus one short line,
credited to its source on air and linked on the site. US government items
(public domain) are read in fuller form.
"""
import json
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from common import DATA, WEB_STATIONS, first_sentence, is_newsworthy, load_stations

T = {
    "es": {
        "open": "Estás escuchando {name}. Noticias de casa, cada hora, en tu idioma. {date}.",
        "sponsor": "Estas noticias son presentadas por {sponsors}.",
        "headlines": "Los titulares de esta hora.",
        "home": "Las noticias de {region}.",
        "imm": "Ahora, la mesa de inmigración.",
        "item": "{title}. Según {source}: {line}",
        "item_short": "{title}, informa {source}.",
        "close": "Esto fue {name}. Volvemos con más noticias en la próxima hora. Encuentra cada fuente en nuestra página.",
        "and": " y ",
        "months": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
        "date": "{d} de {m}",
    },
    "en": {
        "open": "You're listening to {name}. News from home, every hour, in your language. {date}.",
        "sponsor": "This news is presented by {sponsors}.",
        "headlines": "Here are this hour's headlines.",
        "home": "The latest from the {region}.",
        "imm": "Now, the immigration desk.",
        "item": "{title}. {source} reports: {line}",
        "item_short": "{title}, from {source}.",
        "close": "That's {name}. More news at the top of the next hour. Every source is linked on our site.",
        "and": " and ",
        "months": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
        "date": "{m} {d}",
    },
}


def say_item(t, it):
    if it.get("public_domain"):
        # Government text is public domain: read up to two sentences.
        line = first_sentence(it["summary"], 400, sentences=2)
    else:
        line = first_sentence(it["summary"], 200)
    if line and line.lower()[:40] != it["title"].lower()[:40]:
        return t["item"].format(title=it["title"].rstrip(". "), source=it["source"], line=line)
    return t["item_short"].format(title=it["title"].rstrip(". "), source=it["source"])


def credit(it):
    return {"source": it["source"], "title": it["title"], "link": it["link"]}


def build_station(station, sponsors):
    t = T[station["lang"]]
    data = json.loads((DATA / f"{station['id']}.json").read_text())
    home = [i for i in data["home"] if is_newsworthy(i)]
    imm = [i for i in data["immigration"] if is_newsworthy(i)]
    now = datetime.now(ZoneInfo("America/Chicago"))
    date = t["date"].format(d=now.day, m=t["months"][now.month - 1])

    top3, rest = home[:3], home[3:8]
    segs = [
        {"block": ":00", "title": "Top of the hour", "text": " ".join([
            t["open"].format(name=station["name"], date=date),
            t["sponsor"].format(sponsors=t["and"].join(sponsors)),
            t["headlines"],
            *[it["title"].rstrip(".") + "." for it in top3],
        ]), "credits": [credit(i) for i in top3]},
        {"block": ":03", "title": "Home news", "text": " ".join(
            [t["home"].format(region=station["region"])] + [say_item(t, i) for i in top3 + rest]
        ), "credits": [credit(i) for i in top3 + rest]},
        {"block": ":09", "title": "Immigration desk", "text": " ".join(
            [t["imm"]] + [say_item(t, i) for i in imm[:5]]
        ), "credits": [credit(i) for i in imm[:5]]},
        {"block": ":57", "title": "Wrap-up", "text": t["close"].format(name=station["name"]), "credits": []},
    ]
    bulletin = {
        "station": station["id"],
        "name": station["name"],
        "lang": station["lang"],
        "generated_at": now.isoformat(),
        "collected_at": data.get("collected_at"),
        "segments": segs,
    }
    out = WEB_STATIONS / station["id"]
    out.mkdir(parents=True, exist_ok=True)
    (out / "latest.json").write_text(json.dumps(bulletin, ensure_ascii=False, indent=1))
    return bulletin


def main(only=None):
    cfg = load_stations()
    for st in cfg["stations"]:
        if only and st["id"] != only:
            continue
        b = build_station(st, cfg["sponsors"])
        words = sum(len(s["text"].split()) for s in b["segments"])
        print(f"{st['id']}: {words} words, about {words / 150:.1f} minutes")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
