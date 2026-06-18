import pygame
from main import GameState
import pygame.freetype
import math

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
        self.options = ["SHORT BREAK", "WORK", "LONG BREAK", ">START"]
        self.selected_index = 3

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
        y = 490
        current_width = bar_width * (1)
        pygame.draw.rect(surface, (255, 255, 255), (x, y, current_width, bar_height))

        # Clock
        clock_text = self.font_xlarge.render("25:00", True, WHITE)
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
        # print(f"sb: {sb.x} {sb.y}")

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
