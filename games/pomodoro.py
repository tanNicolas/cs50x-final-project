import pygame
from main import GameState

RED = (255, 100, 100)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (60, 60, 60)
GREEN = (41, 116, 121)


class Pomodoro(GameState):
    def __init__(self):
        super().__init__()
        self.font_xlarge = pygame.font.Font("assets/fonts/arcade.ttf", 120)
        self.font_large = pygame.font.Font("assets/fonts/arcade.ttf", 64)
        self.font_small = pygame.font.Font("assets/fonts/arcade.ttf", 40)
        self.font_emoji = pygame.font.Font("assets/fonts/segoe-ui-emoji_0.ttf", 120)
        self.timer_running = False
        self.selections = [
            {
                "text": "SHORT BREAK",
                "layout": "top_left",
                "duration": 5 * 60,
                "color": GREEN,
            },
            {
                "text": "WORK",
                "layout": "top_center",
                "duration": 25 * 60,
                "color": RED,
            },
            {
                "text": "LONG BREAK",
                "layout": "top_right",
                "duration": 15 * 60,
                "color": GREEN,
            },
            {
                "text": "START",
                "layout": "bottom_center",
                "duration": None,
                "color": None,
            },
        ]
        self.selected_index = 3
        self.current_phase = 1  # Index tracking current phase (defaults to WORK)
        self.time_remaining = self.selections[self.current_phase]["duration"]
        self.total_time = self.selections[self.current_phase]["duration"]
        self.automatic_mode = False
        self.completed_pomodoros = 0
        self.long_break_after_n_cicles = 3

        self.notification_sound = pygame.mixer.Sound("assets/sounds/pomodoro_notification.wav")

    def startup(self, persistent_data):
        self.selected_index = 3
        self.current_phase = 1
        self.time_remaining = self.selections[self.current_phase]["duration"]
        self.total_time = self.selections[self.current_phase]["duration"]
        self.timer_running = False
        self.automatic_mode = False
        self.completed_pomodoros = 0

    def draw(self, surface: pygame.surface.Surface):
        # Change background color
        bg_color = self.selections[self.current_phase]["color"]
        surface.fill(bg_color)
        cy = surface.get_rect().centery
        cx = surface.get_rect().centerx

        # Logo
        logo_text = self.font_emoji.render("🍅", True, BLACK)
        surface.blit(logo_text, logo_text.get_rect(center=(cx, 140)))

        # Progress bar
        bar_width = surface.get_rect().width - 100
        bar_height = 10
        x = 50
        y = 50
        progress = (self.time_remaining / self.total_time) if self.total_time > 0 else 0
        current_width = bar_width * progress
        pygame.draw.rect(surface, WHITE, (x, y, current_width, bar_height))

        # Clock
        minutes = int(self.time_remaining // 60)
        seconds = int(self.time_remaining % 60)
        timer_string = f"{minutes:02d}:{seconds:02d}"
        clock_text = self.font_xlarge.render(timer_string, True, WHITE)
        surface.blit(clock_text, clock_text.get_rect(center=(cx, cy + 40)))

        # Buttons
        for index, option in enumerate(self.selections):
            # Text for start/pause toggle
            text = option["text"]
            if index == 3:
                text = "PAUSE" if self.timer_running else "START"

            if self.selected_index == index:
                color = WHITE
            else:
                color = BLACK
            text_surf = self.font_small.render(text, True, color)
            # Calculate rect based on layout type
            if option["layout"] == "top_center":
                rect = text_surf.get_rect(center=(cx, cy - 90))
            elif option["layout"] == "top_left":
                rect = text_surf.get_rect(center=(cx - 250, cy - 110))
            elif option["layout"] == "top_right":
                rect = text_surf.get_rect(center=(cx + 250, cy - 110))
            else:
                rect = text_surf.get_rect(center=(cx, cy + 150))

            surface.blit(text_surf, rect)

        # Info
        if self.automatic_mode:
            rem = self.long_break_after_n_cicles - (
                self.completed_pomodoros % self.long_break_after_n_cicles
            )
            mode = f"Automatic (Long Break in {rem})"
        else:
            mode = "Manual"

        mode_text = self.font_small.render(f"Mode: {mode}", True, BLACK)
        surface.blit(mode_text, (50, surface.get_rect().height - 70))

    def handle_events(self, events: list[pygame.event.Event]):
        # Sorry for this if else hell spaghetti
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            # ESC exit
            if event.key == pygame.K_ESCAPE:
                self.next_state = "MENU"
                self.done = True
            # Arrows
            elif event.key == pygame.K_LEFT:
                self.selected_index = (self.selected_index - 1) % len(self.selections)
            elif event.key == pygame.K_RIGHT:
                self.selected_index = (self.selected_index + 1) % len(self.selections)
            # Stop
            elif event.key == pygame.K_s:
                self.timer_running = False
                self.time_remaining = self.selections[self.current_phase]["duration"]
                self.automatic_mode = False
            # [A] toggles automatic mode on or off
            elif event.key == pygame.K_a:
                self.automatic_mode = not self.automatic_mode
                if self.automatic_mode:
                    self.timer_running = True
                else:
                    self.timer_running = False
            elif event.key == pygame.K_RETURN:
                if self.selected_index == 3:
                    self.timer_running = not self.timer_running
                else:
                    self.automatic_mode = False
                    self.current_phase = self.selected_index
                    self.time_remaining = self.selections[self.current_phase][
                        "duration"
                    ]
                    self.total_time = self.time_remaining
                    self.timer_running = False

    def update(self, dt):
        if not self.timer_running:
            return

        self.time_remaining = max(0, self.time_remaining - dt)
        if self.time_remaining > 0:
            return

        self.timer_running = False
        self.notification_sound.play()

        # Handle phase completion
        if self.current_phase == 1:
            self.completed_pomodoros += 1

        # Determine next phase if in automatic mode
        if self.automatic_mode:
            if self.current_phase == 1:
                is_long = self.completed_pomodoros % self.long_break_after_n_cicles == 0
                self.current_phase = 2 if is_long else 0
            else:
                self.current_phase = 1

            self.time_remaining = self.total_time = self.selections[self.current_phase][
                "duration"
            ]
            self.timer_running = True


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
