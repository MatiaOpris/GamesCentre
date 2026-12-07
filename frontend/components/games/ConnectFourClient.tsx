"use client";

import { CSSProperties, useCallback, useEffect, useRef, useState } from "react";
import { GameShell } from "@/components/GameShell";
import { ApiError, apiRequest } from "@/lib/api";
import { ConnectFourState } from "@/types/games";

const DIFFICULTIES = [
  { id: 1, label: "Easy" },
  { id: 2, label: "Medium" },
  { id: 3, label: "Hard" },
  { id: 4, label: "Godlike (Minimax)" },
];

export function ConnectFourClient() {
  const [state, setState] = useState<ConnectFourState | null>(null);
  const [difficulty, setDifficulty] = useState<number>(2);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [droppedCells, setDroppedCells] = useState<Record<string, string>>({});
  const prevBoardRef = useRef<string[][] | null>(null);

  const updateBoardWithDrop = useCallback((nextState: ConnectFourState) => {
    const prev = prevBoardRef.current;
    const newlyDropped: Record<string, string> = {};
    if (prev) {
      for (let r = 0; r < nextState.board.length; r++) {
        for (let c = 0; c < nextState.board[r].length; c++) {
          if (prev[r]?.[c] === "0" && nextState.board[r][c] !== "0") {
            newlyDropped[`${r}-${c}`] = nextState.board[r][c];
          }
        }
      }
    }
    prevBoardRef.current = nextState.board.map((row) => [...row]);
    setDroppedCells(newlyDropped);
    setState(nextState);
  }, []);

  const startGame = useCallback(async (diff: number) => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiRequest<ConnectFourState>("/api/games/connect-four/", {
        method: "POST",
        body: JSON.stringify({ difficulty: diff }),
      });
      prevBoardRef.current = null;
      updateBoardWithDrop(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to start Connect Four");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    apiRequest<ConnectFourState>("/api/games/connect-four/", {
      method: "POST",
      body: JSON.stringify({ difficulty: 2 }),
    })
      .then((data) => {
        if (active) updateBoardWithDrop(data);
      })
      .catch((err) => {
        if (active) setError(err instanceof ApiError ? err.message : "Failed to start Connect Four");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const dropPiece = async (col: number) => {
    if (!state || state.game_over || loading) return;
    setLoading(true);
    setError(null);
    try {
      const data = await apiRequest<ConnectFourState>(
        `/api/games/connect-four/${state.session_id}/move`,
        {
          method: "POST",
          body: JSON.stringify({ column: col }),
        }
      );
      updateBoardWithDrop(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Invalid column");
    } finally {
      setLoading(false);
    }
  };

  const restartGame = async (newDiff = difficulty) => {
    if (!state) return startGame(newDiff);
    setLoading(true);
    setError(null);
    try {
      const data = await apiRequest<ConnectFourState>(
        `/api/games/connect-four/${state.session_id}/restart`,
        {
          method: "POST",
          body: JSON.stringify({ difficulty: newDiff }),
        }
      );
      prevBoardRef.current = null;
      updateBoardWithDrop(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to restart");
    } finally {
      setLoading(false);
    }
  };

  return (
    <GameShell
      title="Connect Four"
      subtitle="Human (Red) vs Computer (Yellow). Select a Python AI difficulty and drop discs into columns A–G."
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
        <div className="py-12 text-center text-slate-400">Loading Connect Four...</div>
      ) : (
        <div className="flex flex-col items-center gap-5">
          <div className="flex flex-wrap items-center justify-center gap-4 text-xs">
            <span className="flex items-center gap-1.5 text-slate-300">
              <span className="h-3.5 w-3.5 rounded-full bg-rose-500 inline-block" /> You
            </span>
            <span className="flex items-center gap-1.5 text-slate-300">
              <span className="h-3.5 w-3.5 rounded-full bg-amber-400 inline-block" /> Computer ({state.difficulty_label})
            </span>
          </div>

          <div className="rounded-2xl border border-blue-800/70 bg-blue-950/60 p-3 sm:p-4 shadow-inner">
            <div className="mb-2 grid grid-cols-7 gap-2">
              {["A", "B", "C", "D", "E", "F", "G"].map((label, idx) => (
                <button
                  key={label}
                  type="button"
                  disabled={state.game_over || loading}
                  onClick={() => dropPiece(idx + 1)}
                  aria-label={`Drop in column ${label}`}
                  className="rounded-lg bg-blue-900/70 py-1.5 text-xs font-bold text-blue-200 hover:bg-blue-700 disabled:opacity-40 cursor-pointer transition-colors"
                >
                  {label} ↓
                </button>
              ))}
            </div>

            <div className="grid grid-cols-7 gap-2 overflow-hidden" role="grid" aria-label="Connect Four board">
              {state.board.map((row, r) =>
                row.map((cell, c) => {
                  const droppedPlayer = droppedCells[`${r}-${c}`];
                  const isWinningCell = state.winning_cells?.some(
                    ([wr, wc]) => wr === r && wc === c
                  );
                  const dropStyle: CSSProperties | undefined = droppedPlayer
                    ? ({
                        "--drop-rows": r + 1,
                        animationDelay: droppedPlayer === "2" ? "150ms" : "0ms",
                      } as CSSProperties)
                    : undefined;
                  return (
                    <button
                      key={`${r}-${c}`}
                      type="button"
                      disabled={state.game_over || loading}
                      onClick={() => dropPiece(c + 1)}
                      aria-label={`Row ${r + 1} Column ${c + 1}`}
                      style={dropStyle}
                      className={`h-10 w-10 sm:h-12 sm:w-12 rounded-full border-2 transition-all cursor-pointer ${
                        droppedPlayer ? "animate-connect4-drop" : ""
                      } ${
                        isWinningCell ? "ring-4 ring-white scale-105" : ""
                      } ${
                        cell === "1"
                          ? "border-rose-300 bg-rose-500 shadow-md shadow-rose-500/30"
                          : cell === "2"
                          ? "border-amber-200 bg-amber-400 shadow-md shadow-amber-400/30"
                          : "border-blue-900 bg-slate-950 hover:border-blue-500"
                      }`}
                    />
                  );
                })
              )}
            </div>
          </div>

          {state.game_over && (
            <div className="rounded-xl border border-slate-700 bg-slate-950/80 px-6 py-4 text-center">
              <div className="text-xl font-bold text-white">
                {state.winner === "human"
                  ? "Victory! You beat the AI!"
                  : state.winner === "computer"
                  ? "Computer Wins!"
                  : "It's a Draw!"}
              </div>
            </div>
          )}
        </div>
      )}
    </GameShell>
  );
}
