import Link from "next/link";
import { GAME_CATALOG } from "@/lib/catalog";

export default function HomePage() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-12 sm:px-6">
      <section className="mb-12 rounded-3xl border border-slate-800 bg-gradient-to-br from-slate-900 via-slate-900 to-indigo-950/60 p-8 sm:p-12 shadow-2xl">
        <div className="max-w-2xl">
          <span className="inline-block rounded-full border border-cyan-500/30 bg-cyan-500/10 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-cyan-300">
            7 Playable Games · Instant Play
          </span>
          <h1 className="mt-4 text-4xl font-extrabold tracking-tight text-white sm:text-5xl">
            Welcome to Games Centre
          </h1>
          <p className="mt-4 text-base leading-relaxed text-slate-300">
            A modern web gaming platform powered by a unified Python FastAPI modular monolith.
            Every classic game runs its original Python algorithms in an isolated session — no
            login required.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link
              href="/games/ships-battlefield"
              className="rounded-xl bg-cyan-500 px-5 py-2.5 text-sm font-semibold text-slate-950 hover:bg-cyan-400 transition-colors"
            >
              Play Ships Battlefield
            </Link>
            <Link
              href="/games/connect-four"
              className="rounded-xl border border-slate-700 bg-slate-800/80 px-5 py-2.5 text-sm font-semibold text-white hover:bg-slate-700 transition-colors"
            >
              Challenge Connect Four AI
            </Link>
          </div>
        </div>
      </section>

      <section aria-labelledby="games-heading">
        <div className="mb-6 flex items-baseline justify-between">
          <h2 id="games-heading" className="text-2xl font-bold text-white">
            All Games
          </h2>
          <span className="text-xs text-slate-400">Select a game to start immediately</span>
        </div>

        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {GAME_CATALOG.map((game) => (
            <article
              key={game.slug}
              className={`group flex flex-col justify-between rounded-2xl border bg-gradient-to-br p-6 transition-all hover:-translate-y-0.5 hover:shadow-lg ${game.accent}`}
            >
              <div>
                <div className="flex items-center justify-between gap-2">
                  <span className="rounded-md bg-slate-950/60 px-2.5 py-1 text-xs font-medium text-slate-200">
                    {game.badge}
                  </span>
                  <span className="text-xs text-slate-400">{game.tagline}</span>
                </div>
                <h3 className="mt-4 text-xl font-bold text-white">{game.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-300">
                  {game.description}
                </p>
              </div>
              <div className="mt-6">
                <Link
                  href={`/games/${game.slug}`}
                  className="inline-flex w-full items-center justify-center rounded-xl bg-slate-950/80 px-4 py-2.5 text-sm font-semibold text-white hover:bg-slate-900 transition-colors"
                >
                  Play {game.title} →
                </Link>
              </div>
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}
