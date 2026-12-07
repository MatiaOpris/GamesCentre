import { GameCatalogItem } from "@/types/games";

export const GAME_CATALOG: GameCatalogItem[] = [
  {
    slug: "snake",
    title: "Snake",
    tagline: "Classic grid arcade",
    description:
      "Guide the growing snake across a 10×10 arena, collect apples, and avoid walls or your own tail.",
    badge: "Arcade",
    accent: "from-emerald-500/20 to-teal-500/10 border-emerald-500/30",
  },
  {
    slug: "game-of-life",
    title: "Game of Life",
    tagline: "Conway's cellular automaton",
    description:
      "Place live cells on an 8×8 grid, step through generations, and save or reload classic patterns.",
    badge: "Simulation",
    accent: "from-cyan-500/20 to-sky-500/10 border-cyan-500/30",
  },
  {
    slug: "order-and-chaos",
    title: "Order & Chaos",
    tagline: "Asymmetric 6×6 strategy",
    description:
      "Form 5 identical X or O pieces in a row before Chaos blocks your lines and fills the board.",
    badge: "Strategy",
    accent: "from-amber-500/20 to-orange-500/10 border-amber-500/30",
  },
  {
    slug: "connect-four",
    title: "Connect Four",
    tagline: "Minimax & Alpha-Beta AI",
    description:
      "Drop discs against 4 Python AI tiers — from Easy to Godlike Alpha-Beta pruning.",
    badge: "AI Duel",
    accent: "from-rose-500/20 to-red-500/10 border-rose-500/30",
  },
  {
    slug: "hangman",
    title: "Hangman",
    tagline: "Sentence deduction",
    description:
      "Uncover the hidden sentence one letter at a time before spelling out all 7 letters of 'hangman'.",
    badge: "Wordplay",
    accent: "from-violet-500/20 to-purple-500/10 border-violet-500/30",
  },
  {
    slug: "scramble",
    title: "Scramble",
    tagline: "Letter-swap puzzle",
    description:
      "Unscramble words by swapping interior letters with full undo support before your score hits zero.",
    badge: "Puzzle",
    accent: "from-indigo-500/20 to-blue-500/10 border-indigo-500/30",
  },
  {
    slug: "ships-battlefield",
    title: "Ships Battlefield",
    tagline: "Naval combat (Battleship)",
    description:
      "Deploy your 5-ship fleet on My Fleet and hunt the hidden enemy armada on Enemy Waters.",
    badge: "New Game",
    accent: "from-blue-500/20 to-cyan-500/10 border-blue-500/30",
  },
];
