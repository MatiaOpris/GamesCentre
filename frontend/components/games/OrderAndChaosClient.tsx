"use client";

import { useCallback, useEffect, useState } from "react";
import { GameShell } from "@/components/GameShell";
import { ApiError, apiRequest } from "@/lib/api";
import { OrderAndChaosState } from "@/types/games";

const DIFFICULTIES = [
  { id: 1, label: "Easy" },
  { id: 2, label: "Medium" },
  { id: 3, label: "Hard" },
  { id: 4, label: "Godlike" },
];

export function OrderAndChaosClient() {
  const [state, setState] = useState<OrderAndChaosState | null>(null);
  const [difficulty, setDifficulty] = useState<number>(2);
  const [selectedChar, setSelectedChar] = useState<"X" | "O">("X");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const startGame = useCallback(async (diff = 2) => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiRequest<OrderAndChaosState>("/api/games/order-and-chaos/", {
        method: "POST",
        body: JSON.stringify({ difficulty: diff }),
      });
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to start Order and Chaos");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    apiRequest<OrderAndChaosState>("/api/games/order-and-chaos/", {
      method: "POST",
      body: JSON.stringify({ difficulty: 2 }),
    })
      .then((data) => {
        if (active) setState(data);
      })
      .catch((err) => {
        if (active) setError(err instanceof ApiError ? err.message : "Failed to start Order and Chaos");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const makeMove = async (x: number, y: number) => {
    if (!state || state.status !== "playing") return;
    setError(null);
    try {
      const data = await apiRequest<OrderAndChaosState>(
        `/api/games/order-and-chaos/${state.session_id}/move`,
        {
          method: "POST",
          body: JSON.stringify({ x, y, char: selectedChar }),
        }
      );
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Invalid move");
    }
  };

  const saveBoard = async () => {
    if (!state) return;
    setError(null);
    try {
      const data = await apiRequest<OrderAndChaosState>(
        `/api/games/order-and-chaos/${state.session_id}/save`,
        { method: "POST" }
      );
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to save");
    }
  };

  const loadBoard = async (index: number) => {
    if (!state) return;
    setError(null);
    try {
      const data = await apiRequest<OrderAndChaosState>(
        `/api/games/order-and-chaos/${state.session_id}/load`,
        { method: "POST", body: JSON.stringify({ index }) }
      );
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load board");
    }
  };

  const restartGame = async (newDiff = difficulty) => {
    if (!state) return startGame(newDiff);
    setError(null);
    try {
      const data = await apiRequest<OrderAndChaosState>(
        `/api/games/order-and-chaos/${state.session_id}/restart`,
        { method: "POST", body: JSON.stringify({ difficulty: newDiff }) }
      );
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to restart");
    }
  };

  return (
    <GameShell
      title="Order & Chaos"
      subtitle="You are Order: align 5 identical X or O pieces in a row on the 6×6 board before Chaos blocks you."
      statusMessage={state?.message}
      error={error}
      loading={loading}
      onRestart={() => restartGame(difficulty)}
      extraControls={
        <select
          aria-label="Difficulty"
          value={difficulty}
          onChange={(e) => {
            const next = Number(e.target.value);
            setDifficulty(next);
            restartGame(next);
          }}
          className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-sm text-white"
        >
          {DIFFICULTIES.map((d) => (
            <option key={d.id} value={d.id}>
              {d.label}
            </option>
          ))}
        </select>
      }
    >
      {!state ? (
        <div className="py-12 text-center text-slate-400">Loading 6×6 board...</div>
      ) : (
        <div className="flex flex-col items-center gap-6 md:flex-row md:items-start md:justify-center">
          <div
            className="grid grid-cols-6 gap-2 rounded-xl border border-slate-700 bg-slate-950 p-3"
            role="grid"
            aria-label="Order and Chaos 6x6 board"
          >
            {state.board.map((row, r) =>
              row.map((cell, c) => (
                <button
                  key={`${r}-${c}`}
                  type="button"
                  disabled={state.status !== "playing" || cell !== ""}
                  onClick={() => makeMove(r, c)}
                  aria-label={`Row ${r + 1} Col ${c + 1} ${cell || "empty"}`}
                  className={`flex h-11 w-11 sm:h-12 sm:w-12 items-center justify-center rounded-lg border text-lg font-extrabold transition-colors ${
                    cell === "X"
                      ? "border-amber-500/40 bg-amber-500/20 text-amber-300"
                      : cell === "O"
                      ? "border-cyan-500/40 bg-cyan-500/20 text-cyan-300"
                      : "border-slate-800 bg-slate-900 hover:border-slate-600 cursor-pointer"
                  }`}
                >
                  {cell}
                </button>
              ))
            )}
          </div>

          <div className="flex w-full max-w-xs flex-col gap-4">
            <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-4">
              <div className="mb-2 text-xs font-medium text-slate-400">Choose Symbol</div>
              <div className="grid grid-cols-2 gap-2">
                {(["X", "O"] as const).map((sym) => (
                  <button
                    key={sym}
                    type="button"
                    onClick={() => setSelectedChar(sym)}
                    className={`rounded-lg py-2.5 text-base font-bold transition-colors cursor-pointer ${
                      selectedChar === sym
                        ? sym === "X"
                          ? "bg-amber-500 text-slate-950"
                          : "bg-cyan-500 text-slate-950"
                        : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                    }`}
                  >
                    {sym}
                  </button>
                ))}
              </div>
            </div>

            {state.status !== "playing" && (
              <div className="rounded-xl border border-emerald-500/40 bg-emerald-950/40 p-4 text-center">
                <div className="text-lg font-bold text-white">
                  {state.status === "order_wins" ? "Order Wins!" : "Chaos Wins!"}
                </div>
              </div>
            )}

            <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-4 space-y-2">
              <div className="text-xs font-medium text-slate-400">
                Saved Boards ({state.saved_boards_count})
              </div>
              <button
                type="button"
                onClick={saveBoard}
                className="w-full rounded-lg border border-slate-700 bg-slate-800 py-2 text-xs font-semibold hover:bg-slate-700 cursor-pointer"
              >
                Save Current Board
              </button>
              {state.saved_boards_count > 0 && (
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {Array.from({ length: Math.min(state.saved_boards_count, 6) }).map((_, idx) => (
                    <button
                      key={idx}
                      type="button"
                      onClick={() => loadBoard(idx)}
                      className="rounded-md bg-slate-900 border border-slate-700 px-2.5 py-1 text-xs hover:bg-slate-800 cursor-pointer"
                    >
                      Load #{idx + 1}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </GameShell>
  );
}
