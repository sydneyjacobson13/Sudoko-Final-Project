import pygame
import sys
from cell import CELL_SIZE, BG_COLOR
from board import Board

# screen colors and dimensions
BOARD_SIZE = CELL_SIZE * 9
BUTTON_AREA = 80
WIDTH = BOARD_SIZE
HEIGHT = BOARD_SIZE + BUTTON_AREA

TITLE_COLOR = (0, 0, 0)
BUTTON_COLOR = (255, 140, 0)
BUTTON_HOVER_COLOR = (255, 170, 60)
BUTTON_TEXT_COLOR = (255, 255, 255)

START = "start"
PLAYING = "playing"
WON = "won"
LOST = "lost"

def draw_button(screen, text, center, font, width=140, height=50):
    rect = pygame.Rect(0, 0, width, height)
    rect.center = center

    # lighten button slightly on hover
    if rect.collidepoint(pygame.mouse.get_pos()):
        color = BUTTON_HOVER_COLOR
    else:
        color = BUTTON_COLOR

    pygame.draw.rect(screen, color, rect, border_radius=8)
    label = font.render(text, True, BUTTON_TEXT_COLOR)
    screen.blit(label, label.get_rect(center=rect.center))
    return rect

def draw_start_screen(screen, title_font, sub_font, button_font):
    screen.fill(BG_COLOR)

    title = title_font.render("Welcome to Sudoku", True, TITLE_COLOR)
    screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 4)))

    sub = sub_font.render("Select Game Mode:", True, TITLE_COLOR)
    screen.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

    y = HEIGHT * 2 // 3
    easy_btn = draw_button(screen, "EASY", (WIDTH // 4, y), button_font)
    med_btn = draw_button(screen, "MEDIUM", (WIDTH // 2, y), button_font)
    hard_btn = draw_button(screen, "HARD", (WIDTH * 3 // 4, y), button_font)
    return {"easy": easy_btn, "medium": med_btn, "hard": hard_btn}


def draw_game_screen(screen, board, button_font):
    screen.fill(BG_COLOR)
    board.draw()

    y = BOARD_SIZE + BUTTON_AREA // 2
    reset_btn = draw_button(screen, "RESET", (WIDTH // 4, y), button_font)
    restart_btn = draw_button(screen, "RESTART", (WIDTH // 2, y), button_font)
    exit_btn = draw_button(screen, "EXIT", (WIDTH * 3 // 4, y), button_font)
    return {"reset": reset_btn, "restart": restart_btn, "exit": exit_btn}


def draw_end_screen(screen, won, title_font, button_font):
    screen.fill(BG_COLOR)
    if won:
        message = "Game Won!"
        button_text = "EXIT"
    else:
        message = "Game Over :("
        button_text = "RESTART"

    label = title_font.render(message, True, TITLE_COLOR)
    screen.blit(label, label.get_rect(center=(WIDTH // 2, HEIGHT // 3)))
    return draw_button(screen, button_text, (WIDTH // 2, HEIGHT * 2 // 3), button_font)



def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Sudoku")
    clock = pygame.time.Clock()

    title_font = pygame.font.Font(None, 64)
    sub_font = pygame.font.Font(None, 44)
    button_font = pygame.font.Font(None, 32)

    state = START
    board = None

    while True:
        if state == START:
            buttons = draw_start_screen(screen, title_font, sub_font, button_font)
        elif state == PLAYING:
            buttons = draw_game_screen(screen, board, button_font)
        else:
            end_button = draw_end_screen(screen, state == WON, title_font, button_font)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                x, y = event.pos

                if state == START:
                    for difficulty, rect in buttons.items():
                        if rect.collidepoint(x, y):
                            board = Board(WIDTH, BOARD_SIZE, screen, difficulty)
                            state = PLAYING

                elif state == PLAYING:
                    cell = board.click(x, y)
                    if cell is not None:
                        board.select(*cell)
                    elif buttons["reset"].collidepoint(x, y):
                        board.reset_to_original()
                    elif buttons["restart"].collidepoint(x, y):
                        board = None
                        state = START
                    elif buttons["exit"].collidepoint(x, y):
                        pygame.quit()
                        sys.exit()

                elif end_button.collidepoint(x, y):
                    if state == WON:
                        pygame.quit()
                        sys.exit()
                    board = None
                    state = START

            elif event.type == pygame.KEYDOWN and state == PLAYING:
                state = handle_game_key(board, event)
                
        elif end_button.collidepoint(x, y):
                    if state == WON:
                        pygame.quit()
                        sys.exit()
                    board = None
                    state = START

            # keyboard controls during the game
            elif event.type == pygame.KEYDOWN and state == PLAYING:
                if event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                    if board.selected is None:
                        board.select(0, 0)
                    else:
                        row = board.selected.row
                        col = board.selected.col
                        if event.key == pygame.K_UP and row > 0:
                            row -= 1
                        elif event.key == pygame.K_DOWN and row < 8:
                            row += 1
                        elif event.key == pygame.K_LEFT and col > 0:
                            col -= 1
                        elif event.key == pygame.K_RIGHT and col < 8:
                            col += 1
                        board.select(row, col)

                elif board.selected is not None:
                    if event.unicode.isdigit() and event.unicode != "0":
                        board.sketch(int(event.unicode))
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
                        val = board.selected.sketched_value
                        if val != 0 and board.selected.editable:
                            board.place_number(val)
                            board.selected.set_sketched_value(0)
                            # check win/loss once the last cell is filled
                            if board.is_full():
                                if board.check_board():
                                    state = WON
                                else:
                                    state = LOST
                    elif event.key == pygame.K_BACKSPACE or event.key == pygame.K_DELETE:
                        board.clear()

        pygame.display.flip()
        clock.tick(30)

if __name__ == "__main__":
    main()
