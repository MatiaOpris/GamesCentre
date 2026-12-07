import Link from "next/link";
import { GAME_CATALOG } from "@/lib/catalog";

export function Navbar() {
  return (
    <header className="sticky top-0 z-30 border-b border-slate-800/80 bg-slate-950/85 backdrop-blur-md">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
        <Link
          href="/"
          className="flex items-center gap-2.5 text-lg font-bold tracking-tight text-white hover:text-cyan-300 transition-colors"
        >
          <span className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-cyan-400 to-indigo-600 text-sm font-black text-slate-950 shadow-sm">
            GC
          </span>
          <span>Games Centre</span>
        </Link>
        <nav aria-label="Games navigation" className="hidden md:flex items-center gap-1">
          {GAME_CATALOG.map((game) => (
            <Link
              key={game.slug}
              href={`/games/${game.slug}`}
              className="rounded-md px-2.5 py-1.5 text-xs font-medium text-slate-300 hover:bg-slate-800 hover:text-white transition-colors"
            >
              {game.title}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
