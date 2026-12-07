"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import { GameShell } from "@/components/GameShell";
import { ApiError, apiRequest } from "@/lib/api";
import { HangmanState } from "@/types/games";

const ALPHABET = "abcdefghijklmnopqrstuvwxyz".split("");

export function HangmanClient() {
  const [state, setState] = useState<HangmanState | null>(null);
  const [newSentence, setNewSentence] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const startGame = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiRequest<HangmanState>("/api/games/hangman/", {
        method: "POST",
      });
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to start Hangman");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    apiRequest<HangmanState>("/api/games/hangman/", { method: "POST" })
      .then((data) => {
        if (active) setState(data);
      })
      .catch((err) => {
        if (active) setError(err instanceof ApiError ? err.message : "Failed to start Hangman");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const guessLetter = async (letter: string) => {
    if (!state || state.game_over || loading) return;
    setError(null);
    try {
      const data = await apiRequest<HangmanState>(
        `/api/games/hangman/${state.session_id}/guess`,
        {
          method: "POST",
          body: JSON.stringify({ letter }),
        }
      );
      setState(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to guess letter");
    }
  };

  const handleAddSentence = async (e: FormEvent) => {
    e.preventDefault();
    if (!state || !newSentence.trim()) return;
    setError(null);
    try {
      const data = await apiRequest<HangmanState>(
        `/api/games/hangman/${state.session_id}/sentences`,
        {
          method: "POST",
          body: JSON.stringify({ sentence: newSentence.trim() }),
        }
      );
      setState(data);
      setNewSentence("");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not add sentence");
    }
  };

  const restartGame = async () => {
    if (!state) return startGame();
    setLoading(true);
    setError(null);
    try {
      const data = await apiRequest<HangmanState>(
        `/api/games/hangman/${state.session_id}/restart`,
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
      title="Hangman"
      subtitle="Guess the hidden sentence letter by letter before spelling out 'hangman' (7 wrong guesses)."
      statusMessage={state?.message}
      error={error}
      loading={loading}
      onRestart={restartGame}
    >
      {!state ? (
        <div className="py-12 text-center text-slate-400">Loading Hangman...</div>
      ) : (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-xl border border-slate-800 bg-slate-950/80 p-4">
              <div className="text-xs text-slate-400">Hangman Progress</div>
              <div className="mt-1 font-mono text-2xl font-bold tracking-widest text-rose-400">
                {state.built_hangman || "—"}
              </div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950/80 p-4">
              <div className="text-xs text-slate-400">Remaining Attempts</div>
              <div className="mt-1 text-2xl font-bold text-white">
                {state.remaining_attempts} / {state.max_wrong_guesses}
              </div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950/80 p-4">
              <div className="text-xs text-slate-400">Status</div>
              <div className="mt-1 text-lg font-bold text-cyan-400">
                {state.game_over ? (state.won ? "Won!" : "Lost") : "In Progress"}
              </div>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-950 p-6 text-center">
            <p className="font-mono text-xl sm:text-2xl tracking-wider text-white break-words">
              {state.masked_sentence}
            </p>
            {state.game_over && state.revealed_sentence && (
              <p className="mt-3 text-sm text-emerald-400">
                Full sentence: <span className="font-semibold">{state.revealed_sentence}</span>
              </p>
            )}
          </div>

          <div className="flex flex-wrap justify-center gap-2" role="group" aria-label="Letter keyboard">
            {ALPHABET.map((letter) => {
              const guessed = state.guessed_letters.includes(letter);
              return (
                <button
                  key={letter}
                  type="button"
                  disabled={guessed || state.game_over}
                  onClick={() => guessLetter(letter)}
                  className={`h-10 w-10 rounded-lg font-mono text-sm font-bold uppercase transition-colors ${
                    guessed
                      ? "bg-slate-800/50 text-slate-600 cursor-not-allowed"
                      : "bg-slate-800 text-white hover:bg-violet-500 hover:text-slate-950 cursor-pointer"
                  }`}
                >
                  {letter}
                </button>
              );
            })}
          </div>

          <form onSubmit={handleAddSentence} className="flex flex-col sm:flex-row gap-2 pt-4 border-t border-slate-800">
            <input
              type="text"
              value={newSentence}
              onChange={(e) => setNewSentence(e.target.value)}
              placeholder="Add a custom sentence (each word >= 3 chars)..."
              className="flex-1 rounded-xl border border-slate-700 bg-slate-950 px-4 py-2 text-sm text-white placeholder-slate-500"
            />
            <button
              type="submit"
              className="rounded-xl bg-slate-800 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-700 cursor-pointer"
            >
              Add Sentence
            </button>
          </form>
        </div>
      )}
    </GameShell>
  );
}
