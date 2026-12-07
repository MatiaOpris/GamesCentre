"use client";

import Link from "next/link";
import { ReactNode } from "react";

interface GameShellProps {
  title: string;
  subtitle: string;
  statusMessage?: string | null;
  error?: string | null;
  loading?: boolean;
  onRestart?: () => void;
  extraControls?: ReactNode;
  children: ReactNode;
}

export function GameShell({
  title,
  subtitle,
  statusMessage,
  error,
  loading,
  onRestart,
  extraControls,
  children,
}: GameShellProps) {
  return (
    <div className="mx-auto w-full max-w-5xl px-4 py-8 sm:px-6">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <Link
            href="/"
            className="mb-2 inline-flex items-center gap-1 text-xs font-medium text-cyan-400 hover:text-cyan-300"
          >
            ← Back to Games Centre
          </Link>
          <h1 className="text-3xl font-bold tracking-tight text-white">{title}</h1>
          <p className="mt-1 text-sm text-slate-400">{subtitle}</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {extraControls}
          {onRestart && (
            <button
              type="button"
              onClick={onRestart}
              disabled={loading}
              className="rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-sm font-medium text-slate-100 hover:bg-slate-700 disabled:opacity-50 transition-colors cursor-pointer"
            >
              Restart Game
            </button>
          )}
        </div>
      </div>

      {error && (
        <div
          role="alert"
          className="mb-4 rounded-xl border border-rose-500/40 bg-rose-950/60 px-4 py-3 text-sm text-rose-200"
        >
          {error}
        </div>
      )}

      {statusMessage && !error && (
        <div
          aria-live="polite"
          className="mb-4 rounded-xl border border-slate-700/80 bg-slate-900/90 px-4 py-2.5 text-sm text-slate-200"
        >
          {statusMessage}
        </div>
      )}

      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4 sm:p-6 shadow-xl">
        {children}
      </div>
    </div>
  );
}
