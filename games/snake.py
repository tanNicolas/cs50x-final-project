import pygame
import random
from pygame import Vector2
from main import GameState

GREEN = (148, 193, 12)
DARK_GREEN = (43, 51, 24)

CELL_SIZE = 28
NUMBER_OF_CELLS = 25
MARGIN_OFFSET = 50


class Food:
    def __init__(self, snake_body):
        self.food_surface = pygame.image.load("assets/food.png")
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
        self.reset()

    def reset(self):
        self.body = [Vector2(7, 9), Vector2(6, 9), Vector2(5, 9)]
        self.direction = Vector2(1, 0)
        self.locked_direction = Vector2(1, 0)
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

        # Movement Timer (seconds)
        self.move_timer = 0
        self.move_delay = 0.05

    def handle_events(self, events: list[pygame.event.Event]):
        for event in events:
            if event.type == pygame.KEYDOWN:
                # Prevent reversing into yourself using locked_direction
                if event.key == pygame.K_UP and self.snake.locked_direction != Vector2(
                    0, 1
                ):
                    self.snake.direction = Vector2(0, -1)
                elif (
                    event.key == pygame.K_DOWN
                    and self.snake.locked_direction != Vector2(0, -1)
                ):
                    self.snake.direction = Vector2(0, 1)
                elif (
                    event.key == pygame.K_RIGHT
                    and self.snake.locked_direction != Vector2(-1, 0)
                ):
                    self.snake.direction = Vector2(1, 0)
                elif (
                    event.key == pygame.K_LEFT
                    and self.snake.locked_direction != Vector2(1, 0)
                ):
                    self.snake.direction = Vector2(-1, 0)

    def update(self, dt):
        self.move_timer += dt
        if self.move_timer >= self.move_delay:
            self.move_timer -= self.move_delay

            self.snake.update()
            self.check_food_eaten()
            self.check_collisions()

    def draw(self, surface: pygame.surface.Surface):
        surface.fill(GREEN)  # Clear screen with background color

        # Score
        font = pygame.font.Font("assets/8bit_wonder.ttf")
        score_text = font.render(f"SCORE {self.score}", True, DARK_GREEN)
        surface.blit(score_text, (20, 20))


        # Draw game board boundary
        play_area = pygame.Rect(
            MARGIN_OFFSET,
            MARGIN_OFFSET,
            NUMBER_OF_CELLS * CELL_SIZE,
            NUMBER_OF_CELLS * CELL_SIZE,
        )
        pygame.draw.rect(surface, DARK_GREEN, play_area, 5)

        self.snake.draw(surface)
        self.food.draw(surface)

    def check_food_eaten(self):
        if self.snake.body[0] == self.food.position:
            self.snake.is_growing = True
            self.food.position = self.food.generate_valid_position(self.snake.body)
            self.score += 1

    def check_collisions(self):
        head = self.snake.body[0]

        # Wall collision
        if not (0 <= head.x < NUMBER_OF_CELLS and 0 <= head.y < NUMBER_OF_CELLS):
            self.reset_game()

        # Self collision
        if head in self.snake.body[1:]:
            self.reset_game()

    def reset_game(self):
        self.snake.reset()
        self.food.position = self.food.generate_valid_position(self.snake.body)
        self.score = 0
        self.move_timer = 0.0
