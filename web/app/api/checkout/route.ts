import { NextRequest, NextResponse } from "next/server";

// Creates a Stripe Checkout session for the $1.99/month or $19.99/year plan.
// Needs STRIPE_SECRET_KEY, STRIPE_PRICE_MONTHLY, STRIPE_PRICE_YEARLY and SITE_URL.
export async function POST(req: NextRequest) {
  const key = process.env.STRIPE_SECRET_KEY;
  const plan = req.nextUrl.searchParams.get("plan") === "yearly" ? "yearly" : "monthly";
  const price = plan === "yearly" ? process.env.STRIPE_PRICE_YEARLY : process.env.STRIPE_PRICE_MONTHLY;
  if (!key || !price) {
    return NextResponse.json({ error: "Payments are not switched on yet." }, { status: 503 });
  }
  const site = process.env.SITE_URL ?? req.nextUrl.origin;
  const body = new URLSearchParams({
    mode: "subscription",
    "line_items[0][price]": price,
    "line_items[0][quantity]": "1",
    success_url: `${site}/?joined=1`,
    cancel_url: `${site}/subscribe`,
    allow_promotion_codes: "true",
  });
  const res = await fetch("https://api.stripe.com/v1/checkout/sessions", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/x-www-form-urlencoded" },
    body,
  });
  const data = await res.json();
  if (!res.ok) return NextResponse.json({ error: data?.error?.message ?? "Stripe error" }, { status: 502 });
  return NextResponse.json({ url: data.url });
}
