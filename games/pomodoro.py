import pygame
from main import GameState

RED = (255, 100, 100)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)


class Pomodoro(GameState):
    def __init__(self):
        super().__init__()
        self.font_xlarge = pygame.font.Font("assets/fonts/arcade.ttf", 120)
        self.font_large = pygame.font.Font("assets/fonts/arcade.ttf", 64)
        self.font_small = pygame.font.Font("assets/fonts/arcade.ttf", 40)
        self.font_emoji = pygame.font.Font("assets/fonts/segoe-ui-emoji_0.ttf", 120)
        self.timer_running = False
        self.options = ["SHORT BREAK", "WORK", "LONG BREAK", "START"]
        self.selected_index = 3
        self.time_remaining = 25 * 60
        self.total_time = 25 * 60
        self.automatic_mode = False

    def startup(self, persistent_data):
        self.selected_index = 3
        self.time_remaining = 25 * 60
        self.total_time = 25 * 60
        self.timer_running = False

    def draw(self, surface: pygame.surface.Surface):
        surface.fill(RED)
        cy = surface.get_rect().centery
        cx = surface.get_rect().centerx

        # Logo
        logo_text = self.font_emoji.render("🍅", True, BLACK)
        surface.blit(logo_text, logo_text.get_rect(center=(cx, 140)))

        # Progress bar
        bar_width = 700
        bar_height = 10
        x = 50
        y = 50
        current_width = bar_width * (self.time_remaining / self.total_time)
        pygame.draw.rect(surface, WHITE, (x, y, current_width, bar_height))

        # Clock
        minutes = int(self.time_remaining // 60)
        seconds = int(self.time_remaining % 60)
        timer_string = f"{minutes:02d}:{seconds:02d}"
        clock_text = self.font_xlarge.render(timer_string, True, WHITE)
        surface.blit(clock_text, clock_text.get_rect(center=(cx, cy + 40)))

        # Short Break
        short_break_color = WHITE if 0 == self.selected_index else BLACK
        short_break_text = self.font_small.render(
            self.options[0].replace(" ", "\n"),
            True,
            short_break_color,
        )
        surface.blit(
            short_break_text,
            short_break_text.get_rect(
                center=(cx - 250, cy - 120 + 40),
            ),
        )

        # Pomodoro / Work
        pomodoro_color = WHITE if 1 == self.selected_index else BLACK
        pomodoro_text = self.font_small.render(
            self.options[1],
            True,
            pomodoro_color,
        )
        surface.blit(
            pomodoro_text,
            pomodoro_text.get_rect(center=(cx, cy - 120 + 40)),
        )

        # Long Break
        long_break_color = WHITE if 2 == self.selected_index else BLACK
        long_break_text = self.font_small.render(
            self.options[2].replace(" ", "\n"),
            True,
            long_break_color,
        )
        surface.blit(
            long_break_text,
            long_break_text.get_rect(
                center=(cx + 250, cy - 120 + 40),
            ),
        )

        # START
        start_color = WHITE if 3 == self.selected_index else BLACK
        start_text = self.font_small.render(
            self.options[3],
            True,
            start_color,
        )
        surface.blit(
            start_text,
            start_text.get_rect(center=(cx, cy + 120 + 40)),
        )

        # Info

    def handle_events(self, events: list[pygame.event.Event]):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                self.next_state = "MENU"
                self.done = True
            elif event.key == pygame.K_LEFT:
                self.selected_index = (self.selected_index - 1) % len(self.options)
            elif event.key == pygame.K_RIGHT:
                self.selected_index = (self.selected_index + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                if self.selected_index == 3:
                    self.timer_running = True
                    print(self.timer_running)

    def update(self, dt):
        if not self.timer_running:
            return
        self.time_remaining -= dt
        if self.time_remaining <= 0:
            self.time_remaining = 0
            self.timer_running = False


class PomodoroInstructions(GameState):
    def __init__(self):
        super().__init__()
        self.font_small = pygame.font.Font("assets/fonts/arcade.ttf", 44)
        self.font_large = pygame.font.Font("assets/fonts/arcade.ttf", 64)

    def draw(self, surface: pygame.surface.Surface):
        surface.fill(RED)
        cy = surface.get_rect().centery
        cx = surface.get_rect().centerx
        title_text = self.font_large.render("INSTRUCTIONS", True, BLACK)
        surface.blit(
            title_text,
            title_text.get_rect(center=(cx, cy - 300)),
        )
        instructions = [
            "[A] to toggle automatic mode",
            "Long Breaks every 3 pomodoros",
            "Or you can use it manually",
            "Side arrows to move -> <-",
            "ENTER to select",
            "[S] to stop",
            "ESC to exit",
            "Press any other key to continue",
        ]
        for i, line in enumerate(instructions):
            text_surface = self.font_small.render(f"*{line}", True, BLACK)
            line_y = (cy - 200) + (i * 50)
            surface.blit(text_surface, text_surface.get_rect(center=(cx, line_y)))

    def handle_events(self, events: list[pygame.event.Event]):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                self.next_state = "MENU"
                self.done = True
            else:
                self.next_state = "POMODORO"
                self.done = True
