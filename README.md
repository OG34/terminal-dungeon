# Terminal Dungeon

A terminal-based ASCII roguelike where **Claude AI** generates every room description, enemy encounter, and story beat dynamically — no two runs are alike.

```
  ████████╗███████╗██████╗ ███╗   ███╗██╗███╗   ██╗ █████╗ ██╗
  ╚══██╔══╝██╔════╝██╔══██╗████╗ ████║██║████╗  ██║██╔══██╗██║
     ██║   █████╗  ██████╔╝██╔████╔██║██║██╔██╗ ██║███████║██║
     ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║██║╚██╗██║██╔══██║██║
     ██║   ███████╗██║  ██║██║ ╚═╝ ██║██║██║ ╚████║██║  ██║███████╗
     ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝╚══════╝
```

## Screenshot

> _Screenshot placeholder — run the game and add yours here!_
>
> ![Terminal Dungeon Screenshot](screenshot.png)

---

## Features

- **AI-generated narrative** — Claude writes unique room descriptions, enemy encounters, and inspection text every run
- **Random 5×5 dungeon** — procedurally generated map with guaranteed full connectivity
- **5 room types** — Entrance, Normal, Monster, Treasure, Exit
- **7 enemy archetypes** — Goblin through Dragon Hatchling, difficulty-scaled by depth
- **Full inventory system** — weapons, armor, and potions (up to 10 items)
- **Permadeath** — one life, every choice matters
- **Persistent high scores** — top 10 saved to `scores.txt`
- **ANSI color interface** — color-coded minimap, HP bars, and message log

## Installation

```bash
git clone https://github.com/og34/terminal-dungeon.git
cd terminal-dungeon

# Install dependencies
pip install -r requirements.txt

# Set up your API key
cp .env.example .env
# Edit .env and add your Anthropic API key
```

## Configuration

Create a `.env` file (or copy `.env.example`):

```
ANTHROPIC_API_KEY=your_api_key_here
```

Get your key at [console.anthropic.com](https://console.anthropic.com).

The game works without an API key — it falls back to built-in descriptions automatically.

## Running

```bash
python game.py
```

## Controls

| Key | Action |
|-----|--------|
| `W` | Move North |
| `S` | Move South |
| `A` | Move West |
| `D` | Move East |
| `F` | Attack enemy |
| `L` | Loot item from ground |
| `I` | Inspect room (AI description) |
| `P` | Use health potion |
| `Q` | Quit / retreat |

## Room Types

| Symbol | Type | Description |
|--------|------|-------------|
| `E` | Entrance | Starting room, always safe |
| `.` | Normal | May contain enemies or items |
| `M` | Monster | Guaranteed combat |
| `T` | Treasure | Multiple items |
| `X` | Exit | Leads deeper |

## Scoring

```
Score = Gold × 2 + Rooms Visited × 10 + Enemies Killed × 25 + Floor × 100
```

## Project Structure

```
terminal-dungeon/
├── game.py         # Main game loop & input handling
├── dungeon.py      # Map generation & room management
├── player.py       # Player stats & inventory
├── enemy.py        # Enemy templates & combat
├── claude_ai.py    # Claude API integration
├── ui.py           # ANSI terminal rendering
├── scores.py       # High score persistence
├── requirements.txt
├── .env.example
└── README.md
```

## Requirements

- Python 3.8+
- Terminal with ANSI color support (Linux/macOS native; Windows Terminal on Windows)
- Anthropic API key (optional — game works offline with fallback text)
