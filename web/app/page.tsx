import Link from "next/link";
import { stations, sponsors, getBulletins, fmtTime } from "@/lib/stations";

export const revalidate = 300;

export default async function Home() {
  const bulletins = await getBulletins();
  return (
    <>
      <section className="hero">
        <div className="eyebrow">Revvit Radio · Hourly news for immigrant families</div>
        <h1>
          News From Home. <span className="glow">Every Hour</span>.
        </h1>
        <p className="lead">
          A fresh bulletin every hour from your home country, plus the US immigration news that affects your family,
          read in your language.
        </p>
        <div className="row">
          <Link href="#stations" className="btn primary">Listen now</Link>
          <Link href="/subscribe" className="btn secondary">Subscribe for $1.99 a month</Link>
        </div>
      </section>

      <section id="stations">
        <div className="eyebrow">Stations</div>
        <h2 style={{ margin: "8px 0 20px" }}>Pick Your Station.</h2>
        <div className="grid">
          {stations.map((s) => {
            const b = bulletins[s.id];
            const live = Boolean(b?.audio_url);
            return (
              <Link key={s.id} href={`/station/${s.id}`} className="card">
                <div className="row" style={{ justifyContent: "space-between" }}>
                  <span className={`pill ${live ? "live" : ""}`}>{live ? "On air" : "Coming soon"}</span>
                  <span className="pill">{s.lang === "es" ? "Español" : "English"}</span>
                </div>
                <h3>{s.name}</h3>
                <div className="meta">{s.region}</div>
                <div className="meta">
                  {b ? `Updated ${fmtTime(b.generated_at, s.lang)}` : "First bulletin on the way"}
                </div>
              </Link>
            );
          })}
        </div>
      </section>

      <section id="hour" className="clock">
        <div className="eyebrow">The hour</div>
        <h2 style={{ margin: "8px 0 20px" }}>19 Blocks. 4 Short Ad Breaks.</h2>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src="/brand/hour-clock.png" alt="The Revvit Radio hour: 19 blocks with 60-second ad breaks at :20, :30, :40 and :50" />
      </section>

      <section>
        <div className="eyebrow">Founding sponsors</div>
        <p className="lead">Revvit Radio is presented by {sponsors.join(" and ")}.</p>
      </section>
    </>
  );
}
