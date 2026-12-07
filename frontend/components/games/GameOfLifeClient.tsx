"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { GameShell } from "@/components/GameShell";
import { ApiError, apiRequest } from "@/lib/api";
import { GameOfLifeState } from "@/types/games";

export function GameOfLifeClient() {
  const [state, setState] = useState<GameOfLifeState | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);
  const [gensPerSec, setGensPerSec] = useState(6);
  const [cellPx, setCellPx] = useState(16);
  const [activePreset, setActivePreset] = useState<string>("101");

  const runningRef = useRef(false);
  const speedRef = useRef(6);
  const sessionIdRef = useRef<string | null>(null);
  const busyRef = useRef(false);

  useEffect(() => {
    runningRef.current = running;
  }, [running]);

  useEffect(() => {
    speedRef.current = gensPerSec;
  }, [gensPerSec]);

  useEffect(() => {
    sessionIdRef.current = state?.session_id ?? null;
  }, [state?.session_id]);

  const startGame = useCallback(async () => {
    setLoading(true);
    setError(null);
    setRunning(false);
    try {
      const data = await apiRequest<GameOfLifeState>("/api/games/game-of-life/", {
        method: "POST",
      });
      setState(data);
      setActivePreset("101");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to start Game of Life");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    apiRequest<GameOfLifeState>("/api/games/game-of-life/", { method: "POST" })
      .then((data) => {
        if (active) setState(data);
      })
      .catch((err) => {
        if (active) setError(err instanceof ApiError ? err.message : "Failed to start Game of Life");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const toggleCell = async (x: number, y: number) => {
    if (!state) return;
    setError(null);
    try {
      const data = await apiRequest<GameOfLifeState>(
        `/api/games/game-of-life/${state.session_id}/toggle`,
        { method: "POST", body: JSON.stringify({ x, y }) }
      );
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to toggle cell");
    }
  };

  const tick = useCallback(async (generations = 1) => {
    const sid = sessionIdRef.current;
    if (!sid || busyRef.current) return;
    busyRef.current = true;
    setError(null);
    try {
      const data = await apiRequest<GameOfLifeState>(
        `/api/games/game-of-life/${sid}/tick`,
        { method: "POST", body: JSON.stringify({ generations }) }
      );
      setState(data);
    } catch (err) {
      setRunning(false);
      setError(err instanceof ApiError ? err.message : "Failed to advance generation");
    } finally {
      busyRef.current = false;
    }
  }, []);

  // Drift-compensated simulation loop controlled by the speed bar
  useEffect(() => {
    if (!running || !state?.session_id) return;
    let cancelled = false;
    let timeoutId: ReturnType<typeof setTimeout>;

    const scheduleNext = (waitMs: number) => {
      timeoutId = setTimeout(async () => {
        if (cancelled || !runningRef.current) return;
        const startedAt = performance.now();
        await tick(1);
        if (!cancelled && runningRef.current) {
          const targetDelay = Math.round(1000 / speedRef.current);
          const elapsed = performance.now() - startedAt;
          scheduleNext(Math.max(0, targetDelay - elapsed));
        }
      }, waitMs);
    };

    scheduleNext(Math.round(1000 / speedRef.current));
    return () => {
      cancelled = true;
      clearTimeout(timeoutId);
    };
  }, [running, state?.session_id, tick]);

  const loadPreset = async (presetId: string) => {
    if (!state) return;
    setRunning(false);
    setError(null);
    try {
      const data = await apiRequest<GameOfLifeState>(
        `/api/games/game-of-life/${state.session_id}/preset`,
        { method: "POST", body: JSON.stringify({ preset: presetId }) }
      );
      setState(data);
      setActivePreset(presetId);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load preset");
    }
  };

  const saveBoard = async () => {
    if (!state) return;
    setError(null);
    try {
      const data = await apiRequest<GameOfLifeState>(
        `/api/games/game-of-life/${state.session_id}/save`,
        { method: "POST" }
      );
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to save board");
    }
  };

  const loadBoard = async () => {
    if (!state) return;
    setRunning(false);
    setError(null);
    try {
      const data = await apiRequest<GameOfLifeState>(
        `/api/games/game-of-life/${state.session_id}/load`,
        { method: "POST" }
      );
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load board");
    }
  };

  const restartGame = async () => {
    if (!state) return startGame();
    setRunning(false);
    setError(null);
    try {
      const data = await apiRequest<GameOfLifeState>(
        `/api/games/game-of-life/${state.session_id}/restart`,
        { method: "POST" }
      );
      setState(data);
      setActivePreset("");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to clear board");
    }
  };

  return (
    <GameShell
      title="Game of Life"
      subtitle="Conway's cellular automaton. Load a classic Lexicon shape, zoom in/out, adjust the speed bar, and press Start."
      statusMessage={state?.message}
      error={error}
      loading={loading}
      onRestart={restartGame}
      extraControls={
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setRunning((r) => !r)}
            disabled={!state}
            className={`rounded-lg px-4 py-2 text-sm font-semibold transition-colors cursor-pointer ${
              running
                ? "bg-amber-400 text-slate-950 hover:bg-amber-300"
                : "bg-cyan-500 text-slate-950 hover:bg-cyan-400"
            }`}
          >
            {running ? "Pause" : "Start"}
          </button>
          <button
            type="button"
            onClick={() => tick(1)}
            disabled={!state || running}
            className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-sm font-medium text-white hover:bg-slate-700 disabled:opacity-40 cursor-pointer"
          >
            Step +1
          </button>
        </div>
      }
    >
      {!state ? (
        <div className="py-12 text-center text-slate-400">Loading grid...</div>
      ) : (
        <div className="space-y-6">
          {/* Top Controls: Presets, Speed Bar, Zoom, Stats */}
          <div className="grid gap-4 lg:grid-cols-3">
            {/* Speed & Zoom Bar */}
            <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-4 space-y-3">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-slate-200">Evolution Speed</span>
                <span className="font-mono text-cyan-400">{gensPerSec} gen/s</span>
              </div>
              <input
                type="range"
                aria-label="Evolution speed"
                min={1}
                max={20}
                value={gensPerSec}
                onChange={(e) => setGensPerSec(Number(e.target.value))}
                className="w-full accent-cyan-400 cursor-pointer"
              />
              <div className="flex items-center justify-between pt-1">
                <span className="text-xs font-semibold text-slate-200">Zoom</span>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    aria-label="Zoom out"
                    onClick={() => setCellPx((p) => Math.max(10, p - 2))}
                    className="rounded-md border border-slate-700 bg-slate-900 px-2.5 py-1 text-xs font-bold hover:bg-slate-800 cursor-pointer"
                  >
                    −
                  </button>
                  <span className="w-12 text-center font-mono text-xs text-slate-300">
                    {Math.round((cellPx / 16) * 100)}%
                  </span>
                  <button
                    type="button"
                    aria-label="Zoom in"
                    onClick={() => setCellPx((p) => Math.min(30, p + 2))}
                    className="rounded-md border border-slate-700 bg-slate-900 px-2.5 py-1 text-xs font-bold hover:bg-slate-800 cursor-pointer"
                  >
                    +
                  </button>
                </div>
              </div>
            </div>

            {/* Hardcoded Lexicon Presets */}
            <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-4 space-y-2 lg:col-span-2">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-slate-200">Hardcoded Shapes (Lexicon Presets)</span>
                <span className="text-slate-400">
                  Gen <strong className="text-cyan-400">{state.generation}</strong> · Alive{" "}
                  <strong className="text-white">{state.alive_count}</strong>
                </span>
              </div>
              <div className="flex flex-wrap gap-2 pt-1">
                {(state.presets ?? []).map((p) => (
                  <button
                    key={p.id}
                    type="button"
                    title={p.description}
                    onClick={() => loadPreset(p.id)}
                    className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors cursor-pointer ${
                      activePreset === p.id
                        ? "bg-cyan-500 text-slate-950"
                        : "border border-slate-700 bg-slate-900 text-slate-200 hover:bg-slate-800"
                    }`}
                  >
                    {p.label}
                  </button>
                ))}
                <button
                  type="button"
                  onClick={saveBoard}
                  className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-semibold text-slate-300 hover:bg-slate-800 cursor-pointer"
                >
                  Save Board
                </button>
                <button
                  type="button"
                  onClick={loadBoard}
                  className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-semibold text-slate-300 hover:bg-slate-800 cursor-pointer"
                >
                  Load Saved
                </button>
              </div>
            </div>
          </div>

          {/* Zoomable Board Viewport */}
          <div className="overflow-auto rounded-xl border border-slate-800 bg-slate-950 p-3 flex justify-center">
            <div
              className="grid gap-px bg-slate-800/80 p-px rounded"
              style={{
                gridTemplateColumns: `repeat(${state.cols}, ${cellPx}px)`,
              }}
              role="grid"
              aria-label="Game of Life grid"
            >
              {state.board.map((row, r) =>
                row.map((cell, c) => {
                  const alive = cell === "X";
                  return (
                    <button
                      key={`${r}-${c}`}
                      type="button"
                      onClick={() => toggleCell(r, c)}
                      aria-label={`Cell ${r},${c} ${alive ? "alive" : "dead"}`}
                      style={{ width: cellPx, height: cellPx }}
                      className={`transition-colors cursor-pointer ${
                        alive
                          ? "bg-amber-300 shadow-[0_0_6px_rgba(252,211,77,0.45)]"
                          : "bg-slate-900 hover:bg-slate-800"
                      }`}
                    />
                  );
                })
              )}
            </div>
          </div>

          {/* How It Works & Algorithm Description */}
          <section className="grid gap-4 md:grid-cols-2 rounded-xl border border-slate-800 bg-slate-950/60 p-4 text-xs leading-relaxed text-slate-300">
            <div>
              <h2 className="mb-1.5 text-sm font-bold text-white">How the Game Works</h2>
              <p>
                Conway&apos;s Game of Life is a zero-player cellular automaton. Each cell is either{" "}
                <strong className="text-amber-300">alive</strong> or{" "}
                <strong className="text-slate-400">dead</strong> and evolves automatically based on
                its 8 surrounding neighbors:
              </p>
              <ul className="mt-2 list-disc space-y-1 pl-4 text-slate-400">
                <li><strong>Underpopulation:</strong> Live cell with &lt; 2 neighbors dies.</li>
                <li><strong>Survival:</strong> Live cell with 2 or 3 neighbors stays alive.</li>
                <li><strong>Overpopulation:</strong> Live cell with &gt; 3 neighbors dies.</li>
                <li><strong>Reproduction:</strong> Dead cell with exactly 3 neighbors becomes alive.</li>
              </ul>
            </div>
            <div>
              <h2 className="mb-1.5 text-sm font-bold text-white">What the Python Algorithm Does</h2>
              <p className="text-slate-400">
                On each tick, Python&apos;s <code className="text-cyan-300">tick_generations</code>{" "}
                scans every cell on the {state.rows}×{state.cols} grid, counts its live neighbors in
                the 3×3 Moore neighborhood (clamped safely at the borders), and writes the next
                state into a separate <code className="text-cyan-300">back_up_board</code> copy so
                all cells update simultaneously before advancing the generation counter.
              </p>
            </div>
          </section>
        </div>
      )}
    </GameShell>
  );
}
