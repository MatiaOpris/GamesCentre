"use client";

import { useCallback, useEffect, useState } from "react";
import { GameShell } from "@/components/GameShell";
import { ApiError, apiRequest } from "@/lib/api";
import { ScrambleState } from "@/types/games";

interface LetterCoord {
  wordIndex: number;
  letterIndex: number;
}

export function ScrambleClient() {
  const [state, setState] = useState<ScrambleState | null>(null);
  const [selected, setSelected] = useState<LetterCoord | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const startGame = useCallback(async () => {
    setLoading(true);
    setError(null);
    setSelected(null);
    try {
      const data = await apiRequest<ScrambleState>("/api/games/scramble/", {
        method: "POST",
      });
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to start Scramble");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    apiRequest<ScrambleState>("/api/games/scramble/", { method: "POST" })
      .then((data) => {
        if (active) setState(data);
      })
      .catch((err) => {
        if (active) setError(err instanceof ApiError ? err.message : "Failed to start Scramble");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const handleLetterClick = async (wordIndex: number, letterIndex: number) => {
    if (!state || state.game_over) return;
    if (!selected) {
      setSelected({ wordIndex, letterIndex });
      return;
    }
    if (selected.wordIndex === wordIndex && selected.letterIndex === letterIndex) {
      setSelected(null);
      return;
    }

    setError(null);
    try {
      const data = await apiRequest<ScrambleState>(
        `/api/games/scramble/${state.session_id}/swap`,
        {
          method: "POST",
          body: JSON.stringify({
            first_word: selected.wordIndex,
            first_letter: selected.letterIndex,
            second_word: wordIndex,
            second_letter: letterIndex,
          }),
        }
      );
      setState(data);
      setSelected(null);
    } catch (err) {
      setSelected(null);
      setError(err instanceof ApiError ? err.message : "Swap failed");
    }
  };

  const handleUndo = async () => {
    if (!state || !state.can_undo) return;
    setError(null);
    setSelected(null);
    try {
      const data = await apiRequest<ScrambleState>(
        `/api/games/scramble/${state.session_id}/undo`,
        { method: "POST" }
      );
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Cannot undo");
    }
  };

  const restartGame = async () => {
    if (!state) return startGame();
    setLoading(true);
    setError(null);
    setSelected(null);
    try {
      const data = await apiRequest<ScrambleState>(
        `/api/games/scramble/${state.session_id}/restart`,
        { method: "POST" }
      );
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to restart");
    } finally {
      setLoading(false);
    }
  };

  return (
    <GameShell
      title="Scramble"
      subtitle="Click two interior letters (highlighted tiles) to swap them and restore the original sentence."
      statusMessage={state?.message}
      error={error}
      loading={loading}
      onRestart={restartGame}
      extraControls={
        <button
          type="button"
          onClick={handleUndo}
          disabled={!state || !state.can_undo}
          className="rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-sm font-medium text-white hover:bg-slate-700 disabled:opacity-40 cursor-pointer"
        >
          Undo Swap
        </button>
      }
    >
      {!state ? (
        <div className="py-12 text-center text-slate-400">Loading Scramble...</div>
      ) : (
        <div className="space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-800 bg-slate-950/70 p-4">
            <div>
              <span className="text-xs text-slate-400">Remaining Score</span>
              <div className="text-2xl font-bold text-indigo-400">{state.score}</div>
            </div>
            <div className="text-xs text-slate-400">
              {selected
                ? `Selected word #${selected.wordIndex + 1}, letter #${selected.letterIndex + 1} — click another interior letter to swap`
                : "First and last letters of each word are locked"}
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-center gap-4 rounded-2xl border border-slate-800 bg-slate-950 p-6">
            {state.words.map((word, wIdx) => (
              <div key={`${wIdx}-${word}`} className="flex items-center gap-1">
                {word.split("").map((ch, lIdx) => {
                  const isEdge = lIdx === 0 || lIdx === word.length - 1;
                  const isSelected =
                    selected?.wordIndex === wIdx && selected?.letterIndex === lIdx;
                  return (
                    <button
                      key={`${wIdx}-${lIdx}`}
                      type="button"
                      disabled={isEdge || state.game_over}
                      onClick={() => handleLetterClick(wIdx, lIdx)}
                      aria-label={`Word ${wIdx + 1} Letter ${lIdx + 1}: ${ch}`}
                      className={`h-11 w-9 sm:h-12 sm:w-10 rounded-lg font-mono text-lg font-bold transition-all ${
                        isEdge
                          ? "border border-slate-800 bg-slate-900/60 text-slate-400 cursor-default"
                          : isSelected
                          ? "border-2 border-cyan-400 bg-cyan-500/20 text-cyan-200 scale-105 cursor-pointer"
                          : "border border-indigo-500/40 bg-indigo-950/50 text-white hover:bg-indigo-800/60 cursor-pointer"
                      }`}
                    >
                      {ch}
                    </button>
                  );
                })}
              </div>
            ))}
          </div>

          {state.game_over && (
            <div className="rounded-xl border border-slate-700 bg-slate-950/80 p-4 text-center">
              <div className="text-xl font-bold text-white">
                {state.won ? `Solved! Final Score: ${state.score}` : "Out of moves!"}
              </div>
              {state.target_sentence && (
                <p className="mt-1 text-sm text-slate-300">
                  Original sentence: <span className="font-semibold text-emerald-400">{state.target_sentence}</span>
                </p>
              )}
            </div>
          )}
        </div>
      )}
    </GameShell>
  );
}
