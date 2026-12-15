import Link from "next/link";
import { notFound } from "next/navigation";
import { getStation, getBulletin, hasAudio, fmtTime } from "@/lib/stations";

export const dynamic = "force-dynamic";

export default async function StationPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const s = getStation(id);
  if (!s) notFound();
  const b = getBulletin(id);
  const live = hasAudio(id);

  return (
    <>
      <section className="hero" style={{ paddingBottom: 24 }}>
        <div className="eyebrow">{s.region}</div>
        <h1>{s.name}.</h1>
      </section>

      <div className="player">
        {live ? (
          <>
            <audio controls preload="none" src={`/stations/${id}/latest.mp3`} />
            <div className="note">
              {b && `Latest bulletin, ${fmtTime(b.generated_at, s.lang)}`}
              {b?.duration_sec ? ` · ${Math.round(b.duration_sec / 60)} min` : ""}
            </div>
          </>
        ) : (
          <div className="note">The first bulletin for this station is being produced. Check back at the top of the hour.</div>
        )}
        <div className="row">
          <Link href="/subscribe" className="btn secondary">Get every station for $1.99 a month</Link>
        </div>
      </div>

      <section>
        <div className="eyebrow">In this bulletin, with sources</div>
        {b ? (
          b.segments.map((seg) => (
            <div className="seg" key={seg.block}>
              <div className="block">{seg.block} · {seg.title}</div>
              <p>{seg.text}</p>
              {seg.credits.length > 0 && (
                <ul>
                  {seg.credits.map((c) => (
                    <li key={c.link + c.title}>
                      {c.source}: <a href={c.link} target="_blank" rel="noopener">{c.title}</a>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          ))
        ) : (
          <p className="note">No bulletin yet.</p>
        )}
      </section>
    </>
  );
}
