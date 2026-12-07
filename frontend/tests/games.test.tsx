import "@testing-library/jest-dom/vitest";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import HomePage from "@/app/page";
import { ShipsBattlefieldClient } from "@/components/games/ShipsBattlefieldClient";
import { ConnectFourClient } from "@/components/games/ConnectFourClient";
import { SnakeClient } from "@/components/games/SnakeClient";

describe("Games Centre Landing Page", () => {
  it("renders all seven games with play links", () => {
    render(<HomePage />);
    expect(screen.getByText("Welcome to Games Centre")).toBeInTheDocument();
    const expectedGames = [
      "Snake",
      "Game of Life",
      "Order & Chaos",
      "Connect Four",
      "Hangman",
      "Scramble",
      "Ships Battlefield",
    ];
    for (const title of expectedGames) {
      expect(screen.getByText(title)).toBeInTheDocument();
    }
  });
});

describe("ShipsBattlefieldClient", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("renders My Fleet and Enemy Waters boards and handles randomize", async () => {
    const empty10x10 = Array.from({ length: 10 }, () => Array(10).fill("water"));
    const unknown10x10 = Array.from({ length: 10 }, () => Array(10).fill("unknown"));

    const mockInitial = {
      session_id: "sess-123",
      phase: "placement",
      my_fleet: empty10x10,
      enemy_waters: unknown10x10,
      placed_ships: [],
      unplaced_ships: [{ name: "carrier", size: 5 }],
      player_ships_remaining: 0,
      enemy_ships_remaining: 5,
      player_sunk_ships: [],
      enemy_sunk_ships: [],
      player_attacks: 0,
      computer_attacks: 0,
      game_over: false,
      message: "Place your fleet on My Fleet",
    };

    const mockRandomized = {
      ...mockInitial,
      phase: "battle",
      unplaced_ships: [],
      player_ships_remaining: 5,
      message: "Fleet placed randomly! Battle phase started.",
    };

    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, json: async () => mockInitial })
      .mockResolvedValueOnce({ ok: true, json: async () => mockRandomized });

    vi.stubGlobal("fetch", fetchMock);

    render(<ShipsBattlefieldClient />);

    await waitFor(() => {
      expect(screen.getByText("Board 1 — My Fleet")).toBeInTheDocument();
      expect(screen.getByText("Board 2 — Enemy Waters")).toBeInTheDocument();
    });

    fireEvent.click(screen.getByText("Randomize Fleet"));

    await waitFor(() => {
      expect(screen.getByText("battle")).toBeInTheDocument();
    });
  });
});

describe("ConnectFourClient", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("shows error state when backend fails", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce({
        ok: false,
        status: 500,
        json: async () => ({ detail: "Backend unavailable" }),
      })
    );

    render(<ConnectFourClient />);

    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent("Backend unavailable");
    });
  });
});

describe("SnakeClient", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("steers and moves immediately when clicking a direction button", async () => {
    const empty10x10 = Array.from({ length: 10 }, () => Array(10).fill(""));
    const initial = {
      session_id: "snake-1",
      board: empty10x10,
      board_size: 10,
      score: 0,
      snake_size: 1,
      direction: "up",
      game_status: 1,
      game_over: false,
      message: "Snake game started",
    };
    const turned = { ...initial, direction: "right", message: "Direction set to right" };
    const moved = { ...turned, message: "Moved" };

    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, json: async () => initial })
      .mockResolvedValueOnce({ ok: true, json: async () => turned })
      .mockResolvedValueOnce({ ok: true, json: async () => moved });

    vi.stubGlobal("fetch", fetchMock);

    render(<SnakeClient />);

    await waitFor(() => {
      expect(screen.getByText("Right →")).toBeInTheDocument();
    });

    fireEvent.click(screen.getByText("Right →"));

    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalledTimes(3);
    });
    expect(fetchMock.mock.calls[1][0]).toContain("/api/games/snake/snake-1/direction");
    expect(fetchMock.mock.calls[2][0]).toContain("/api/games/snake/snake-1/move");
  });
});
