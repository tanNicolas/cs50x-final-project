import pygame
import sys

pygame.init()
screen = pygame.display.set_mode((800, 600))
font = pygame.font.Font(None, 50)

WHITE, BLACK, RED = (255, 255, 255), (0, 0, 0), (255, 0, 0)
state = "menu"

# Menu options
options = ["Start Game", "Options", "Quit"]
selected_index = 0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if state == "menu":
                if event.key == pygame.K_UP:
                    selected_index = (selected_index - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected_index = (selected_index + 1) % len(options)
                elif event.key == pygame.K_RETURN:
                    if selected_index == 0:
                        state = "game"
                    elif selected_index == 2:
                        pygame.quit()
                        sys.exit()

    screen.fill(WHITE)

    if state == "menu":
        for i, option in enumerate(options):
            # Highlight the selected item
            color = RED if i == selected_index else BLACK
            text_surf = font.render(option, True, color)
            screen.blit(text_surf, (300, 200 + i * 60))

    elif state == "game":
        text = font.render("In Game! Press Alt+F4/Close to exit.", True, BLACK)
        screen.blit(text, (150, 250))

    pygame.display.flip()