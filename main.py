import sys

import pygame


class GameState:
    """Abstract base class for all real scene states to inherit from."""

    def __init__(self):
        self.done = False  # True means leave the current state
        self.next_state = None  # The string id of the next state if transitioning
        self.persist = {}  # to carry shared data between states

    def startup(self, persistent_data):
        """Called when switching into this state."""
        self.persist = persistent_data

    def cleanup(self):
        """To pass data forward."""
        self.done: bool = False
        return self.persist

    def handle_events(self, events):
        """Handle events unique to the scene state."""
        pass

    def update(self, dt):
        """Execute state logic and physics updates."""
        pass

    def draw(self, surface):
        """Render visuals onto the screen."""
        pass


class Menu(GameState):
    """Main title screen of the project"""

    def __init__(self):
        super().__init__()

    def draw(self, surface: pygame.surface.Surface):
        surface.fill((0, 0, 0))
        font = pygame.font.Font("assets/fonts/arcade.ttf", 70)
        text = font.render("CS50x Final Project", True, (255, 255, 255))
        rect = text.get_rect(midtop=(surface.get_rect().centerx, 80))
        surface.blit(text, rect)

    def handle_events(self, events: list[pygame.event.Event]):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_r:
                self.next_state = "SNAKE_MENU"
                self.done = True
            if event.key == pygame.K_p:
                self.next_state = "POMODORO_INSTRUCTIONS"
                self.done = True
            if event.key == pygame.K_2:
                self.next_state = "2048"
                self.done = True
            if event.key == pygame.K_a:
                self.next_state = "ASTEROIDS_MENU"
                self.done = True


class GameManager:
    """Manages the main loop and coordinate state changes."""

    def __init__(self, width: int, height: int, title: str):
        pygame.init()
        icon = pygame.image.load("assets/images/gamepad_retro_icon.png")
        pygame.display.set_icon(icon)
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption(title)
        self.clock = pygame.time.Clock()
        self.running = True

        # State mapping dictionary
        self.state_dict: dict[str, GameState] = {}
        self.state_name: str | None = None
        self.state: GameState | None = None

    def setup_states(self, state_dict, start_state):
        """Loads all potential game scenes into the manager."""
        self.state_dict = state_dict
        self.state_name = start_state
        assert self.state_name  # This is just to shut pylance
        self.state = self.state_dict[self.state_name]
        self.state.startup({})

    def flip_state(self):
        """Switches from one running state to the next registered state."""
        assert self.state  # This is just to shut pylance
        previous_data = self.state.cleanup()
        self.state_name = self.state.next_state
        assert self.state_name  # This is just to shut pylance
        self.state = self.state_dict[self.state_name]
        self.state.startup(previous_data)

    def run(self):
        """The main game loop."""
        while self.running:
            # This is for frame independence
            dt = self.clock.tick(60) / 1000.0  # divided by 1000 to get seconds

            # Check events
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False

            assert self.state  # This is just to shut pylance

            # Check state transitions
            if self.state.done:
                self.flip_state()

            # Process state execution hooks
            self.state.handle_events(events)
            self.state.update(dt)
            self.state.draw(self.screen)

            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    from games.snake import SnakeGame, SnakeMenu, SnakeRetry
    from games.pomodoro import Pomodoro, PomodoroInstructions
    from games.game2048 import Game2048
    from games.asteroids import AsteroidsGame, AsteroidsMenu, AsteroidsRetry

    game = GameManager(800, 800, "CS50x Final Project")

    states = {
        "MENU": Menu(),
        "SNAKE_MENU": SnakeMenu(),
        "SNAKE": SnakeGame(),
        "SNAKE_RETRY": SnakeRetry(),
        "POMODORO_INSTRUCTIONS": PomodoroInstructions(),
        "POMODORO": Pomodoro(),
        "2048": Game2048(),
        "ASTEROIDS_MENU": AsteroidsMenu(),
        "ASTEROIDS_GAME": AsteroidsGame(),
        "ASTEROIDS_RETRY": AsteroidsRetry(),
    }
    game.setup_states(states, "MENU")
    game.run()
