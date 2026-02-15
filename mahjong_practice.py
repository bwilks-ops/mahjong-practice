#!/usr/bin/env python3
"""Beginner-friendly Hong Kong Mahjong practice simulator.

This is an educational simulator inspired by the dramatic table style in
"Crazy Rich Asians" while staying respectful of traditional mahjong flow.
It focuses on:
- 4-player table with East/South/West/North seats
- Wall draw/discard rhythm
- AI bots for opponents
- Optional AI coach explanations and move suggestions
"""

from __future__ import annotations

import argparse
import random
from collections import Counter
from dataclasses import dataclass, field
from typing import Iterable

SEATS = ["East", "South", "West", "North"]
SUITS = ["Dots", "Bamboo", "Characters"]
WINDS = ["East", "South", "West", "North"]
DRAGONS = ["Red", "Green", "White"]


@dataclass(frozen=True)
class Tile:
    kind: str
    rank: int | None = None
    suit: str | None = None

    def short(self) -> str:
        if self.kind == "suited":
            return f"{self.rank}{self.suit[0]}"
        return self.suit[0]

    def name(self) -> str:
        if self.kind == "suited":
            return f"{self.rank} of {self.suit}"
        return self.suit

    def sort_key(self) -> tuple[int, int, str]:
        if self.kind == "suited":
            return (SUITS.index(self.suit), self.rank, "")
        group = 3 if self.suit in WINDS else 4
        index = (WINDS.index(self.suit) if self.suit in WINDS else DRAGONS.index(self.suit))
        return (group, index, self.suit)


@dataclass
class Player:
    name: str
    is_human: bool
    hand: list[Tile] = field(default_factory=list)
    discards: list[Tile] = field(default_factory=list)

    def draw(self, tile: Tile) -> None:
        self.hand.append(tile)
        self.hand.sort(key=lambda t: t.sort_key())

    def remove_tile(self, tile: Tile) -> None:
        self.hand.remove(tile)


def build_wall() -> list[Tile]:
    wall: list[Tile] = []
    for suit in SUITS:
        for rank in range(1, 10):
            wall.extend([Tile("suited", rank=rank, suit=suit) for _ in range(4)])
    for honor in WINDS + DRAGONS:
        wall.extend([Tile("honor", suit=honor) for _ in range(4)])
    random.shuffle(wall)
    return wall


def format_hand(hand: Iterable[Tile]) -> str:
    sorted_hand = sorted(hand, key=lambda t: t.sort_key())
    return " ".join(tile.short() for tile in sorted_hand)


def tile_counts(hand: list[Tile]) -> Counter:
    return Counter(hand)


def can_form_melds(tiles: list[Tile]) -> bool:
    if not tiles:
        return True
    counts = tile_counts(tiles)
    first = min(counts, key=lambda t: t.sort_key())

    # Try pung
    if counts[first] >= 3:
        rem = tiles.copy()
        for _ in range(3):
            rem.remove(first)
        if can_form_melds(rem):
            return True

    # Try chow for suited tiles
    if first.kind == "suited" and first.rank <= 7:
        second = Tile("suited", rank=first.rank + 1, suit=first.suit)
        third = Tile("suited", rank=first.rank + 2, suit=first.suit)
        if second in counts and third in counts:
            rem = tiles.copy()
            rem.remove(first)
            rem.remove(second)
            rem.remove(third)
            if can_form_melds(rem):
                return True
    return False


def is_standard_win(hand: list[Tile]) -> bool:
    if len(hand) % 3 != 2:
        return False
    counts = tile_counts(hand)
    for tile, cnt in list(counts.items()):
        if cnt >= 2:
            rem = hand.copy()
            rem.remove(tile)
            rem.remove(tile)
            if can_form_melds(rem):
                return True
    return False


def best_discard_for_progress(hand: list[Tile]) -> tuple[Tile, int]:
    # Simple distance-to-ready heuristic.
    best_tile = hand[0]
    best_score = 10**9
    for idx, candidate in enumerate(hand):
        remaining = hand[:idx] + hand[idx + 1 :]
        score = hand_progress_score(remaining)
        if score < best_score:
            best_score = score
            best_tile = candidate
    return best_tile, best_score


def hand_progress_score(hand_13: list[Tile]) -> int:
    # Lower score is better. Not exact shanten, but beginner-friendly.
    counts = tile_counts(hand_13)
    score = 0

    # Reward pairs and triplets.
    for cnt in counts.values():
        if cnt >= 3:
            score -= 4
        elif cnt == 2:
            score -= 2

    # Reward near-sequences.
    suited_by_suit: dict[str, list[int]] = {s: [] for s in SUITS}
    for tile in hand_13:
        if tile.kind == "suited":
            suited_by_suit[tile.suit].append(tile.rank)
    for suit, ranks in suited_by_suit.items():
        rank_counts = Counter(ranks)
        for r in range(1, 10):
            if rank_counts[r] and rank_counts[r + 1]:
                score -= 1
            if r <= 7 and rank_counts[r] and rank_counts[r + 2]:
                score -= 1

    # Penalize isolated honors.
    for tile, cnt in counts.items():
        if tile.kind == "honor" and cnt == 1:
            score += 2

    return score


def explain_table_setup() -> str:
    return (
        "Traditional table flow: four seats (East, South, West, North), each with 13 tiles. "
        "Players draw from the wall, then discard one tile. First complete hand with "
        "4 melds + 1 pair wins. East is dealer for this round."
    )


def coach_intro() -> str:
    return (
        "Coach: Think in patterns, not single tiles. You are aiming for four groups "
        "(triplets or sequences) plus one pair. Keep flexible tiles and discard "
        "isolated honors unless they can form a pair/triplet."
    )


def choose_human_discard(player: Player, coach_mode: bool) -> Tile:
    while True:
        print(f"\nYour hand: {format_hand(player.hand)}")
        if coach_mode:
            suggestion, score = best_discard_for_progress(player.hand)
            print(
                f"Coach hint: Consider discarding {suggestion.name()} "
                f"(hand-shape score {score}, lower is better)."
            )
        choice = input("Choose tile index to discard (1-based), or 'h' to view tiles with names: ").strip()
        if choice.lower() == "h":
            for i, tile in enumerate(player.hand, 1):
                print(f"{i:>2}. {tile.name()} ({tile.short()})")
            continue
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(player.hand):
                return player.hand[idx - 1]
        print("Invalid input. Try again.")


def choose_bot_discard(player: Player) -> Tile:
    discard, _ = best_discard_for_progress(player.hand)
    return discard


def run_round(coach_mode: bool, auto_play: bool) -> None:
    wall = build_wall()
    players = [
        Player("You", is_human=not auto_play),
        Player("Bot South", is_human=False),
        Player("Bot West", is_human=False),
        Player("Bot North", is_human=False),
    ]

    for _ in range(13):
        for player in players:
            player.draw(wall.pop())

    print("\n=== Hong Kong Mahjong Practice Table ===")
    print(explain_table_setup())
    if coach_mode:
        print(coach_intro())

    turn = 0
    winner: Player | None = None

    while wall and winner is None:
        current = players[turn % 4]
        drawn = wall.pop()
        current.draw(drawn)

        print(f"\n{current.name} draws a tile from the wall. ({len(wall)} tiles left)")
        if current.is_human:
            print(f"You drew: {drawn.name()} [{drawn.short()}]")
        elif coach_mode:
            print(f"Coach: {current.name} drew secretly; watch what they discard for clues.")

        if is_standard_win(current.hand):
            winner = current
            break

        if current.is_human:
            discard = choose_human_discard(current, coach_mode)
        else:
            discard = choose_bot_discard(current)
            if coach_mode:
                print(
                    f"Coach read: {current.name} discards {discard.name()} [{discard.short()}], "
                    "likely trimming isolated tiles."
                )

        current.remove_tile(discard)
        current.discards.append(discard)
        print(f"{current.name} discards {discard.short()}.")

        if coach_mode and current.is_human:
            best, score = best_discard_for_progress(current.hand)
            print(
                "Coach follow-up: Nice tempo. Next turn, try keeping connected tiles. "
                f"Current recommended future discard: {best.name()} (score {score})."
            )

        turn += 1

    print("\n=== Round Result ===")
    if winner:
        print(f"Winner: {winner.name} with a complete hand!")
        if winner.is_human and coach_mode:
            print("Coach: Beautiful! You completed 4 melds + 1 pair, classic mahjong finish.")
    else:
        print("No winner before wall exhaustion: this is a draw (washout hand).")

    print("\nFinal visible discards:")
    for player in players:
        discs = " ".join(t.short() for t in player.discards) or "(none)"
        print(f"- {player.name}: {discs}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Beginner-friendly Hong Kong Mahjong simulator")
    parser.add_argument("--coach", action="store_true", help="Enable AI coach explanations and hints")
    parser.add_argument(
        "--auto",
        action="store_true",
        help="Autoplay all seats (useful for watching a full simulated round)",
    )
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducible rounds")
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    run_round(coach_mode=args.coach, auto_play=args.auto)


if __name__ == "__main__":
    main()
