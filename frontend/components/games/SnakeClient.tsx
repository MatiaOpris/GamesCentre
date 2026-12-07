"use client";

import { TouchEvent, useCallback, useEffect, useRef, useState } from "react";
import { GameShell } from "@/components/GameShell";
import { ApiError, apiRequest } from "@/lib/api";
import { SnakeState } from "@/types/games";

export function SnakeClient() {
  const [state, setState] = useState<SnakeState | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [autoTick, setAutoTick] = useState(false);
  const touchStartRef = useRef<{ x: number; y: number } | null>(null);
  const busyRef = useRef(false);
  const stateRef = useRef<SnakeState | null>(null);
  const pendingDirRef = useRef<"up" | "right" | "down" | "left" | null>(null);

  useEffect(() => {
    stateRef.current = state;
  }, [state]);

  const tickMs = Math.max(110, 360 - (state?.score ?? 0) * 14);

  const startGame = useCallback(async () => {
    setLoading(true);
    setError(null);
    setAutoTick(false);
    try {
      const data = await apiRequest<SnakeState>("/api/games/snake/", {
        method: "POST",
      });
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to start Snake");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    apiRequest<SnakeState>("/api/games/snake/", { method: "POST" })
      .then((data) => {
        if (active) setState(data);
      })
      .catch((err) => {
        if (active) setError(err instanceof ApiError ? err.message : "Failed to start Snake");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const restartGame = async () => {
    if (!state) return startGame();
    setLoading(true);
    setError(null);
    setAutoTick(false);
    try {
      const data = await apiRequest<SnakeState>(
        `/api/games/snake/${state.session_id}/restart`,
        { method: "POST" }
      );
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to restart");
    } finally {
      setLoading(false);
    }
  };

  const moveStep = useCallback(async (distance = 1) => {
    const current = stateRef.current;
    if (!current || current.game_over || busyRef.current) return;
    busyRef.current = true;
    setError(null);
    try {
      let working = current;
      const queuedDir = pendingDirRef.current;
      if (queuedDir && queuedDir !== working.direction) {
        pendingDirRef.current = null;
        try {
          working = await apiRequest<SnakeState>(
            `/api/games/snake/${working.session_id}/direction`,
            {
              method: "POST",
              body: JSON.stringify({ direction: queuedDir }),
            }
          );
          setState(working);
        } catch (dirErr) {
          setError(dirErr instanceof ApiError ? dirErr.message : "Invalid direction");
        }
      } else {
        pendingDirRef.current = null;
      }

      const data = await apiRequest<SnakeState>(
        `/api/games/snake/${working.session_id}/move`,
        {
          method: "POST",
          body: JSON.stringify({ distance }),
        }
      );
      setState(data);
      if (data.game_over) setAutoTick(false);
    } catch (err) {
      setAutoTick(false);
      setError(err instanceof ApiError ? err.message : "Failed to move");
    } finally {
      busyRef.current = false;
    }
  }, []);

  const steerAndMove = useCallback(
    async (direction: "up" | "right" | "down" | "left") => {
      const current = stateRef.current;
      if (!current || current.game_over) return;

      if (autoTick) {
        if (busyRef.current) {
          pendingDirRef.current = direction;
          return;
        }
        if (direction === current.direction) return;
        busyRef.current = true;
        setError(null);
        try {
          const updated = await apiRequest<SnakeState>(
            `/api/games/snake/${current.session_id}/direction`,
            {
              method: "POST",
              body: JSON.stringify({ direction }),
            }
          );
          setState(updated);
        } catch (err) {
          setError(err instanceof ApiError ? err.message : "Invalid direction");
        } finally {
          busyRef.current = false;
        }
        return;
      }

      if (busyRef.current) return;
      busyRef.current = true;
      setError(null);
      try {
        let working = current;
        if (direction !== current.direction) {
          working = await apiRequest<SnakeState>(
            `/api/games/snake/${current.session_id}/direction`,
            {
              method: "POST",
              body: JSON.stringify({ direction }),
            }
          );
          setState(working);
        }
        if (!working.game_over) {
          const moved = await apiRequest<SnakeState>(
            `/api/games/snake/${working.session_id}/move`,
            {
              method: "POST",
              body: JSON.stringify({ distance: 1 }),
            }
          );
          setState(moved);
          if (moved.game_over) setAutoTick(false);
        }
      } catch (err) {
        setError(err instanceof ApiError ? err.message : "Invalid direction");
      } finally {
        busyRef.current = false;
      }
    },
    [autoTick]
  );

  useEffect(() => {
    if (!autoTick || !state || state.game_over) return;
    const timer = setInterval(() => {
      moveStep(1);
    }, tickMs);
    return () => clearInterval(timer);
  }, [autoTick, state?.session_id, state?.game_over, tickMs, moveStep]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const key = e.key.toLowerCase();
      if (e.key === "ArrowUp" || key === "w") {
        e.preventDefault();
        steerAndMove("up");
      } else if (e.key === "ArrowRight" || key === "d") {
        e.preventDefault();
        steerAndMove("right");
      } else if (e.key === "ArrowDown" || key === "s") {
        e.preventDefault();
        steerAndMove("down");
      } else if (e.key === "ArrowLeft" || key === "a") {
        e.preventDefault();
        steerAndMove("left");
      } else if (e.key === " ") {
        e.preventDefault();
        moveStep(1);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [steerAndMove, moveStep]);

  const handleTouchStart = (e: TouchEvent<HTMLDivElement>) => {
    const touch = e.touches[0];
    if (touch) {
      touchStartRef.current = { x: touch.clientX, y: touch.clientY };
    }
  };

  const handleTouchEnd = (e: TouchEvent<HTMLDivElement>) => {
    if (!touchStartRef.current) return;
    const touch = e.changedTouches[0];
    if (!touch) return;
    const dx = touch.clientX - touchStartRef.current.x;
    const dy = touch.clientY - touchStartRef.current.y;
    touchStartRef.current = null;

    const minSwipeDistance = 24;
    if (Math.abs(dx) < minSwipeDistance && Math.abs(dy) < minSwipeDistance) {
      return;
    }
    if (Math.abs(dx) > Math.abs(dy)) {
      steerAndMove(dx > 0 ? "right" : "left");
    } else {
      steerAndMove(dy > 0 ? "down" : "up");
    }
  };

  return (
    <GameShell
      title="Snake"
      subtitle="Original 10×10 Python Snake. Swipe on mobile, click arrows, or use WASD / Arrow keys to move."
      statusMessage={state?.message}
      error={error}
      loading={loading}
      onRestart={restartGame}
      extraControls={
        <button
          type="button"
          onClick={() => setAutoTick((v) => !v)}
          disabled={!state || state.game_over}
          className={`rounded-lg px-4 py-2 text-sm font-medium transition-colors cursor-pointer disabled:opacity-50 ${
            autoTick
              ? "bg-amber-500 text-slate-950 hover:bg-amber-400"
              : "bg-emerald-500 text-slate-950 hover:bg-emerald-400"
          }`}
        >
          {autoTick ? "Pause Auto-Run" : "Start Auto-Run"}
        </button>
      }
    >
      {!state ? (
        <div className="py-12 text-center text-slate-400">Loading Snake arena...</div>
      ) : (
        <div className="flex flex-col items-center gap-6 md:flex-row md:items-start md:justify-center">
          <div
            className="grid gap-1 rounded-xl border border-slate-700 bg-slate-950 p-3 touch-none select-none"
            style={{
              gridTemplateColumns: `repeat(${state.board_size}, minmax(0, 1fr))`,
            }}
            role="grid"
            aria-label="Snake board"
            onTouchStart={handleTouchStart}
            onTouchEnd={handleTouchEnd}
          >
            {state.board.map((row, r) =>
              row.map((cell, c) => {
                let cellStyle = "bg-slate-900 border-slate-800/70";
                let label = "empty";
                if (cell === "*") {
                  cellStyle = "bg-emerald-400 border-emerald-300 shadow-sm shadow-emerald-500/40";
                  label = "snake head";
                } else if (cell === "+") {
                  cellStyle = "bg-emerald-600 border-emerald-500";
                  label = "snake body";
                } else if (cell === "a") {
                  cellStyle = "bg-rose-500 border-rose-400 rounded-full";
                  label = "apple";
                }
                return (
                  <div
                    key={`${r}-${c}`}
                    role="gridcell"
                    aria-label={label}
                    className={`h-7 w-7 sm:h-8 sm:w-8 rounded border transition-colors ${cellStyle}`}
                  />
                );
              })
            )}
          </div>

          <div className="flex w-full max-w-xs flex-col gap-4">
            <div className="grid grid-cols-3 gap-2">
              <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-3">
                <div className="text-xs text-slate-400">Apples</div>
                <div className="text-2xl font-bold text-emerald-400">{state.score}</div>
              </div>
              <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-3">
                <div className="text-xs text-slate-400">Length</div>
                <div className="text-2xl font-bold text-white">{state.snake_size}</div>
              </div>
              <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-3">
                <div className="text-xs text-slate-400">Speed</div>
                <div className="text-xl font-bold text-cyan-400">{(360 / tickMs).toFixed(1)}x</div>
              </div>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-4">
              <div className="mb-3 flex items-center justify-between text-xs text-slate-400">
                <span>Controls</span>
                <span className="uppercase text-cyan-400">Dir: {state.direction}</span>
              </div>
              <div className="grid grid-cols-3 gap-2">
                <div />
                <button
                  type="button"
                  onClick={() => steerAndMove("up")}
                  disabled={state.game_over}
                  className="rounded-lg bg-slate-800 py-2.5 text-sm font-semibold hover:bg-slate-700 disabled:opacity-40 cursor-pointer"
                >
                  ↑ Up
                </button>
                <div />
                <button
                  type="button"
                  onClick={() => steerAndMove("left")}
                  disabled={state.game_over}
                  className="rounded-lg bg-slate-800 py-2.5 text-sm font-semibold hover:bg-slate-700 disabled:opacity-40 cursor-pointer"
                >
                  ← Left
                </button>
                <button
                  type="button"
                  onClick={() => moveStep(1)}
                  disabled={state.game_over}
                  className="rounded-lg bg-cyan-500 py-2.5 text-sm font-bold text-slate-950 hover:bg-cyan-400 disabled:opacity-40 cursor-pointer"
                >
                  Step
                </button>
                <button
                  type="button"
                  onClick={() => steerAndMove("right")}
                  disabled={state.game_over}
                  className="rounded-lg bg-slate-800 py-2.5 text-sm font-semibold hover:bg-slate-700 disabled:opacity-40 cursor-pointer"
                >
                  Right →
                </button>
                <div />
                <button
                  type="button"
                  onClick={() => steerAndMove("down")}
                  disabled={state.game_over}
                  className="rounded-lg bg-slate-800 py-2.5 text-sm font-semibold hover:bg-slate-700 disabled:opacity-40 cursor-pointer"
                >
                  ↓ Down
                </button>
                <div />
              </div>
            </div>

            {state.game_over && (
              <div className="rounded-xl border border-rose-500/40 bg-rose-950/50 p-4 text-center">
                <div className="text-lg font-bold text-rose-300">Game Over!</div>
                <p className="mt-1 text-xs text-slate-300">Final score: {state.score}</p>
              </div>
            )}
          </div>
        </div>
      )}
    </GameShell>
  );
}
