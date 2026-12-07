export interface GameCatalogItem {
  slug: string;
  title: string;
  tagline: string;
  description: string;
  badge: string;
  accent: string;
}

export interface SnakeState {
  session_id: string;
  board: string[][];
  board_size: number;
  snake_body?: number[][];
  score: number;
  snake_size: number;
  direction: "up" | "right" | "down" | "left";
  game_status: number;
  game_over: boolean;
  message?: string | null;
}

export interface GameOfLifePreset {
  id: string;
  label: string;
  description: string;
}

export interface GameOfLifeState {
  session_id: string;
  board: string[][];
  rows: number;
  cols: number;
  generation: number;
  alive_count: number;
  presets?: GameOfLifePreset[];
  message?: string | null;
}

export interface OrderAndChaosState {
  session_id: string;
  board: string[][];
  difficulty: number;
  difficulty_label: string;
  status: "playing" | "order_wins" | "chaos_wins";
  winning_symbol?: string | null;
  saved_boards_count: number;
  message?: string | null;
}

export interface ConnectFourState {
  session_id: string;
  board: string[][];
  difficulty: number;
  difficulty_label: string;
  game_over: boolean;
  winner?: "human" | "computer" | "draw" | null;
  winning_cells?: number[][];
  message?: string | null;
}

export interface HangmanState {
  session_id: string;
  masked_sentence: string;
  built_hangman: string;
  wrong_guesses: number;
  max_wrong_guesses: number;
  remaining_attempts: number;
  guessed_letters: string[];
  game_status: number;
  game_over: boolean;
  won: boolean;
  revealed_sentence?: string | null;
  message?: string | null;
}

export interface ScrambleState {
  session_id: string;
  sentence: string;
  words: string[];
  score: number;
  can_undo: boolean;
  game_status: number | null;
  game_over: boolean;
  won: boolean;
  target_sentence?: string | null;
  message?: string | null;
}

export interface UnplacedShipInfo {
  name: "carrier" | "battleship" | "cruiser" | "submarine" | "destroyer";
  size: number;
}

export interface ShipsBattlefieldState {
  session_id: string;
  phase: "placement" | "battle" | "finished";
  difficulty?: number;
  difficulty_label?: string;
  my_fleet: string[][];
  enemy_waters: string[][];
  placed_ships: string[];
  unplaced_ships: UnplacedShipInfo[];
  player_ships_remaining: number;
  enemy_ships_remaining: number;
  player_sunk_ships: string[];
  enemy_sunk_ships: string[];
  player_attacks: number;
  computer_attacks: number;
  winner?: "human" | "computer" | null;
  game_over: boolean;
  last_player_result?: string | null;
  last_computer_result?: string | null;
  message?: string | null;
}
