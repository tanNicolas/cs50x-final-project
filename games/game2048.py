import pygame
from main import GameState
import random

WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
COLORS = {
    0: (205, 193, 180),
    2: (238, 228, 219),
    4: (238, 223, 196),
    8: (243, 178, 115),
    16: (246, 150, 92),
    32: (247, 122, 85),
    64: (248, 93, 53),
    128: (239, 206, 102),
    256: (240, 204, 82),
    512: (241, 200, 62),
    1024: (242, 197, 41),
    2048: (243, 194, 15),
}


class Game2048(GameState):
    def __init__(self):
        super().__init__()
        self.font_large = pygame.font.Font("assets/fonts/arcade.ttf", 64)
        self.font_small = pygame.font.Font("assets/fonts/arcade.ttf", 42)
        self.board = [[0] * 4 for _ in range(4)]
        self.game_over = False
        self.game_won = False
        self.cell_size = 800 / 4
        self.generate_new_number()
        self.generate_new_number()
        self.win_sound = pygame.mixer.Sound("assets/sounds/smb_world_clear.wav")
        self.loss_sound = pygame.mixer.Sound("assets/sounds/mb_touch.wav")

    def draw(self, surface: pygame.surface.Surface):
        surface.fill(WHITE)
        for i in range(4):
            for j in range(4):
                value = self.board[i][j]
                color = COLORS.get(value, COLORS[0])
                pygame.draw.rect(
                    surface,
                    color,
                    (
                        j * self.cell_size,
                        i * self.cell_size,
                        self.cell_size,
                        self.cell_size,
                    ),
                    0,
                )
                if value != 0:
                    text = self.font_large.render(str(value), True, BLACK)
                    surface.blit(
                        text,
                        text.get_rect(
                            center=(
                                j * self.cell_size + self.cell_size // 2,
                                i * self.cell_size + self.cell_size // 2,
                            )
                        ),
                    )

        # Display win/lose messages with overlay
        if self.game_won or self.game_over:
            # Semi-transparent black overlay
            overlay = pygame.Surface((800, 800), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            surface.blit(overlay, (0, 0))

            if self.game_won:
                win_text = self.font_large.render("YOU WIN!", True, (0, 128, 0))
                surface.blit(win_text, win_text.get_rect(center=(400, 360)))
                restart_text = self.font_small.render("[R] to restart", True, WHITE)
                surface.blit(restart_text, restart_text.get_rect(center=(400, 440)))
            else:
                lose_text = self.font_large.render("GAME OVER", True, RED)
                surface.blit(lose_text, lose_text.get_rect(center=(400, 360)))
                restart_text = self.font_small.render("[R] to restart", True, WHITE)
                surface.blit(restart_text, restart_text.get_rect(center=(400, 440)))

    def generate_new_number(self):
        empty = [(i, j) for i in range(4) for j in range(4) if self.board[i][j] == 0]
        if empty:
            i, j = random.choice(empty)
            self.board[i][j] = random.choice([2, 4])

    def compress(self, col_or_row: list):
        new_nums = [num for num in col_or_row if num != 0]
        col_or_row[:] = new_nums + [0] * (4 - len(new_nums))

    def merge(self, col_or_row: list):
        for i in range(3):
            if col_or_row[i] == col_or_row[i + 1] and col_or_row[i] != 0:
                col_or_row[i] *= 2
                col_or_row[i + 1] = 0

    def move_left(self):
        moved = False
        for i in range(4):
            original = self.board[i][:]
            self.compress(self.board[i])
            self.merge(self.board[i])
            self.compress(self.board[i])
            if original != self.board[i]:
                moved = True
        return moved

    def move_right(self):
        moved = False
        for i in range(4):
            original = self.board[i][:]
            self.board[i].reverse()
            self.compress(self.board[i])
            self.merge(self.board[i])
            self.compress(self.board[i])
            self.board[i].reverse()
            if original != self.board[i]:
                moved = True
        return moved

    def move_up(self):
        moved = False
        for j in range(4):
            column = [self.board[i][j] for i in range(4)]
            original = column[:]
            self.compress(column)
            self.merge(column)
            self.compress(column)
            for i in range(4):
                self.board[i][j] = column[i]
            if original != column:
                moved = True
        return moved

    def move_down(self):
        moved = False
        for j in range(4):
            column = [self.board[i][j] for i in range(4)]
            original = column[:]
            column.reverse()
            self.compress(column)
            self.merge(column)
            self.compress(column)
            column.reverse()
            for i in range(4):
                self.board[i][j] = column[i]
            if original != column:
                moved = True
        return moved

    def check_win(self):
        result = any(2048 in row for row in self.board)
        if result:
            self.win_sound.play()
        return result

    def check_loss(self):
        if any(0 in row for row in self.board):
            return False
        for i in range(4):
            for j in range(3):
                if (
                    self.board[i][j] == self.board[i][j + 1]
                    or self.board[j][i] == self.board[j + 1][i]
                ):
                    return False
        self.loss_sound.play()
        return True

    def handle_events(self, events: list[pygame.event.Event]):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                self.next_state = "MENU"
                self.done = True

            moved = False
            if event.key == pygame.K_UP:
                moved = self.move_up()
            elif event.key == pygame.K_DOWN:
                moved = self.move_down()
            elif event.key == pygame.K_LEFT:
                moved = self.move_left()
            elif event.key == pygame.K_RIGHT:
                moved = self.move_right()

            if moved:
                self.generate_new_number()
                if not self.game_over and not self.game_won:
                    self.game_won = self.check_win()
                    self.game_over = self.check_loss()

            # Restart game
            if event.key == pygame.K_r and (self.game_over or self.game_won):
                self.__init__()
