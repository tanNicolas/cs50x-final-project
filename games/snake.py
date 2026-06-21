import random

import pygame, sys
from pygame import Vector2

from main import GameState

GREEN = (148, 193, 12)
DARK_GREEN = (43, 51, 24)
WHITE, BLACK, RED = (255, 255, 255), (0, 0, 0), (255, 0, 0)

CELL_SIZE = 28
NUMBER_OF_CELLS = 25
MARGIN_OFFSET = 50


class SnakeMenu(GameState):
    def __init__(self):
        super().__init__()
        self.font_large = pygame.font.Font("assets/fonts/arcade.ttf", 64)
        self.font_small = pygame.font.Font("assets/fonts/arcade.ttf", 40)
        logo = pygame.image.load("assets/images/snake_logo.png").convert()
        self.logo = pygame.transform.scale(logo, (200, 200))
        self.title_text = self.font_large.render("SNAKE CLASSIC", True, BLACK)
        self.options = ["Easy", "Normal", "Hard", "Go Back"]
        self.selected_index = 0

    def draw(self, surface: pygame.surface.Surface):
        surface.fill(GREEN)
        cx = surface.get_rect().centerx
        logo_rect = self.logo.get_rect(center=(cx, 140))
        surface.blit(self.logo, logo_rect)
        # surface.blit(bg, (10, 10))
        surface.blit(self.title_text, self.title_text.get_rect(center=(cx, 320)))
        for i, option in enumerate(self.options):
            color = RED if i == self.selected_index else BLACK
            text_surf = self.font_small.render(option, True, color)
            surface.blit(text_surf, text_surf.get_rect(center=(cx, 400 + i * 60)))

    def handle_events(self, events: list[pygame.event.Event]):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_UP:
                self.selected_index = (self.selected_index - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_index = (self.selected_index + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                if self.selected_index == 0:
                    self.next_state = "SNAKE"
                    self.persist = {"move_delay": 0.15}
                    self.done = True
                if self.selected_index == 1:
                    self.next_state = "SNAKE"
                    self.persist = {"move_delay": 0.07}
                    self.done = True
                if self.selected_index == 2:
                    self.next_state = "SNAKE"
                    self.persist = {"move_delay": 0.03}
                    self.done = True
                elif self.selected_index == 3:
                    self.next_state = "MENU"
                    self.done = True


class Food:
    def __init__(self, snake_body):
        self.food_surface = pygame.image.load("assets/images/food.png")
        self.position = self.generate_valid_position(snake_body)

    def draw(self, screen: pygame.surface.Surface):
        food_rect = pygame.Rect(
            MARGIN_OFFSET + self.position.x * CELL_SIZE,
            MARGIN_OFFSET + self.position.y * CELL_SIZE,
            CELL_SIZE,
            CELL_SIZE,
        )
        screen.blit(self.food_surface, food_rect)

    def generate_random_position(self):
        x = random.randint(0, NUMBER_OF_CELLS - 1)
        y = random.randint(0, NUMBER_OF_CELLS - 1)
        return Vector2(x, y)

    def generate_valid_position(self, snake_body):
        while True:
            position = self.generate_random_position()
            if position not in snake_body:
                return position


class Snake:
    def __init__(self):
        self.body = [Vector2(7, 9), Vector2(6, 9), Vector2(5, 9)]
        self.direction = Vector2(1, 0)
        self.locked_direction = Vector2(1, 0)
        self.snake_visible = True
        self.is_growing = False

    def draw(self, surface: pygame.surface.Surface):
        for cell in self.body:
            cell_rect = pygame.Rect(
                MARGIN_OFFSET + cell.x * CELL_SIZE,
                MARGIN_OFFSET + cell.y * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE,
            )
            pygame.draw.rect(surface, DARK_GREEN, cell_rect, 0, 8)

    def update(self):
        self.locked_direction = self.direction
        self.body.insert(0, self.body[0] + self.direction)
        if self.is_growing:
            self.is_growing = False
        else:
            self.body.pop()


class SnakeGame(GameState):
    def __init__(self):
        super().__init__()
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.score = 0

        # Snake tick movements
        self.game_active = True
        self.move_timer = 0.0
        self.move_delay = 0.0  # This controls the ticks, it's overwriten in the startup method, it's the difficulty

        # Death blinking animation
        self.blinking = False
        self.blink_timer = 0.0
        self.blink_delay = 0.25
        self.death_animation_timer = 0.0
        self.death_duration = 1.5

        # This backup is to redraw the snake when hitting an edge or itself
        # the head was going further than the play area
        self.snake_body_back_up = list(self.snake.body)

        # Sounds
        self.food_sound = pygame.mixer.Sound("assets/sounds/snake_food.wav")
        self.collision_sound = pygame.mixer.Sound("assets/sounds/snake_dead.wav")


    def startup(self, persistent_data):
        super().startup(persistent_data)
        # Reset game state for a new round
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.score = 0
        self.game_active = True
        self.move_timer = 0.0
        self.move_delay = self.persist.get("move_delay")
        print(self.persist)
        self.blinking = False
        self.blink_timer = 0.0
        self.death_animation_timer = 0.0
        self.snake_body_back_up = list(self.snake.body)

    def handle_events(self, events: list[pygame.event.Event]):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            # Allow only perpendicular movements, without this the snake could make 180 turns
            if event.key == pygame.K_UP and self.snake.locked_direction.y != 1:
                self.snake.direction = Vector2(0, -1)
            elif event.key == pygame.K_DOWN and self.snake.locked_direction.y != -1:
                self.snake.direction = Vector2(0, 1)
            elif event.key == pygame.K_RIGHT and self.snake.locked_direction.x != -1:
                self.snake.direction = Vector2(1, 0)
            elif event.key == pygame.K_LEFT and self.snake.locked_direction.x != 1:
                self.snake.direction = Vector2(-1, 0)
            elif event.key == pygame.K_ESCAPE:
                self.next_state = "MENU"
                self.done = True

    def update(self, dt):
        if self.game_active:
            self.snake_body_back_up = list(self.snake.body)
            self.move_timer += dt
            if self.move_timer >= self.move_delay:
                self.move_timer -= self.move_delay
                self.snake.update()
                self.check_food_eaten()
                self.check_collisions()

        # Block for death animation
        if self.blinking:
            self.blink_timer += dt
            if self.blink_timer >= self.blink_delay:
                self.blink_timer -= self.blink_delay
                self.snake.snake_visible = not self.snake.snake_visible

            self.death_animation_timer += dt
            if self.death_animation_timer >= self.death_duration:
                self.blinking = False
                self.persist = self.persist | {"score": self.score}
                self.next_state = "SNAKE_RETRY"
                self.done = True

    def draw(self, surface: pygame.surface.Surface):
        surface.fill(GREEN)

        font = pygame.font.Font("assets/fonts/arcade.ttf", 40)
        score_text = font.render(f"SCORE {self.score}", True, BLACK)
        surface.blit(score_text, (16, 16))

        play_area = pygame.Rect(
            MARGIN_OFFSET,
            MARGIN_OFFSET,
            NUMBER_OF_CELLS * CELL_SIZE,
            NUMBER_OF_CELLS * CELL_SIZE,
        )
        pygame.draw.rect(surface, DARK_GREEN, play_area, 5)

        # This is needed to blink when dead
        if self.snake.snake_visible:
            self.snake.draw(surface)
        self.food.draw(surface)

    def check_food_eaten(self):
        if self.snake.body[0] == self.food.position:
            self.food_sound.play()
            self.snake.is_growing = True
            self.food.position = self.food.generate_valid_position(self.snake.body)
            self.score += 1

    def check_collisions(self):
        head = self.snake.body[0]

        edge_hit = not (0 <= head.x < NUMBER_OF_CELLS and 0 <= head.y < NUMBER_OF_CELLS)
        self_hit = head in self.snake.body[1:]

        if edge_hit or self_hit:
            self.collision_sound.play()
            self.snake.body = self.snake_body_back_up
            self.game_active = False
            self.blinking = True


class SnakeRetry(GameState):
    def __init__(self):
        super().__init__()
        self.score = 0

    def startup(self, persistent_data):
        super().startup(persistent_data)
        self.score = self.persist.get("score", 0)

    def handle_events(self, events: list[pygame.event.Event]):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_r:  # 'R' to play again
                self.next_state = "SNAKE"
                self.done = True
            elif event.key == pygame.K_m:  # 'M' to exit to menu
                self.next_state = "MENU"
                self.done = True
            elif event.key == pygame.K_ESCAPE:
                self.next_state = "MENU"
                self.done = True
            elif event.key == pygame.K_c:  # 'C' to change speed
                self.next_state = "SNAKE_MENU"
                self.done = True

    def update(self, dt):
        pass

    def draw(self, surface: pygame.surface.Surface):
        surface.fill(GREEN)

        font_large = pygame.font.Font("assets/fonts/arcade.ttf", 64)
        font_small = pygame.font.Font("assets/fonts/arcade.ttf", 54)

        title_text = font_large.render("GAME OVER", True, DARK_GREEN)
        score_text = font_small.render(f"Final Score: {self.score}", True, BLACK)
        retry_text = font_small.render("Press [R] to Retry", True, BLACK)
        change_difficulty_text = font_small.render(
            "[C] to Change Difficulty", True, BLACK
        )
        menu_text = font_small.render("[M] for Main Menu", True, BLACK)

        cx = surface.get_rect().centerx
        surface.blit(title_text, title_text.get_rect(center=(cx, 250)))
        surface.blit(score_text, score_text.get_rect(center=(cx, 320)))
        surface.blit(retry_text, retry_text.get_rect(center=(cx, 400)))
        surface.blit(
            change_difficulty_text, change_difficulty_text.get_rect(center=(cx, 440))
        )
        surface.blit(menu_text, menu_text.get_rect(center=(cx, 480)))
