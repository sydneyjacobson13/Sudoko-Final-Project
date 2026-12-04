import pygame
from cell import Cell, CELL_SIZE, LINE_COLOR, SELECTED_COLOR
from sudoku_generator import generate_sudoku

# number of cells removed for each difficulty
REMOVED = {"easy": 30, "medium": 40, "hard": 50}

class Board:
	""" initializes a 9 by 9 sudoku board with features width, height, screen, difficulty """
	def __init__(self, width, height, screen, difficulty):
		self.width = width
		self.height = height
		self.screen = screen
		self.difficulty = difficulty
		self.board = generate_sudoku(9, REMOVED[difficulty.lower()])
		self.cells = []
		for r in range(9):
			row_cells = []
			for c in range(9):
				cell_value = self.board[r][c]
				new_cell = Cell(cell_value, r, c, screen)
				row_cells.append(new_cell)
			self.cells.append(row_cells)
		self.selected = None
	
	def draw(self):
		""" draws cells, lines, and outline """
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
		""" selects a specific row and column and also deselects the previous one """
		if self.selected:
			self.selected.selected = False
		self.selected = self.cells[row][col]
		self.selected.selected = True
	
	def click(self, x, y):
		""" returns the row and column of each click on the board, or none """
		end = CELL_SIZE * 9
		if 0 <= x < end and 0 <= y < end:
			return y // CELL_SIZE, x // CELL_SIZE
		return None
	
	def clear(self):
		""" clears value and sketch of the selected cell when it's not part of the original puzzle """
		if self.selected and self.selected.editable:
			self.selected.set_cell_value(0)
			self.selected.set_sketched_value(0)
			self.update_board()
	
	def sketch(self, value):
		""" sets the sketched value on the cell """
		if self.selected and self.selected.editable:
			self.selected.set_sketched_value(value)
	
	def place_number(self, value):
		""" sets the value of the selected cell """
		if self.selected and self.selected.editable:
			self.selected.set_cell_value(value)
			self.update_board()
	
	def reset_to_original(self):
		""" clears the cells that someone can change, reverting back to the original sudoku board """
		for row in self.cells:
			for cell in row:
				if cell.editable:
					cell.set_cell_value(0)
					cell.set_sketched_value(0)
		self.update_board()
	
	def is_full(self):
		""" returns true if all cells are not empty """
		return self.find_empty() is None
	
	def update_board(self):
		""" changes and updates list based off the numbers in the cells """
		new_board = []
		for row in self.cells:
			row_numbers = []
			for cell in row:
				row_numbers.append(cell.value)
			new_board.append(row_numbers)
		self.board = new_board
	
	def find_empty(self):
		""" returns the row and column of the first empty cell """
		for r in range(9):
			for c in range(9):
				if self.cells[r][c].value == 0:
					return r, c
		return None
	
	def check_board(self):
		""" checks for a win, which is true if each row, column, and box has each number only once """
		self.update_board()
		digits = set(range(1, 10))
		rows = self.board
		cols = []
		for c in range(9):
			column = []
			for r in range(9):
				column.append(self.board[r][c])
			cols.append(column)
		boxes = []
		for r in (0, 3, 6):
			for c in (0, 3, 6):
				box = []
				for i in range(3):
					for j in range(3):
						box.append(self.board[r + i][c + j])
				boxes.append(box)
		everything = []
		for row in rows:
			everything.append(row)
		for col in cols:
			everything.append(col)
		for box in boxes:
			everything.append(box)
		for group in everything:
			if set(group) != digits:
				return False
		return True
