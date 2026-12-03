"""
sudoku.py - Main file for the Sudoku game.

Creates the three screens of the game (game start, game in progress, and
game over / game won) and ties together the SudokuGenerator, Cell and
Board classes. Run with:  python3 sudoku.py
"""

import sys
import pygame
from cell import CELL_SIZE, BG_COLOR
from board import Board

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
    """Draws a rounded button with centered text and returns its Rect
    so the caller can check for clicks."""
    rect = pygame.Rect(0, 0, width, height)
    rect.center = center
    color = BUTTON_HOVER_COLOR if rect.collidepoint(pygame.mouse.get_pos()) else BUTTON_COLOR
    pygame.draw.rect(screen, color, rect, border_radius=8)
    label = font.render(text, True, BUTTON_TEXT_COLOR)
    screen.blit(label, label.get_rect(center=rect.center))
    return rect


def draw_text(screen, text, font, center):
    """Draws a line of text centered at the given point."""
    label = font.render(text, True, TITLE_COLOR)
    screen.blit(label, label.get_rect(center=center))


def draw_start_screen(screen, title_font, sub_font, button_font):
    """Game Start screen: title plus Easy / Medium / Hard buttons.
    Returns a dict mapping each difficulty to its button Rect."""
    screen.fill(BG_COLOR)
    draw_text(screen, "Welcome to Sudoku", title_font, (WIDTH // 2, HEIGHT // 4))
    draw_text(screen, "Select Game Mode:", sub_font, (WIDTH // 2, HEIGHT // 2))

    y = HEIGHT * 2 // 3
    return {
        "easy": draw_button(screen, "EASY", (WIDTH // 4, y), button_font),
        "medium": draw_button(screen, "MEDIUM", (WIDTH // 2, y), button_font),
        "hard": draw_button(screen, "HARD", (WIDTH * 3 // 4, y), button_font),
    }


def draw_game_screen(screen, board, button_font):
    """Game-In-Progress screen: the board plus Reset / Restart / Exit.
    Returns a dict mapping each action to its button Rect."""
    screen.fill(BG_COLOR)
    board.draw()

    y = BOARD_SIZE + BUTTON_AREA // 2
    return {
        "reset": draw_button(screen, "RESET", (WIDTH // 4, y), button_font),
        "restart": draw_button(screen, "RESTART", (WIDTH // 2, y), button_font),
        "exit": draw_button(screen, "EXIT", (WIDTH * 3 // 4, y), button_font),
    }


def draw_end_screen(screen, won, title_font, button_font):
    """Game Won screen (with an Exit button) or Game Over screen
    (with a Restart button). Returns the button's Rect."""
    screen.fill(BG_COLOR)
    message = "Game Won!" if won else "Game Over :("
    draw_text(screen, message, title_font, (WIDTH // 2, HEIGHT // 3))
    button_text = "EXIT" if won else "RESTART"
    return draw_button(screen, button_text, (WIDTH // 2, HEIGHT * 2 // 3), button_font)


def move_selection(board, key):
    """Moves the selected cell with the arrow keys, staying on the board.
    If nothing is selected yet, starts at the top-left cell."""
    if board.selected is None:
        board.select(0, 0)
        return
    row, col = board.selected.row, board.selected.col
    if key == pygame.K_UP:
        row = max(0, row - 1)
    elif key == pygame.K_DOWN:
        row = min(8, row + 1)
    elif key == pygame.K_LEFT:
        col = max(0, col - 1)
    elif key == pygame.K_RIGHT:
        col = min(8, col + 1)
    board.select(row, col)


def handle_game_key(board, event):
    """Handles a key press during the game.
    Returns WON or LOST once the board is full, otherwise PLAYING."""
    if event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
        move_selection(board, event.key)
        return PLAYING

    if board.selected is None:
        return PLAYING

    if event.unicode != "" and event.unicode in "123456789":
        board.sketch(int(event.unicode))

    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
        sketched = board.selected.sketched_value
        if sketched != 0 and board.selected.editable:
            board.place_number(sketched)
            board.selected.set_sketched_value(0)
            if board.is_full():
                return WON if board.check_board() else LOST

    elif event.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
        board.clear()

    return PLAYING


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

        pygame.display.flip()
        clock.tick(30)


if __name__ == "__main__":
    main()
