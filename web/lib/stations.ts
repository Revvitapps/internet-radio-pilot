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
  segments: Segment[];
};
export type Station = (typeof config.stations)[number];

export const stations: Station[] = config.stations;
export const sponsors: string[] = config.sponsors;

export function getStation(id: string): Station | undefined {
  return stations.find((s) => s.id === id);
}

const pub = (...p: string[]) => path.join(process.cwd(), "public", ...p);

export function getBulletin(id: string): Bulletin | null {
  try {
    return JSON.parse(fs.readFileSync(pub("stations", id, "latest.json"), "utf8"));
  } catch {
    return null;
  }
}

export function hasAudio(id: string): boolean {
  return fs.existsSync(pub("stations", id, "latest.mp3"));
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
