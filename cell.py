import pygame

CELL_SIZE = 60

BG_COLOR = (214, 234, 244)
LINE_COLOR = (0, 0, 0)
VALUE_COLOR = (0, 0, 0)
SKETCH_COLOR = (110, 110, 110)
SELECTED_COLOR = (255, 0, 0)


class Cell:
    """A single square on the Sudoku board."""

    def __init__(self, value, row, col, screen):
        self.value = value                # 0 means empty
        self.sketched_value = 0           # 0 means no sketch
        self.row = row
        self.col = col
        self.screen = screen
        self.selected = False
        self.editable = (value == 0)      # generated cells are locked

        # pygame.init() must already have been called in main
        self.value_font = pygame.font.Font(None, 48)
        self.sketch_font = pygame.font.Font(None, 28)

    def set_cell_value(self, value):
        """Setter for this cell's value."""
        self.value = value

    def set_sketched_value(self, value):
        """Setter for this cell's sketched value."""
        self.sketched_value = value

    def draw(self):
        """Draws this cell, its value or sketch, and a red outline if selected."""
        x = self.col * CELL_SIZE
        y = self.row * CELL_SIZE
        rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

        # background and thin border
        pygame.draw.rect(self.screen, BG_COLOR, rect)
        pygame.draw.rect(self.screen, LINE_COLOR, rect, 1)

        # final value, centered
        if self.value != 0:
            text = self.value_font.render(str(self.value), True, VALUE_COLOR)
            self.screen.blit(text, text.get_rect(center=rect.center))
        # sketched value, top-left corner
        elif self.sketched_value != 0:
            text = self.sketch_font.render(str(self.sketched_value), True, SKETCH_COLOR)
            self.screen.blit(text, (x + 5, y + 5))

        # selection outline
        if self.selected:
            pygame.draw.rect(self.screen, SELECTED_COLOR, rect, 3)
