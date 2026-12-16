// Uploads each station's latest MP3 and one combined index.json to Vercel Blob.
// 1 upload per station + 1 for the index, so the pilot stays inside Hobby's free uploads.
import fs from "node:fs";
import path from "node:path";
import { put } from "@vercel/blob";

const root = path.resolve(import.meta.dirname, "..");
const cfg = JSON.parse(fs.readFileSync(path.join(root, "data", "stations.json"), "utf8"));
const index = { updated_at: new Date().toISOString(), stations: {} };

for (const s of cfg.stations) {
  const dir = path.join(root, "public", "stations", s.id);
  const jsonPath = path.join(dir, "latest.json");
  const mp3Path = path.join(dir, "latest.mp3");
  if (!fs.existsSync(jsonPath)) continue;
  const bulletin = JSON.parse(fs.readFileSync(jsonPath, "utf8"));
  if (fs.existsSync(mp3Path)) {
    // One fixed file per station, overwritten each run, so storage never grows.
    const blob = await put(`radio/${s.id}/latest.mp3`, fs.readFileSync(mp3Path), {
      access: "public",
      contentType: "audio/mpeg",
      addRandomSuffix: false,
      allowOverwrite: true,
      cacheControlMaxAge: 60,
    });
    // The version tag makes browsers fetch the new bulletin instead of a cached one.
    bulletin.audio_url = `${blob.url}?v=${encodeURIComponent(bulletin.generated_at)}`;
  }
  index.stations[s.id] = bulletin;
  console.log(`${s.id}: ${bulletin.audio_url ?? "no audio"}`);
}

const idx = await put("radio/index.json", JSON.stringify(index), {
  access: "public",
  contentType: "application/json",
  addRandomSuffix: false,
  allowOverwrite: true,
  cacheControlMaxAge: 60,
});
console.log(`index: ${idx.url}`);
console.log("Set BLOB_INDEX_URL on the Vercel project to the index URL above (one time).");
