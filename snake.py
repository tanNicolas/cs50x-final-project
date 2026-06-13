import pygame, sys, random
from pygame.math import Vector2

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()

GREEN = (148, 193, 12)
DARK_GREEN = (43, 51, 24)

CELL_SIZE = 28
NUMBER_OF_CELLS = 25
MARGIN_OFFSET = 50


class Food:
    def __init__(self, snake_body):
        self.position = self.generate_valid_position(snake_body)

    def draw(self):
        food_rect = pygame.Rect(
            MARGIN_OFFSET + self.position.x * CELL_SIZE,
            MARGIN_OFFSET + self.position.y * CELL_SIZE,
            CELL_SIZE,
            CELL_SIZE,
        )
        screen.blit(food_surface, food_rect)

    def generate_random_position(self):
        x = random.randint(0, NUMBER_OF_CELLS - 1)
        y = random.randint(0, NUMBER_OF_CELLS - 1)
        return Vector2(x, y)

    def generate_valid_position(self, snake_body):
        position = self.generate_random_position()
        while position in snake_body:
            position = self.generate_random_position()
        return position


class Snake:
    def __init__(self):
        self.body = [Vector2(7, 9), Vector2(6, 9), Vector2(5, 9)]
        self.direction = Vector2(1, 0)
        self.is_growing = False
        self.snake_visible = False
        self.locked_lastest_direction = self.direction

    def draw(self):
        for cell in self.body:
            cell_rect = pygame.Rect(
                MARGIN_OFFSET + cell.x * CELL_SIZE,
                MARGIN_OFFSET + cell.y * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE,
            )
            pygame.draw.rect(screen, DARK_GREEN, cell_rect, 0, 8)
        self.snake_visible = True

    def go_forwards(self):
        self.body.insert(0, self.body[0] + self.direction)
        if self.is_growing:
            self.is_growing = False
        else:
            self.body = self.body[:-1]

    def blink(self):
        if not self.snake_visible:
            self.draw()


class Game:
    def __init__(self) -> None:
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.score = 0
        self.snake_body_back_up = list(self.snake.body)
        self.game_active = True

    def draw(self):
        self.snake.draw()
        self.food.draw()

    def update(self):
        self.snake.locked_lastest_direction = self.snake.direction
        self.snake_body_back_up = list(self.snake.body)
        self.snake.go_forwards()
        self.check_food_eaten()
        self.check_edge_collision()
        self.check_body_collision()

    def check_food_eaten(self):
        snake_head = self.snake.body[0]
        if snake_head == self.food.position:
            food_sound.play()
            self.snake.is_growing = True
            self.food.position = self.food.generate_valid_position(self.snake.body)
            self.score += 1
            print(f"SCORE: {self.score}")

    def check_edge_collision(self):
        snake_head = self.snake.body[0]
        if (
            snake_head.x == -1
            or snake_head.x == NUMBER_OF_CELLS
            or snake_head.y == -1
            or snake_head.y == NUMBER_OF_CELLS
        ):
            self.snake.body = game.snake_body_back_up
            pygame.time.set_timer(SNAKE_UPDATE, 0)
            self.game_active = False
            collision_sound.play()
            pygame.time.set_timer(SNAKE_DEAD, 330, 6)

    def check_body_collision(self):
        snake_head = self.snake.body[0]
        if snake_head in self.snake.body[1:]:
            self.snake.body = game.snake_body_back_up
            pygame.time.set_timer(SNAKE_UPDATE, 0)
            self.game_active = False
            collision_sound.play()
            pygame.time.set_timer(SNAKE_DEAD, 330, 6)


screen = pygame.display.set_mode(
    (
        2 * MARGIN_OFFSET + CELL_SIZE * NUMBER_OF_CELLS,
        2 * MARGIN_OFFSET + CELL_SIZE * NUMBER_OF_CELLS,
    )
)
screen = pygame.display.set_mode((800, 800))

pygame.display.set_caption("Classic Snake")

clock = pygame.time.Clock()

food_surface = pygame.image.load("assets/food.png")
SNAKE_UPDATE = pygame.USEREVENT
SNAKE_DEAD = pygame.USEREVENT + 1
pygame.time.set_timer(SNAKE_UPDATE, 55)
game = Game()
pygame.mixer.init()
collision_sound = pygame.mixer.Sound("assets/dead.wav")
food_sound = pygame.mixer.Sound("assets/food.wav")
collision_sound.set_volume(0.5)
food_sound.set_volume(0.5)
font = pygame.font.Font("assets/font.ttf")

while True:
    screen.fill(GREEN)
    score_text = font.render(f"SCORE {game.score}", True, (0, 0, 0))
    screen.blit(score_text, (20, 20))
    play_area = pygame.Rect(
        MARGIN_OFFSET,
        MARGIN_OFFSET,
        CELL_SIZE * NUMBER_OF_CELLS,
        CELL_SIZE * NUMBER_OF_CELLS,
    )
    pygame.draw.rect(screen, (0, 0, 0), play_area, 5)

    if game.game_active:
        game.draw()
    else:
        game.food.draw()
        if game.snake.snake_visible:
            game.draw()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit(0)
        if event.type == SNAKE_UPDATE:
            game.update()
        if event.type == SNAKE_DEAD:
            # Blinking snake when dead
            game.snake.snake_visible = not game.snake.snake_visible

        if event.type == pygame.KEYDOWN:
            snake_head = game.snake.body[0]
            if (
                event.key == pygame.K_UP
                and game.snake.locked_lastest_direction != Vector2(0, 1)
            ):
                game.snake.direction = Vector2(0, -1)
            elif (
                event.key == pygame.K_DOWN
                and game.snake.locked_lastest_direction != Vector2(0, -1)
            ):
                game.snake.direction = Vector2(0, 1)
            elif (
                event.key == pygame.K_RIGHT
                and game.snake.locked_lastest_direction != Vector2(-1, 0)
            ):
                game.snake.direction = Vector2(1, 0)
            elif (
                event.key == pygame.K_LEFT
                and game.snake.locked_lastest_direction != Vector2(1, 0)
            ):
                game.snake.direction = Vector2(-1, 0)

    pygame.display.update()
    clock.tick(30)
