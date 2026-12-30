import "./globals.css";
import Link from "next/link";
import type { Metadata, Viewport } from "next";

export const metadata: Metadata = {
  title: "Revvit Radio · News from home, every hour",
  description: "Hourly news bulletins from home for immigrant families in the US, in your language. Free to listen.",
};
export const viewport: Viewport = { themeColor: "#0A0C0D" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
        <link
          rel="stylesheet"
          href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Saira:wght@600;700&display=swap"
        />
      </head>
      <body>
        <div className="wrap">
          <header className="site">
            <Link href="/" className="brand">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src="/brand/revvit-r-neon.png" alt="Revvit" />
              <span>Radio</span>
            </Link>
            <nav>
              <Link href="/#stations">Stations</Link>
              <Link href="/#hour">The hour</Link>
              <Link href="/#stations" className="btn primary" style={{ height: 40 }}>Listen free</Link>
            </nav>
          </header>
        </div>
        <div className="edge" />
        <main className="wrap">{children}</main>
        <footer className="wrap">
          Revvit Radio · News summarized from the outlets credited on each station page, plus US government sources.
          <br />Questions: hello@revvit.io
        </footer>
      </body>
    </html>
  );
}
