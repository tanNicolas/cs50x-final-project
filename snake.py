import pygame, sys, random
from pygame.math import Vector2

pygame.init()

GREEN = (173, 204, 96)
DARK_GREEN = (43, 51, 24)

CELL_SIZE = 30
NUMBER_OF_CELLS = 25


class Food:
    def __init__(self, snake_body):
        self.position = self.generate_random_valid_position(snake_body)

    def draw(self):
        food_rect = pygame.Rect(
            self.position.x * CELL_SIZE,
            self.position.y * CELL_SIZE,
            CELL_SIZE,
            CELL_SIZE,
        )
        # pygame.draw.rect(
        #     screen,
        #     DARK_GREEN,
        #     food_rect,
        # )
        screen.blit(food_surface, food_rect)

    def generate_random_position(self):
        x = random.randint(0, NUMBER_OF_CELLS - 1)
        y = random.randint(0, NUMBER_OF_CELLS - 1)
        return Vector2(x, y)

    def generate_random_valid_position(self, snake_body):
        position = self.generate_random_position()
        while position in snake_body:
            position = self.generate_random_position()
        return position


class Snake:
    def __init__(self):
        self.body = [Vector2(5, 9), Vector2(6, 9), Vector2(7, 9)]
        self.direction = Vector2(1, 0)

    def draw(self):
        for cell in self.body:
            cell_rect = pygame.Rect(
                cell.x * CELL_SIZE,
                cell.y * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE,
            )
            pygame.draw.rect(screen, DARK_GREEN, cell_rect, 0, 8)

    def update(self):
        self.body = self.body[:-1]
        self.body.insert(0, self.body[0] + self.direction)


class Game:
    def __init__(self) -> None:
        self.snake = Snake()
        self.food = Food(self.snake.body)

    def draw(self):
        self.snake.draw()
        self.food.draw()

    def update(self):
        self.snake.update()

    def check_food_eaten(self):
        snake_head = self.snake.body[0]
        if snake_head == self.food.position:
            self.food.position = self.food.generate_random_valid_position(
                self.snake.body
            )
            self.snake.body.insert(
                len(self.snake.body) - 1,
                self.snake.body[len(self.snake.body) - 1],
            )


screen = pygame.display.set_mode(
    (CELL_SIZE * NUMBER_OF_CELLS, CELL_SIZE * NUMBER_OF_CELLS)
)

pygame.display.set_caption("Classic Snake")

clock = pygame.time.Clock()

food_surface = pygame.image.load("assets/food.png")
SNAKE_UPDATE = pygame.USEREVENT
pygame.time.set_timer(SNAKE_UPDATE, 100)
game = Game()

while True:
    for event in pygame.event.get():
        if event.type == SNAKE_UPDATE:
            game.snake.update()
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit(0)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game.snake.direction != Vector2(0, 1):
                game.snake.direction = Vector2(0, -1)
            elif event.key == pygame.K_DOWN and game.snake.direction != Vector2(0, -1):
                game.snake.direction = Vector2(0, 1)
            elif event.key == pygame.K_RIGHT and game.snake.direction != Vector2(-1, 0):
                game.snake.direction = Vector2(1, 0)
            elif event.key == pygame.K_LEFT and game.snake.direction != Vector2(1, 0):
                game.snake.direction = Vector2(-1, 0)

    screen.fill(GREEN)
    game.draw()
    game.check_food_eaten()
    pygame.display.update()
    clock.tick(60)
