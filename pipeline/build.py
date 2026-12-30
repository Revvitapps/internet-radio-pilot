"""Build: turn collected items into an hourly bulletin script for each station.

With ANTHROPIC_API_KEY set, write.py has Claude write original stories in our own
words, merged across outlets and credited (see write.py for why). Without it, or if
the writer fails, each story falls back to its headline plus one short credited line.
"""
import json
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from common import DATA, WEB_STATIONS, first_sentence, is_newsworthy, load_stations

T = {
    "es": {
        "open": "Hola, qué gusto tenerle con nosotros. Está escuchando {name}, las noticias de casa, en su idioma, esté donde esté aquí en Estados Unidos. Hoy es {date}. Acomódese, que tenemos mucho que contarle.",
        "headlines": "Primero, lo más importante de esta hora.",
        "home": "Bueno, vámonos para casa. Esto es lo que está pasando en {region}.",
        "imm": "Y ahora, algo que nos toca de cerca a todos los que vivimos aquí: la mesa de inmigración.",
        "item": "{title}. Según {source}: {line}",
        "item_short": "{title}, informa {source}.",
        "close": "Y hasta aquí llegamos por ahora. Gracias por acompañarnos en {name}. Si alguna de estas noticias le tocó el corazón, compártala con su familia; todas las fuentes están en nuestra página. Cuídese mucho, y nos escuchamos en la próxima hora.",
        "and": " y ",
        "months": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
        "date": "{d} de {m}",
    },
    "en": {
        "open": "Hey, welcome in. You're listening to {name}, news from home in your language, wherever you are in the States. It's {date}. Grab a coffee, we've got a lot to catch you up on.",
        "headlines": "First, the stories you need to know this hour.",
        "home": "Alright, here's what's happening in the {region}.",
        "imm": "And now, the news that hits closest to home for so many of us here: the immigration desk.",
        "item": "{title}. {source} reports: {line}",
        "item_short": "{title}, from {source}.",
        "close": "And that's where we'll leave it for now. Thanks for spending a few minutes with us on {name}. If something you heard today matters to someone you love, pass it on; every source is linked on our site. Take care of yourself, and we'll talk again next hour.",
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


def ai_segments(t, station, data):
    import write  # only needs the anthropic package when the key is set

    script, items = write.write_station(station, data)

    def creds(ids):
        seen, out = set(), []
        for i in ids:
            if 0 <= i < len(items) and items[i]["_link"] not in seen:
                seen.add(items[i]["_link"])
                out.append({"source": items[i]["source"], "title": items[i]["title"], "link": items[i]["_link"]})
        return out

    top = [h.rstrip(". ") + "." for h in script.headlines[:3]]
    lead_ids = [i for s in script.home[:3] for i in s.item_ids]
    return top, [
        {"block": ":03", "title": "Home news", "text": " ".join(
            [t["home"].format(region=station["region"])] + [s.text for s in script.home]
        ), "credits": creds([i for s in script.home for i in s.item_ids])},
        {"block": ":09", "title": "Immigration desk", "text": " ".join(
            [t["imm"]] + [s.text for s in script.immigration]
        ), "credits": creds([i for s in script.immigration for i in s.item_ids])},
    ], creds(lead_ids)


def build_station(station, sponsors):
    t = T[station["lang"]]
    data = json.loads((DATA / f"{station['id']}.json").read_text())
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            top, body, top_credits = ai_segments(t, station, data)
            return finish(station, t, sponsors, data, top, top_credits, body, "ai")
        except Exception as exc:  # the station still goes out in the headline format
            print(f"   ! writer failed for {station['id']}, using headline format: {exc}")
    home = [i for i in data["home"] if is_newsworthy(i)]
    imm = [i for i in data["immigration"] if is_newsworthy(i)]
    top3, rest = home[:3], home[3:8]
    body = [
        {"block": ":03", "title": "Home news", "text": " ".join(
            [t["home"].format(region=station["region"])] + [say_item(t, i) for i in top3 + rest]
        ), "credits": [credit(i) for i in top3 + rest]},
        {"block": ":09", "title": "Immigration desk", "text": " ".join(
            [t["imm"]] + [say_item(t, i) for i in imm[:5]]
        ), "credits": [credit(i) for i in imm[:5]]},
    ]
    top = [it["title"].rstrip(".") + "." for it in top3]
    return finish(station, t, sponsors, data, top, [credit(i) for i in top3], body, "headlines")


def finish(station, t, sponsors, data, top, top_credits, body, mode):
    now = datetime.now(ZoneInfo("America/Chicago"))
    date = t["date"].format(d=now.day, m=t["months"][now.month - 1])
    # sponsors = {"short": shown on the site, "spot": the spoken sponsor read}
    spot = sponsors["spot"]
    shown = spot.replace("Revvit dot I O", "Revvit.io").replace("Revvit punto I O", "Revvit.io").replace("Goodman F L", "Goodman FL")
    segs = [
        {"block": ":00", "title": "Top of the hour",
         "text": " ".join([t["open"].format(name=station["name"], date=date), t["headlines"], *top]),
         "credits": top_credits},
        {"block": ":02", "title": "From our sponsors", "text": shown, "speak": spot, "credits": []},
        *body,
        {"block": ":57", "title": "Wrap-up", "text": t["close"].format(name=station["name"]), "credits": []},
    ]
    bulletin = {
        "mode": mode,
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
        b = build_station(st, cfg["sponsor_line"][st["lang"]])
        words = sum(len(s["text"].split()) for s in b["segments"])
        print(f"{st['id']}: {words} words, about {words / 150:.1f} minutes")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
