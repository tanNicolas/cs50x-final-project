# CS50x Final Project: Game Collection

A collection of classic games built with Python and Pygame, with an Atari retro look as final project
to [CS50x Introduction to the intellectual enterprises of computer science and the art of programming](https://cs50.harvard.edu/x/).  
You can visit a wasm browser version hosted in GitHub [here](https://tannicolas.github.io/cs50x-final-project-wasm/), thanks to [pygbag](https://pygame-web.github.io/wiki/pygbag/).

> **Specification:** <https://cs50.harvard.edu/x/project/>

## Demo

A video is **required** by the course

[![Final Project](https://img.youtube.com/vi/pmlOocSbXXA/0.jpg)](https://www.youtube.com/watch?v=pmlOocSbXXA)

## Setup & Run

```bash
git clone https://github.com/yourusername/cs50x-final-project.git
cd cs50x-final-project
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Or with [uv](https://docs.astral.sh/uv/): `uv sync` then `python main.py`.

### Run in the browser (optional)

```bash
pip install pygbag
./build_web.sh
cd build/web && python -m http.server 8000   # open http://localhost:8000
```

## Controls

| Key                   | Action                            |
| --------------------- | --------------------------------- |
| `↑` / `↓`             | Navigate menu / Move snake        |
| `←` / `→`             | Move in 2048 / Shoot in Asteroids |
| `Enter`               | Select menu option                |
| `W` / `A` / `S` / `D` | Move ship in Asteroids            |
| `Space`               | Shoot in Asteroids                |
| `R`                   | Restart game                      |
| `Esc`                 | Return to menu                    |

## Project Structure

```
cs50x-final-project/
├── main.py              # Entry point, GameState & GameManager
├── build_web.sh         # Build browser version with pygbag
├── assets/              # fonts/, images/, sounds/
└── games/               # snake.py, pomodoro.py, game2048.py, asteroids.py
```

## Design: State Machine

The game uses a [finite state machine](https://en.wikipedia.org/wiki/Finite-state_machine) so every screen (menu, game, retry) is an isolated `GameState`.

- **`GameState`** — base class with a four-step lifecycle: `startup()` (receive data from the previous state), `handle_events()`, `update(dt)`, `draw(surface)`. Each state sets `done = True` and `next_state` when it wants to leave; `cleanup()` passes persistent data forward.
- **`GameManager`** — holds all states in `state_dict` (keyed by names like `"MENU"`, `"SNAKE"`, `"ASTEROIDS_GAME"`), runs the main loop, and calls `flip_state()` on transitions.

Why it was used: it keeps each game self-contained, avoids if/else spaghetti, makes shared data (scores, options) easy to pass around, and makes adding new games or menus simple.

## Testing

Manual testing only for now; automated tests are a future addition.

## Certificate

[![cs50x-certificate](./CS50x.png)](https://cs50.harvard.edu/certificates/cb2a472f-01d0-4c35-94ad-08ad013584f7)
