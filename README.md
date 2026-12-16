# Revvit Radio (test site)

Hourly news bulletins from home for immigrant families in the US, in their own language. $1.99/month.

## How it works

```
feeds ──► pipeline/collect.py ──► data/<station>.json        (every hour, last 48 h, de-duplicated)
            pipeline/build.py   ──► web/public/stations/<id>/latest.json   (script + sources)
            pipeline/voice.py   ──► web/public/stations/<id>/latest.mp3    (Kokoro voice, 64 kbps)
web/ (Next.js) ──► station pages with player, credited sources, $1.99 Stripe checkout
```

Stations and their feeds live in `web/data/stations.json`. Launch stations: México, Centroamérica, US Immigration Desk.

### Content rules (built in)
- Non-government stories are read as **headline + one short line**, credited on air ("Según Prensa Libre…") and linked on the station page. Never full articles.
- US government sources (USCIS, Federal Register) are public domain and are read in fuller form.

## Run the pipeline

```bash
cd pipeline
pip install -r requirements.txt     # Kokoro also needs espeak-ng: apt-get install -y espeak-ng
python run_hourly.py                # all stations
python run_hourly.py mexico         # one station
```
Kokoro downloads its model from Hugging Face on first run. Schedule `run_hourly.py` at :55 every hour (cron, or a GitHub Action / small server).

## Run the site

```bash
cd web
npm install
npm run dev     # http://localhost:3000
```

### Environment variables (site)
| Name | What |
|---|---|
| `STRIPE_SECRET_KEY` | Stripe secret key (test mode first) |
| `STRIPE_PRICE_MONTHLY` | Price id for $1.99/month |
| `STRIPE_PRICE_YEARLY` | Price id for $19.99/year |
| `SITE_URL` | e.g. https://radio.revvit.io |

## $0 pilot setup (Vercel Hobby + GitHub Actions + Vercel Blob)

1. **Repo:** push this code to GitHub. A public repo gets unlimited free Actions minutes; a private one gets about 2,000 a month, which covers the 3-hour schedule.
2. **Vercel:** import the repo, set **Root Directory = `web`**, deploy (Hobby plan).
3. **Blob store:** in the Vercel project, Storage → Create → Blob (public), connect it to the project. Copy its `BLOB_READ_WRITE_TOKEN`.
4. **GitHub secret:** repo Settings → Secrets → Actions → add `BLOB_READ_WRITE_TOKEN`.
5. **First run:** Actions → Bulletins → Run workflow. The log ends with the index URL.
6. **Vercel env:** add `BLOB_INDEX_URL` = that URL, redeploy once. From then on the site picks up each new bulletin within 5 minutes, no redeploys.

Free-tier headroom on this schedule (every 3 hours, 3 stations): ~960 of 2,000 Blob uploads, ~12 MB stored of 1 GB, 10 GB of listening a month (~2,500 plays of a 4-minute bulletin). Hobby blocks Blob for 30 days if a limit is passed, so don't go hourly on Hobby without moving audio to Cloudflare R2.

## Next steps
- Move audio to Cloudflare R2 and sign links for members.
- Member sign-in and paywall on full bulletins (free 2-minute headlines stay open).
- Full 60-minute hour clock (see `web/public/brand/hour-clock.png`).
