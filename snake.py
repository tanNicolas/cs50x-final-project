import pygame, sys, random
from pygame.math import Vector2

pygame.init()

GREEN = (173, 204, 96)
DARK_GREEN = (43, 51, 24)

cell_size = 40
number_of_cells = 25


class Food:
    def __init__(self):
        self.position = self.generate_random_position()

    def draw(self):
        food_rect = pygame.Rect(
            self.position.x * cell_size,
            self.position.y * cell_size,
            cell_size,
            cell_size,
        )
        # pygame.draw.rect(
        #     screen,
        #     DARK_GREEN,
        #     food_rect,
        # )
        screen.blit(food_surface, food_rect)

    def generate_random_position(self):
        x = random.randint(0, number_of_cells - 1)
        y = random.randint(0, number_of_cells - 1)
        return Vector2(x, y)


class Snake:
    def __init__(self):
        self.body = [Vector2(5, 9), Vector2(6, 9), Vector2(7, 9)]

    def draw(self):
        for cell in self.body:
            cell_rect = pygame.Rect(
                cell.x * cell_size,
                cell.y * cell_size,
                cell_size,
                cell_size,
            )
            pygame.draw.rect(
                screen,
                DARK_GREEN,
                cell_rect,
                0,
                8
            )


screen = pygame.display.set_mode(
    (cell_size * number_of_cells, cell_size * number_of_cells)
)

pygame.display.set_caption("Classic Snake")

clock = pygame.time.Clock()

food = Food()
food_surface = pygame.image.load("assets/food.png")

snake = Snake()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit(0)

    screen.fill(GREEN)
    snake.draw()
    food.draw()
    pygame.display.update()
    clock.tick(60)
