"use client";

import { useCallback, useEffect, useState } from "react";
import { GameShell } from "@/components/GameShell";
import { ApiError, apiRequest } from "@/lib/api";
import { ShipsBattlefieldState, UnplacedShipInfo } from "@/types/games";

const COL_LABELS = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"];

export function ShipsBattlefieldClient() {
  const [state, setState] = useState<ShipsBattlefieldState | null>(null);
  const [selectedShip, setSelectedShip] = useState<UnplacedShipInfo["name"] | null>("carrier");
  const [orientation, setOrientation] = useState<"H" | "V">("H");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const startGame = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiRequest<ShipsBattlefieldState>("/api/games/ships-battlefield/", {
        method: "POST",
      });
      setState(data);
      setSelectedShip(data.unplaced_ships[0]?.name ?? null);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to start Ships Battlefield");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    apiRequest<ShipsBattlefieldState>("/api/games/ships-battlefield/", { method: "POST" })
      .then((data) => {
        if (active) {
          setState(data);
          setSelectedShip(data.unplaced_ships[0]?.name ?? null);
        }
      })
      .catch((err) => {
        if (active) setError(err instanceof ApiError ? err.message : "Failed to start Ships Battlefield");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const placeShip = async (row: number, col: number) => {
    if (!state || state.phase !== "placement" || !selectedShip) return;
    setError(null);
    try {
      const data = await apiRequest<ShipsBattlefieldState>(
        `/api/games/ships-battlefield/${state.session_id}/place`,
        {
          method: "POST",
          body: JSON.stringify({
            ship_name: selectedShip,
            row,
            col,
            orientation,
          }),
        }
      );
      setState(data);
      setSelectedShip(data.unplaced_ships[0]?.name ?? null);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Invalid ship placement");
    }
  };

  const randomizeFleet = async () => {
    if (!state || state.phase !== "placement") return;
    setError(null);
    try {
      const data = await apiRequest<ShipsBattlefieldState>(
        `/api/games/ships-battlefield/${state.session_id}/randomize`,
        { method: "POST" }
      );
      setState(data);
      setSelectedShip(null);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to randomize fleet");
    }
  };

  const clearPlacement = async () => {
    if (!state || state.phase === "finished") return;
    setError(null);
    try {
      const data = await apiRequest<ShipsBattlefieldState>(
        `/api/games/ships-battlefield/${state.session_id}/clear-placement`,
        { method: "POST" }
      );
      setState(data);
      setSelectedShip(data.unplaced_ships[0]?.name ?? "carrier");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to clear placement");
    }
  };

  const attackEnemy = async (row: number, col: number) => {
    if (!state || state.phase !== "battle" || loading) return;
    setError(null);
    try {
      const data = await apiRequest<ShipsBattlefieldState>(
        `/api/games/ships-battlefield/${state.session_id}/attack`,
        {
          method: "POST",
          body: JSON.stringify({ row, col }),
        }
      );
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Invalid attack");
    }
  };

  const restartGame = async () => {
    if (!state) return startGame();
    setLoading(true);
    setError(null);
    try {
      const data = await apiRequest<ShipsBattlefieldState>(
        `/api/games/ships-battlefield/${state.session_id}/restart`,
        { method: "POST" }
      );
      setState(data);
      setSelectedShip(data.unplaced_ships[0]?.name ?? "carrier");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to restart");
    } finally {
      setLoading(false);
    }
  };

  const renderMyFleetCell = (cell: string) => {
    switch (cell) {
      case "ship":
        return "bg-slate-400 border-slate-300";
      case "hit":
        return "bg-rose-500 border-rose-300";
      case "sunk":
        return "bg-rose-800 border-rose-500";
      case "miss":
        return "bg-sky-900/70 border-sky-700";
      default:
        return "bg-slate-900 border-slate-800 hover:border-cyan-500/60";
    }
  };

  const renderEnemyCell = (cell: string) => {
    switch (cell) {
      case "hit":
        return "bg-amber-500 border-amber-300 text-slate-950";
      case "sunk":
        return "bg-rose-600 border-rose-400 text-white";
      case "miss":
        return "bg-slate-800 border-slate-700 text-slate-400";
      default:
        return "bg-cyan-950/60 border-cyan-900/60 hover:border-cyan-400";
    }
  };

  return (
    <GameShell
      title="Ships Battlefield"
      subtitle="Deploy your 5-ship fleet on My Fleet, then fire on Enemy Waters to sink the hidden enemy armada."
      statusMessage={state?.message}
      error={error}
      loading={loading}
      onRestart={restartGame}
    >
      {!state ? (
        <div className="py-12 text-center text-slate-400">Preparing naval theatre...</div>
      ) : (
        <div className="space-y-6">
          {/* Status bar */}
          <div className="grid gap-3 sm:grid-cols-4">
            <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-3">
              <div className="text-xs text-slate-400">Phase</div>
              <div className="text-base font-bold uppercase text-cyan-400">{state.phase}</div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-3">
              <div className="text-xs text-slate-400">Your Ships Left</div>
              <div className="text-xl font-bold text-white">{state.player_ships_remaining} / 5</div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-3">
              <div className="text-xs text-slate-400">Enemy Ships Left</div>
              <div className="text-xl font-bold text-rose-400">{state.enemy_ships_remaining} / 5</div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-3">
              <div className="text-xs text-slate-400">Attacks Fired</div>
              <div className="text-xl font-bold text-white">{state.player_attacks}</div>
            </div>
          </div>

          {/* Placement Controls */}
          {state.phase === "placement" && (
            <div className="rounded-xl border border-cyan-500/30 bg-cyan-950/20 p-4 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="text-sm font-semibold text-white">
                  Fleet Placement ({state.unplaced_ships.length} remaining)
                </div>
                <div className="flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={() => setOrientation((o) => (o === "H" ? "V" : "H"))}
                    className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-700 cursor-pointer"
                  >
                    Orientation: {orientation === "H" ? "Horizontal →" : "Vertical ↓"}
                  </button>
                  <button
                    type="button"
                    onClick={randomizeFleet}
                    className="rounded-lg bg-cyan-500 px-3 py-1.5 text-xs font-bold text-slate-950 hover:bg-cyan-400 cursor-pointer"
                  >
                    Randomize Fleet
                  </button>
                  <button
                    type="button"
                    onClick={clearPlacement}
                    className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-semibold text-slate-300 hover:bg-slate-800 cursor-pointer"
                  >
                    Clear
                  </button>
                </div>
              </div>

              <div className="flex flex-wrap gap-2">
                {state.unplaced_ships.map((ship) => (
                  <button
                    key={ship.name}
                    type="button"
                    onClick={() => setSelectedShip(ship.name)}
                    className={`rounded-lg px-3 py-1.5 text-xs font-semibold capitalize transition-colors cursor-pointer ${
                      selectedShip === ship.name
                        ? "bg-cyan-500 text-slate-950"
                        : "bg-slate-800 text-slate-200 hover:bg-slate-700"
                    }`}
                  >
                    {ship.name} ({ship.size})
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Combat Log */}
          {(state.last_player_result || state.last_computer_result) && (
            <div className="grid gap-2 sm:grid-cols-2 text-xs">
              {state.last_player_result && (
                <div className="rounded-lg border border-slate-800 bg-slate-950/70 px-3 py-2 text-cyan-300">
                  You: {state.last_player_result}
                </div>
              )}
              {state.last_computer_result && (
                <div className="rounded-lg border border-slate-800 bg-slate-950/70 px-3 py-2 text-amber-300">
                  Enemy: {state.last_computer_result}
                </div>
              )}
            </div>
          )}

          {/* Dual Boards */}
          <div className="grid gap-8 lg:grid-cols-2">
            {/* Board 1: My Fleet */}
            <section aria-label="My Fleet">
              <h2 className="mb-2 text-sm font-bold uppercase tracking-wider text-slate-300">
                Board 1 — My Fleet
              </h2>
              <div className="inline-block rounded-xl border border-slate-800 bg-slate-950 p-3">
                <div className="mb-1 grid grid-cols-11 gap-1 text-center text-[10px] text-slate-500">
                  <div />
                  {COL_LABELS.map((l) => (
                    <div key={l}>{l}</div>
                  ))}
                </div>
                {state.my_fleet.map((row, r) => (
                  <div key={r} className="mb-1 grid grid-cols-11 gap-1 items-center">
                    <div className="text-center text-[10px] text-slate-500">{r + 1}</div>
                    {row.map((cell, c) => (
                      <button
                        key={`${r}-${c}`}
                        type="button"
                        disabled={state.phase !== "placement"}
                        onClick={() => placeShip(r, c)}
                        aria-label={`My Fleet ${COL_LABELS[c]}${r + 1}: ${cell}`}
                        className={`h-6 w-6 sm:h-7 sm:w-7 rounded border text-[10px] font-bold transition-colors ${renderMyFleetCell(
                          cell
                        )} ${state.phase === "placement" ? "cursor-pointer" : "cursor-default"}`}
                      >
                        {cell === "hit" || cell === "sunk" ? "✕" : cell === "miss" ? "•" : ""}
                      </button>
                    ))}
                  </div>
                ))}
              </div>
            </section>

            {/* Board 2: Enemy Waters */}
            <section aria-label="Enemy Waters">
              <h2 className="mb-2 text-sm font-bold uppercase tracking-wider text-slate-300">
                Board 2 — Enemy Waters
              </h2>
              <div className="inline-block rounded-xl border border-slate-800 bg-slate-950 p-3">
                <div className="mb-1 grid grid-cols-11 gap-1 text-center text-[10px] text-slate-500">
                  <div />
                  {COL_LABELS.map((l) => (
                    <div key={l}>{l}</div>
                  ))}
                </div>
                {state.enemy_waters.map((row, r) => (
                  <div key={r} className="mb-1 grid grid-cols-11 gap-1 items-center">
                    <div className="text-center text-[10px] text-slate-500">{r + 1}</div>
                    {row.map((cell, c) => {
                      const canAttack = state.phase === "battle" && cell === "unknown";
                      return (
                        <button
                          key={`${r}-${c}`}
                          type="button"
                          disabled={!canAttack}
                          onClick={() => attackEnemy(r, c)}
                          aria-label={`Enemy Waters ${COL_LABELS[c]}${r + 1}: ${cell}`}
                          className={`h-6 w-6 sm:h-7 sm:w-7 rounded border text-[10px] font-bold transition-colors ${renderEnemyCell(
                            cell
                          )} ${canAttack ? "cursor-pointer" : "cursor-default"}`}
                        >
                          {cell === "hit" || cell === "sunk" ? "✕" : cell === "miss" ? "•" : ""}
                        </button>
                      );
                    })}
                  </div>
                ))}
              </div>
            </section>
          </div>

          {state.game_over && (
            <div className="rounded-xl border border-slate-700 bg-slate-950/90 p-5 text-center">
              <div className="text-2xl font-bold text-white">
                {state.winner === "human" ? "Victory! Enemy Fleet Sunk!" : "Defeat! Your Fleet Was Sunk!"}
              </div>
              <p className="mt-1 text-sm text-slate-300">
                Total player attacks: {state.player_attacks} · Enemy ships sunk:{" "}
                {state.enemy_sunk_ships.length} / 5
              </p>
            </div>
          )}
        </div>
      )}
    </GameShell>
  );
}
