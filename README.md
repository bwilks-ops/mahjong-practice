# mahjong-practice

Hong Kong Mahjong practice table with AI coach.

## What this gives you

This project is a **beginner-first mahjong simulator** inspired by the dramatic traditional table scenes in *Crazy Rich Asians*:

- 4-seat traditional setup (East, South, West, North)
- Wall draw + discard turn rhythm
- Bots for all opponents
- AI coach mode that explains what is happening and suggests discards for your hand
- Auto-play mode to watch a full round like a live table simulation

> Rules focus: a classic 14-tile winning shape of **4 melds + 1 pair**.

## Run it

```bash
python3 mahjong_practice.py --coach
```

### Useful options

- `--coach` → enables explanations and hand-play hints
- `--auto` → all four seats are bot-controlled (good for learning flow first)
- `--seed <n>` → reproducible wall and outcomes for repeated practice

Examples:

```bash
# Watch a full narrated simulation
python3 mahjong_practice.py --coach --auto --seed 7

# Play yourself with coach support
python3 mahjong_practice.py --coach
```

## Learning approach

Use this progression if you're brand new:

1. Watch: `--coach --auto`
2. Play with hints: `--coach`
3. Play without hints (advanced): no flags

This helps you build pattern recognition (sequences, triplets, pair planning) before speed.
