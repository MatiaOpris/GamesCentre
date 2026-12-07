"use client";

import { useCallback, useEffect, useState } from "react";
import { GameShell } from "@/components/GameShell";
import { ApiError, apiRequest } from "@/lib/api";
import { GameOfLifeState } from "@/types/games";

export function GameOfLifeClient() {
  const [state, setState] = useState<GameOfLifeState | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);

  const startGame = useCallback(async () => {
    setLoading(true);
    setError(null);
    setRunning(false);
    try {
      const data = await apiRequest<GameOfLifeState>("/api/games/game-of-life/", {
        method: "POST",
      });
      setState(data);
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

  const tick = useCallback(
    async (generations = 1) => {
      if (!state) return;
      setError(null);
      try {
        const data = await apiRequest<GameOfLifeState>(
          `/api/games/game-of-life/${state.session_id}/tick`,
          { method: "POST", body: JSON.stringify({ generations }) }
        );
        setState(data);
      } catch (err) {
        setRunning(false);
        setError(err instanceof ApiError ? err.message : "Failed to advance generation");
      }
    },
    [state]
  );

  useEffect(() => {
    if (!running || !state) return;
    const timer = setInterval(() => {
      tick(1);
    }, 500);
    return () => clearInterval(timer);
  }, [running, state, tick]);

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
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to clear board");
    }
  };

  return (
    <GameShell
      title="Game of Life"
      subtitle="Conway's cellular automaton on an 8×8 grid. Click cells to toggle, then step or run."
      statusMessage={state?.message}
      error={error}
      loading={loading}
      onRestart={restartGame}
      extraControls={
        <button
          type="button"
          onClick={() => setRunning((r) => !r)}
          disabled={!state}
          className={`rounded-lg px-4 py-2 text-sm font-medium transition-colors cursor-pointer ${
            running
              ? "bg-amber-500 text-slate-950 hover:bg-amber-400"
              : "bg-cyan-500 text-slate-950 hover:bg-cyan-400"
          }`}
        >
          {running ? "Pause" : "Start"}
        </button>
      }
    >
      {!state ? (
        <div className="py-12 text-center text-slate-400">Loading grid...</div>
      ) : (
        <div className="flex flex-col items-center gap-6 md:flex-row md:items-start md:justify-center">
          <div
            className="grid grid-cols-8 gap-1.5 rounded-xl border border-slate-700 bg-slate-950 p-3"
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
                    className={`h-8 w-8 sm:h-10 sm:w-10 rounded-md border transition-all cursor-pointer ${
                      alive
                        ? "bg-cyan-400 border-cyan-300 shadow-sm shadow-cyan-500/40"
                        : "bg-slate-900 border-slate-800 hover:border-slate-600"
                    }`}
                  />
                );
              })
            )}
          </div>

          <div className="flex w-full max-w-xs flex-col gap-3">
            <div className="grid grid-cols-2 gap-3">
              <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-3">
                <div className="text-xs text-slate-400">Generation</div>
                <div className="text-2xl font-bold text-cyan-400">{state.generation}</div>
              </div>
              <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-3">
                <div className="text-xs text-slate-400">Alive Cells</div>
                <div className="text-2xl font-bold text-white">{state.alive_count}</div>
              </div>
            </div>

            <button
              type="button"
              onClick={() => tick(1)}
              className="rounded-xl bg-slate-800 px-4 py-2.5 text-sm font-semibold hover:bg-slate-700 cursor-pointer"
            >
              Step +1 Generation
            </button>
            <button
              type="button"
              onClick={() => tick(5)}
              className="rounded-xl bg-slate-800 px-4 py-2.5 text-sm font-semibold hover:bg-slate-700 cursor-pointer"
            >
              Step +5 Generations
            </button>
            <div className="grid grid-cols-2 gap-2 pt-2">
              <button
                type="button"
                onClick={saveBoard}
                className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-xs font-semibold hover:bg-slate-800 cursor-pointer"
              >
                Save Board
              </button>
              <button
                type="button"
                onClick={loadBoard}
                className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-xs font-semibold hover:bg-slate-800 cursor-pointer"
              >
                Load Saved
              </button>
            </div>
          </div>
        </div>
      )}
    </GameShell>
  );
}
