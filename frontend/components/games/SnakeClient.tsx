"use client";

import { TouchEvent, useCallback, useEffect, useRef, useState } from "react";
import { GameShell } from "@/components/GameShell";
import { ApiError, apiRequest } from "@/lib/api";
import { SnakeState } from "@/types/games";

function AppleIcon({ className = "h-6 w-6" }: { className?: string }) {
  return (
    <svg viewBox="0 0 32 32" className={className} aria-hidden="true">
      <path d="M16 7c0-2.5 2-4.5 4.5-4.5.3 2.3-1.4 4.5-4.5 4.5z" fill="#4DC02C" />
      <path d="M15.5 7.5c0-1.8-.5-3.2-1.5-4" stroke="#5A3A1A" strokeWidth="2" strokeLinecap="round" fill="none" />
      <circle cx="16" cy="18" r="10" fill="#E7471D" />
      <ellipse cx="12.5" cy="14" rx="2.5" ry="1.4" transform="rotate(-30 12.5 14)" fill="#FF8A65" opacity="0.7" />
    </svg>
  );
}

function SnakeHead({ direction }: { direction: "up" | "right" | "down" | "left" }) {
  const rotation =
    direction === "up"
      ? "-rotate-90"
      : direction === "down"
      ? "rotate-90"
      : direction === "left"
      ? "rotate-180"
      : "rotate-0";

  return (
    <div className={`relative flex h-full w-full items-center justify-center rounded-lg bg-[#3B6AF5] shadow-sm ${rotation}`}>
      {/* Forked tongue */}
      <div className="absolute -right-1.5 h-1 w-2 rounded-r-full bg-rose-500" />
      {/* Eyes */}
      <div className="absolute right-1 top-1 flex h-2.5 w-2.5 items-center justify-center rounded-full bg-white">
        <div className="h-1.5 w-1.5 translate-x-0.5 rounded-full bg-slate-950" />
      </div>
      <div className="absolute right-1 bottom-1 flex h-2.5 w-2.5 items-center justify-center rounded-full bg-white">
        <div className="h-1.5 w-1.5 translate-x-0.5 rounded-full bg-slate-950" />
      </div>
    </div>
  );
}

export function SnakeClient() {
  const [state, setState] = useState<SnakeState | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [autoTick, setAutoTick] = useState(false);
  const [applesPerStep, setApplesPerStep] = useState(5);
  const [speedBoostX, setSpeedBoostX] = useState(0.2);
  const touchStartRef = useRef<{ x: number; y: number } | null>(null);
  const busyRef = useRef(false);
  const stateRef = useRef<SnakeState | null>(null);
  const pendingDirRef = useRef<"up" | "right" | "down" | "left" | null>(null);
  const tickConfigRef = useRef({ applesPerStep: 5, speedBoostX: 0.2 });

  useEffect(() => {
    stateRef.current = state;
  }, [state]);

  useEffect(() => {
    tickConfigRef.current = { applesPerStep, speedBoostX };
  }, [applesPerStep, speedBoostX]);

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

  const BASE_TICK_MS = 260;
  const MIN_TICK_MS = 80;
  const stairsClimbed = Math.floor((state?.score ?? 0) / applesPerStep);
  const speedMultiplier = Math.min(BASE_TICK_MS / MIN_TICK_MS, 1 + stairsClimbed * speedBoostX);
  const tickMs = Math.max(MIN_TICK_MS, Math.round(BASE_TICK_MS / speedMultiplier));
  const applesToNextStair = applesPerStep - ((state?.score ?? 0) % applesPerStep);

  const startGame = useCallback(async () => {
    setLoading(true);
    setError(null);
    setAutoTick(false);
    pendingDirRef.current = null;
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

  const restartGame = async () => {
    if (!state) return startGame();
    setLoading(true);
    setError(null);
    setAutoTick(false);
    pendingDirRef.current = null;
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

  // Drift-compensated self-scheduling dynamic Auto-Run loop (Google Snake style)
  useEffect(() => {
    if (!autoTick || !state || state.game_over) return;
    let cancelled = false;
    let timeoutId: ReturnType<typeof setTimeout>;

    const computeDelay = (score: number) => {
      const cfg = tickConfigRef.current;
      const level = Math.floor(score / cfg.applesPerStep);
      const mult = Math.min(260 / 80, 1 + level * cfg.speedBoostX);
      return Math.max(80, Math.round(260 / mult));
    };

    const scheduleNext = (waitMs: number) => {
      timeoutId = setTimeout(async () => {
        if (cancelled) return;
        const startedAt = performance.now();
        await moveStep(1);
        if (!cancelled && stateRef.current && !stateRef.current.game_over) {
          const targetDelay = computeDelay(stateRef.current.score ?? 0);
          const elapsed = performance.now() - startedAt;
          scheduleNext(Math.max(0, targetDelay - elapsed));
        }
      }, waitMs);
    };

    scheduleNext(computeDelay(stateRef.current?.score ?? 0));
    return () => {
      cancelled = true;
      clearTimeout(timeoutId);
    };
  }, [autoTick, state?.session_id, state?.game_over, moveStep]);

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
      subtitle="Google Snake Arcade style powered by your original 10×10 Python engine. Swipe, click, or use WASD / Arrow keys."
      statusMessage={state?.message}
      error={error}
      loading={loading}
      onRestart={restartGame}
      extraControls={
        <button
          type="button"
          onClick={() => setAutoTick((v) => !v)}
          disabled={!state || state.game_over}
          className={`rounded-lg px-4 py-2 text-sm font-semibold transition-colors cursor-pointer disabled:opacity-50 ${
            autoTick
              ? "bg-amber-400 text-slate-950 hover:bg-amber-300"
              : "bg-[#4DC02C] text-slate-950 hover:bg-[#5cd438]"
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
          {/* Google Snake Arcade Cabinet */}
          <div className="overflow-hidden rounded-2xl border-4 border-[#578A34] bg-[#578A34] shadow-2xl">
            {/* Top Arcade Score Bar */}
            <div className="flex items-center justify-between bg-[#4A752C] px-4 py-2.5 text-white">
              <div className="flex items-center gap-4">
                <div className="flex items-center gap-1.5">
                  <AppleIcon className="h-6 w-6" />
                  <span className="text-xl font-extrabold tabular-nums">{state.score}</span>
                </div>
                <div className="flex items-center gap-1.5 text-sm font-semibold text-lime-100">
                  <span>Len:</span>
                  <span className="tabular-nums">{state.snake_size}</span>
                </div>
              </div>
              <div className="rounded-full bg-[#3d6323] px-2.5 py-0.5 text-xs font-bold text-lime-200">
                Lv.{stairsClimbed + 1} · {speedMultiplier.toFixed(1)}x
              </div>
            </div>

            {/* Checkerboard Grass Grid + Smooth Gliding Snake Layer */}
            <div className="relative p-2.5">
              <div
                className="relative touch-none select-none overflow-hidden rounded-lg"
                onTouchStart={handleTouchStart}
                onTouchEnd={handleTouchEnd}
              >
                <div
                  className="grid"
                  style={{
                    gridTemplateColumns: `repeat(${state.board_size}, minmax(0, 1fr))`,
                  }}
                  role="grid"
                  aria-label="Snake board"
                >
                  {state.board.map((row, r) =>
                    row.map((cell, c) => {
                      const isEven = (r + c) % 2 === 0;
                      const grassBg = isEven ? "bg-[#AAD751]" : "bg-[#A2D149]";
                      let label = "empty";
                      if (cell === "*") label = "snake head";
                      else if (cell === "+") label = "snake body";
                      else if (cell === "a") label = "apple";

                      return (
                        <div
                          key={`${r}-${c}`}
                          role="gridcell"
                          aria-label={label}
                          className={`flex h-8 w-8 sm:h-9 sm:w-9 items-center justify-center p-0.5 ${grassBg}`}
                        >
                          {cell === "a" && <AppleIcon className="h-7 w-7 drop-shadow-xs" />}
                        </div>
                      );
                    })
                  )}
                </div>

                {/* Smoothly interpolated Snake segments */}
                <div className="pointer-events-none absolute inset-0">
                  {(state.snake_body && state.snake_body.length > 0
                    ? state.snake_body
                    : []
                  ).map(([r, c], idx) => {
                    const cellPct = 100 / state.board_size;
                    const animMs = autoTick ? Math.max(95, tickMs - 10) : 120;
                    return (
                      <div
                        key={idx}
                        style={{
                          width: `${cellPct}%`,
                          height: `${cellPct}%`,
                          transform: `translate3d(${c * 100}%, ${r * 100}%, 0)`,
                          transition: `transform ${animMs}ms linear`,
                          willChange: "transform",
                        }}
                        className="absolute left-0 top-0 p-0.5"
                      >
                        {idx === 0 ? (
                          <SnakeHead direction={state.direction} />
                        ) : (
                          <div className="h-full w-full rounded-md bg-[#4E7CF6] shadow-xs" />
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>

              {state.game_over && (
                <div className="absolute inset-0 flex flex-col items-center justify-center bg-slate-950/70 backdrop-blur-[2px] p-4 text-center">
                  <div className="rounded-2xl border border-[#578A34] bg-[#4A752C] px-6 py-5 shadow-xl">
                    <div className="text-2xl font-extrabold text-white">Game Over</div>
                    <p className="mt-1 text-sm text-lime-100">
                      Apples eaten: <span className="font-bold">{state.score}</span>
                    </p>
                    <button
                      type="button"
                      onClick={restartGame}
                      className="mt-4 rounded-xl bg-[#4E7CF6] px-5 py-2 text-sm font-bold text-white hover:bg-[#3B6AF5] transition-colors cursor-pointer"
                    >
                      Play Again
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Side Controls */}
          <div className="flex w-full max-w-xs flex-col gap-4">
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

            {/* Configurable Speed Stairs */}
            <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-4 space-y-3">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-slate-200">Speed Stairs</span>
                <span className="text-lime-400">
                  Next in {applesToNextStair} apple{applesToNextStair === 1 ? "" : "s"}
                </span>
              </div>

              <div className="space-y-2 text-xs">
                <label className="flex items-center justify-between gap-2 text-slate-400">
                  <span>Increase every</span>
                  <select
                    aria-label="Apples per speed stair"
                    value={applesPerStep}
                    onChange={(e) => setApplesPerStep(Number(e.target.value))}
                    className="rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1.5 text-xs text-white"
                  >
                    <option value={2}>2 apples</option>
                    <option value={3}>3 apples</option>
                    <option value={5}>5 apples</option>
                    <option value={8}>8 apples</option>
                    <option value={10}>10 apples</option>
                  </select>
                </label>

                <label className="flex items-center justify-between gap-2 text-slate-400">
                  <span>Speed boost</span>
                  <select
                    aria-label="Speed increase per stair"
                    value={speedBoostX}
                    onChange={(e) => setSpeedBoostX(Number(e.target.value))}
                    className="rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1.5 text-xs text-white"
                  >
                    <option value={0.1}>Gentle (+0.1x)</option>
                    <option value={0.2}>Gradual (+0.2x)</option>
                    <option value={0.3}>Moderate (+0.3x)</option>
                    <option value={0.5}>Turbo (+0.5x)</option>
                  </select>
                </label>
              </div>
            </div>
          </div>
        </div>
      )}
    </GameShell>
  );
}
