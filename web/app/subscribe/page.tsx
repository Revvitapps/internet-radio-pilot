import SubscribeButtons from "./buttons";

export const dynamic = "force-dynamic";

export default function Subscribe() {
  const ready = Boolean(process.env.STRIPE_SECRET_KEY && process.env.STRIPE_PRICE_MONTHLY);
  return (
    <>
      <section className="hero">
        <div className="eyebrow">Membership</div>
        <h1>
          Every Station. <span className="glow">$1.99</span>.
        </h1>
        <p className="lead">
          Full hourly bulletins on every station, the archive, and a private podcast feed for your phone. Cancel any time.
        </p>
      </section>
      <div className="grid">
        <div className="card">
          <div className="eyebrow">Monthly</div>
          <div className="price">$1.99 <small>/ month</small></div>
        </div>
        <div className="card">
          <div className="eyebrow">Yearly</div>
          <div className="price">$19.99 <small>/ year</small></div>
          <div className="meta">Two months free</div>
        </div>
      </div>
      <section>
        <SubscribeButtons ready={ready} />
        {!ready && <p className="note">Test site: payments switch on once the Stripe keys are added.</p>}
      </section>
    </>
  );
}
