# Chess

A two-player chess game built with Python and Pygame. Legal moves are handled by `python-chess`.

## Setup

```bash
python3 -m pip install -r requirements.txt
python3 ChessMain.py
```

## Controls

- Click a piece, then click a highlighted square to move.
- Press **Z** to undo the last move.
- Press **R** to start a new game.
- Press **Esc** to quit.

## Tests

```bash
python3 -m unittest discover -s tests -v
```
