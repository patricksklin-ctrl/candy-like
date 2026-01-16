# Candy Crush

A simple Candy Crush-like match-3 puzzle game built with Python and Pygame.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.0+-green.svg)

## Features

- 8x8 game board with 6 colorful candy types
- Smooth swap animations
- Match detection (3+ in a row/column)
- Disappearing animation with fade and shrink effects
- Gravity system - candies fall to fill gaps
- Auto-refill from top
- Chain reaction support
- Score tracking

## Installation

1. Clone the repository:
```bash
git clone https://github.com/patricksklin-ctrl/candy-like.git
cd candy-like
```

2. Install dependencies:
```bash
pip install pygame
```

3. Run the game:
```bash
python candy_crush.py
```

## How to Play

- **Click** a candy to select it (highlighted with yellow border)
- **Click** an adjacent candy to swap them
- Match 3 or more candies of the same color to score points
- Each matched candy is worth 10 points

## Controls

| Key | Action |
|-----|--------|
| Left Click | Select/Swap candies |
| R | Reset game |
| ESC | Quit |

## Requirements

- Python 3.8+
- Pygame 2.0+

## License

MIT License
