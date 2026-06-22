# CS50x Final Project: Game Collection

A collection of classic games built with Python and Pygame with an Atari retro look.

![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.0+-green.svg)
![CS50](https://img.shields.io/badge/CS50x-Final%20Project-orange.svg)

## Requirements

- Python 3.12 or higher
- Pygame library

## Installation

1. Clone repo:

```bash
git clone https://github.com/yourusername/cs50x-final-project.git
cd cs50x-final-project
```

2. Install dependencies using either **pip** or **uv**:

### Using pip

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Using uv

```bash
# Install uv if you haven't already (macOS/Linux)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Create venv and install dependencies
uv venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv sync
```

## How to Run

```bash
python main.py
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
├── main.py              # Main entry point and game state manager
├── pyproject.toml       # Project configuration
├── assets/
│   ├── fonts/           # Custom arcade fonts
│   ├── images/          # Game sprites and logos
│   └── sounds/          # Sound effects
└── games/
    ├── snake.py         # Snake game implementation
    ├── pomodoro.py      # Pomodoro timer
    ├── game2048.py      # 2048 puzzle game
    └── asteroids.py     # Asteroids with AI
```

## State Machine Design Pattern

This project implements a **Finite State Machine (FSM)** design pattern to manage the various game screens and transitions between them. A [state machine] (https://en.wikipedia.org/wiki/Finite-state_machine) is a programming paradigm where an application can be in one of several discrete "states," and transitions between these states are explicitly defined. This pattern was well suited because it consists of distinct games, gameplay, pause screens, game-over screens that need to flow into one another in controlled ways.

### GameState Base Class

At the core of this architecture is the abstract `GameState` class, which serves as blueprint for every screen in the application. Each state represents a single, self-contained unit of the game such as the main menu, a specific game menu to select difficulty, an instruction screen, or a retry/game-over screen.

Every `GameState` subclass implements four key methods that define the lifecycle of a state: `startup()`, `handle_events()`, `update()`, and `draw()`. The `startup()` method is invoked when entering a state and receives persistent data from the previous state—such as the player's score or selected options. The `handle_events()` method processes user input, allowing each state to respond to keyboard or mouse events independently. The `update()` method contains the core logic and physics calculations, executed every frame with delta-time support for frame-rate independence. Finally, `draw()` renders the state's visuals onto the screen.

Each state also tracks its own completion status through two important attributes: `done` which is a boolean flag that signals when the state wishes to exit, and `next_state` that is a string identifier specifying which state should follow. The `cleanup()` method handles the transition by resetting the `done` flag and returning persistent data forward to the next state.

### GameManager Class

The `GameManager` class orchestrates the entire application by maintaining a dictionary of all possible states, tracking the currently active state, and controlling the main game loop. During initialization, the manager loads all states into its `state_dict` dictionary, mapping string identifiers (like "MENU", "SNAKE", or "ASTEROIDS_GAME") to their corresponding state objects.

The `run()` method implements the classic game loop structure: it continuously processes events, checks for state transitions, and executes the active state's lifecycle methods. When a state sets its `done` flag to `True`, the manager calls `flip_state()` to handle the transition. This method calls `cleanup()` on the departing state to retrieve its data, updates the active state reference, and calls `startup()` on the new state to pass along that data.

This separation of concerns ensures that each game or menu screen only needs to focus on its own behavior—the state manager handles the complexities of coordinating between them.

### Benefits of this Architecture

The state machine pattern provides some advantages for this multi-game project.
- **Reduction of spaghetti code**: I started writing the project without a design pattern in mind, after some hours it started looking like an if-else hell (although some of that is still present). A design pattern was almost naturally needed.
- **Separation of concerns**: each game and menu operates independently without knowledge of other games.  The `persist` dictionary allows states to share data between state, such as passing a score from a completed game to a retry screen.
- **Scalability**: adding new features, such as menus or another games becomes much simpler.

## Testing

Currently only via manual testing. I still haven't studied automated test suites in pygame, will add that in the near future.
