import pygame
from Cell import Cell, CELL_SIZE, LINE_COLOR, SELECTED_COLOR
from sudoku_generator import generate_sudoku

REMOVED = {"easy": 30, "medium": 40, "hard": 50}

class Board:
	def __init__(self, width, height, screen, difficulty):
		self.width = width
		self.height = height
		self.screen = screen
		self.difficulty = difficulty
		self.board = generate_sudoku(9, REMOVED[difficulty.lower()])
		self.cells = [[Cell(self.board[r][c], r, c, screen) for c in range(9)] for r in range(9)]
		self.selected = None
	
	def draw(self):
		for row in self.cells:
			for cell in row:
				cell.draw()
		end = CELL_SIZE * 9
		for i in range(10):
			pos = i * CELL_SIZE
			pygame.draw.line(self.screen, LINE_COLOR, (0, pos), (end, pos), 4 if i % 3 == 0 else 1)
			pygame.draw.line(self.screen, LINE_COLOR, (pos, 0), (pos, end), 4 if i % 3 == 0 else 1)
		if self.selected:
			rect = (self.selected.col * CELL_SIZE, self.selected.row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
			pygame.draw.rect(self.screen, SELECTED_COLOR, rect, 3)
	
	
	def select(self, row, col):
		if self.selected:
			self.selected.selected = False
		self.selected = self.cells[row][col]
		self.selected.selected = True
	
	def click(self, x, y):
		end = CELL_SIZE * 9
		if 0 <= x < end and 0 <= y < end:
			return y // CELL_SIZE, x // CELL_SIZE
		return None
	
	def clear(self):
		if self.selected and self.selected.editable:
			self.selected.set_cell_value(0)
			self.selected.set_sketched_value(0)
			self.update_board()
	
	def sketch(self, value):
		if self.selected and self.selected.editable:
			self.selected.set_sketched_value(value)
	
	def place_number(self, value):
		if self.selected and self.selected.editable:
			self.selected.set_cell_value(value)
			self.update_board()
	
	def reset_to_original(self):
		for row in self.cells:
			for cell in row:
				if cell.editable:
					cell.set_cell_value(0)
					cell.set_sketched_value(0)
		self.update_board()
	
	def is_full(self):
		return self.find_empty() is None
	
	def update_board(self):
		self.board = [[cell.value for cell in row] for row in self.cells]
	
	def find_empty(self):
		for r in range(9):
			for c in range(9):
				if self.cells[r][c].value == 0:
					return r, c
		return None
	
	def check_board(self):
		self.update_board()
		digits = set(range(1, 10))
		rows = self.board
		cols = zip(*self.board)
		boxes = [[self.board[r + i][c + j] for i in range(3) for j in range(3)] for r in (0, 6, 3) for c in (0, 6, 3)]
		return all(set(group) == digits for group in [*rows, *cols, *boxes])
