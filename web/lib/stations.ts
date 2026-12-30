import fs from "node:fs";
import path from "node:path";
import config from "@/data/stations.json";

export type Credit = { source: string; title: string; link: string };
export type Segment = { block: string; title: string; text: string; credits: Credit[] };
export type Bulletin = {
  station: string;
  name: string;
  lang: string;
  generated_at: string;
  duration_sec?: number;
  audio_url?: string;
  segments: Segment[];
};
export type Station = (typeof config.stations)[number];

export const stations: Station[] = config.stations;
export const sponsors: string[] = config.sponsors;
export const sponsorLine: string = config.sponsor_line.en.short;

export function getStation(id: string): Station | undefined {
  return stations.find((s) => s.id === id);
}

// In production the bulletins live in Vercel Blob (BLOB_INDEX_URL points at radio/index.json).
// Locally, the pipeline writes them to public/stations/<id>/.
async function loadIndex(): Promise<Record<string, Bulletin>> {
  const url = process.env.BLOB_INDEX_URL;
  if (url) {
    try {
      const res = await fetch(url, { next: { revalidate: 300 } });
      if (res.ok) return (await res.json()).stations ?? {};
    } catch {
      /* fall through to local files */
    }
  }
  const out: Record<string, Bulletin> = {};
  for (const s of stations) {
    const dir = path.join(process.cwd(), "public", "stations", s.id);
    try {
      const b: Bulletin = JSON.parse(fs.readFileSync(path.join(dir, "latest.json"), "utf8"));
      if (fs.existsSync(path.join(dir, "latest.mp3"))) b.audio_url = `/stations/${s.id}/latest.mp3`;
      out[s.id] = b;
    } catch {
      /* no bulletin yet */
    }
  }
  return out;
}

export async function getBulletins() {
  return loadIndex();
}

export async function getBulletin(id: string): Promise<Bulletin | null> {
  return (await loadIndex())[id] ?? null;
}

export function fmtTime(iso: string, lang: string) {
  return new Date(iso).toLocaleString(lang === "es" ? "es-MX" : "en-US", {
    timeZone: "America/Chicago",
    hour: "numeric",
    minute: "2-digit",
    month: "short",
    day: "numeric",
  });
}
