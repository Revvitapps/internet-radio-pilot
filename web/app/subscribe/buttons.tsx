"use client";
import { useState } from "react";

export default function SubscribeButtons({ ready }: { ready: boolean }) {
  const [busy, setBusy] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);
  async function go(plan: "monthly" | "yearly") {
    setBusy(plan);
    setErr(null);
    const res = await fetch(`/api/checkout?plan=${plan}`, { method: "POST" });
    const body = await res.json().catch(() => ({}));
    if (body.url) window.location.href = body.url;
    else {
      setErr(body.error ?? "Checkout is not available yet.");
      setBusy(null);
    }
  }
  return (
    <div className="row">
      <button className="btn primary" disabled={!ready || !!busy} onClick={() => go("monthly")}>
        {busy === "monthly" ? "Opening…" : "Join for $1.99 a month"}
      </button>
      <button className="btn secondary" disabled={!ready || !!busy} onClick={() => go("yearly")}>
        {busy === "yearly" ? "Opening…" : "Join for $19.99 a year"}
      </button>
      {err && <p className="note">{err}</p>}
    </div>
  );
}
