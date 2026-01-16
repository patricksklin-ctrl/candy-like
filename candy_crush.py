#!/usr/bin/env python3
"""
Candy Crush-like Game
A simple match-3 puzzle game with swap and disappear animations.
Requires: pygame (pip install pygame)
"""

import pygame
import random
import sys
from enum import Enum
from dataclasses import dataclass
from typing import Optional, List, Tuple, Set

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 700
BOARD_SIZE = 8
CELL_SIZE = 60
BOARD_OFFSET_X = (WINDOW_WIDTH - BOARD_SIZE * CELL_SIZE) // 2
BOARD_OFFSET_Y = 100
FPS = 60

# Animation speeds
SWAP_SPEED = 8  # pixels per frame
FALL_SPEED = 12  # pixels per frame
DISAPPEAR_SPEED = 15  # alpha decrease per frame

# Colors
BACKGROUND_COLOR = (30, 30, 50)
BOARD_COLOR = (50, 50, 70)
GRID_COLOR = (70, 70, 90)
TEXT_COLOR = (255, 255, 255)
SELECTED_COLOR = (255, 255, 100)

# Candy colors (bright, candy-like colors)
CANDY_COLORS = [
    (255, 80, 80),    # Red
    (80, 255, 80),    # Green
    (80, 80, 255),    # Blue
    (255, 255, 80),   # Yellow
    (255, 80, 255),   # Purple
    (80, 255, 255),   # Cyan
]


class GameState(Enum):
    IDLE = 1
    SWAPPING = 2
    SWAP_BACK = 3
    CHECKING = 4
    DISAPPEARING = 5
    FALLING = 6
    REFILLING = 7


@dataclass
class Candy:
    color_index: int
    x: float  # Pixel position for animation
    y: float
    target_x: float
    target_y: float
    alpha: int = 255
    scale: float = 1.0

    @property
    def color(self) -> Tuple[int, int, int]:
        return CANDY_COLORS[self.color_index]


class CandyCrushGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Candy Crush")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 32)

        self.board: List[List[Optional[Candy]]] = []
        self.state = GameState.IDLE
        self.selected: Optional[Tuple[int, int]] = None
        self.swap_pos1: Optional[Tuple[int, int]] = None
        self.swap_pos2: Optional[Tuple[int, int]] = None
        self.matches: Set[Tuple[int, int]] = set()
        self.score = 0

        self.init_board()

    def init_board(self):
        """Initialize the board with random candies, avoiding initial matches."""
        self.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                # Get valid colors (no immediate matches)
                invalid_colors = set()

                # Check horizontal
                if col >= 2:
                    if (self.board[row][col-1] and self.board[row][col-2] and
                        self.board[row][col-1].color_index == self.board[row][col-2].color_index):
                        invalid_colors.add(self.board[row][col-1].color_index)

                # Check vertical
                if row >= 2:
                    if (self.board[row-1][col] and self.board[row-2][col] and
                        self.board[row-1][col].color_index == self.board[row-2][col].color_index):
                        invalid_colors.add(self.board[row-1][col].color_index)

                valid_colors = [i for i in range(len(CANDY_COLORS)) if i not in invalid_colors]
                color_index = random.choice(valid_colors)

                px, py = self.grid_to_pixel(row, col)
                self.board[row][col] = Candy(color_index, px, py, px, py)

    def grid_to_pixel(self, row: int, col: int) -> Tuple[float, float]:
        """Convert grid position to pixel position."""
        x = BOARD_OFFSET_X + col * CELL_SIZE + CELL_SIZE // 2
        y = BOARD_OFFSET_Y + row * CELL_SIZE + CELL_SIZE // 2
        return x, y

    def pixel_to_grid(self, x: int, y: int) -> Optional[Tuple[int, int]]:
        """Convert pixel position to grid position."""
        col = (x - BOARD_OFFSET_X) // CELL_SIZE
        row = (y - BOARD_OFFSET_Y) // CELL_SIZE
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            return row, col
        return None

    def are_adjacent(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> bool:
        """Check if two positions are adjacent."""
        r1, c1 = pos1
        r2, c2 = pos2
        return abs(r1 - r2) + abs(c1 - c2) == 1

    def start_swap(self, pos1: Tuple[int, int], pos2: Tuple[int, int]):
        """Start the swap animation between two candies."""
        self.swap_pos1 = pos1
        self.swap_pos2 = pos2
        self.state = GameState.SWAPPING

        r1, c1 = pos1
        r2, c2 = pos2
        candy1 = self.board[r1][c1]
        candy2 = self.board[r2][c2]

        if candy1 and candy2:
            candy1.target_x, candy1.target_y = self.grid_to_pixel(r2, c2)
            candy2.target_x, candy2.target_y = self.grid_to_pixel(r1, c1)

    def update_swap_animation(self) -> bool:
        """Update swap animation. Returns True when complete."""
        if not self.swap_pos1 or not self.swap_pos2:
            return True

        r1, c1 = self.swap_pos1
        r2, c2 = self.swap_pos2
        candy1 = self.board[r1][c1]
        candy2 = self.board[r2][c2]

        done = True

        for candy in [candy1, candy2]:
            if candy:
                dx = candy.target_x - candy.x
                dy = candy.target_y - candy.y
                dist = (dx**2 + dy**2)**0.5

                if dist > SWAP_SPEED:
                    candy.x += dx / dist * SWAP_SPEED
                    candy.y += dy / dist * SWAP_SPEED
                    done = False
                else:
                    candy.x = candy.target_x
                    candy.y = candy.target_y

        return done

    def complete_swap(self):
        """Complete the swap by updating the board array."""
        if not self.swap_pos1 or not self.swap_pos2:
            return

        r1, c1 = self.swap_pos1
        r2, c2 = self.swap_pos2
        self.board[r1][c1], self.board[r2][c2] = self.board[r2][c2], self.board[r1][c1]

    def find_matches(self) -> Set[Tuple[int, int]]:
        """Find all matching candies (3 or more in a row/column)."""
        matches = set()

        # Check horizontal matches
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE - 2):
                candy1 = self.board[row][col]
                candy2 = self.board[row][col + 1]
                candy3 = self.board[row][col + 2]

                if candy1 and candy2 and candy3:
                    if candy1.color_index == candy2.color_index == candy3.color_index:
                        matches.add((row, col))
                        matches.add((row, col + 1))
                        matches.add((row, col + 2))

        # Check vertical matches
        for row in range(BOARD_SIZE - 2):
            for col in range(BOARD_SIZE):
                candy1 = self.board[row][col]
                candy2 = self.board[row + 1][col]
                candy3 = self.board[row + 2][col]

                if candy1 and candy2 and candy3:
                    if candy1.color_index == candy2.color_index == candy3.color_index:
                        matches.add((row, col))
                        matches.add((row + 1, col))
                        matches.add((row + 2, col))

        return matches

    def start_disappear(self, matches: Set[Tuple[int, int]]):
        """Start disappear animation for matched candies."""
        self.matches = matches
        self.state = GameState.DISAPPEARING
        self.score += len(matches) * 10

    def update_disappear_animation(self) -> bool:
        """Update disappear animation. Returns True when complete."""
        done = True

        for row, col in self.matches:
            candy = self.board[row][col]
            if candy:
                candy.alpha -= DISAPPEAR_SPEED
                candy.scale = max(0, candy.scale - 0.05)
                if candy.alpha > 0:
                    done = False

        return done

    def remove_matched(self):
        """Remove matched candies from the board."""
        for row, col in self.matches:
            self.board[row][col] = None
        self.matches = set()

    def apply_gravity(self) -> bool:
        """Make candies fall down to fill empty spaces. Returns True if any candy moved."""
        moved = False

        for col in range(BOARD_SIZE):
            # Find empty spaces and move candies down
            empty_row = BOARD_SIZE - 1

            for row in range(BOARD_SIZE - 1, -1, -1):
                if self.board[row][col] is not None:
                    if row != empty_row:
                        # Move candy down
                        self.board[empty_row][col] = self.board[row][col]
                        self.board[row][col] = None

                        # Set target position for animation
                        candy = self.board[empty_row][col]
                        candy.target_x, candy.target_y = self.grid_to_pixel(empty_row, col)
                        moved = True

                    empty_row -= 1

        return moved

    def update_fall_animation(self) -> bool:
        """Update falling animation. Returns True when complete."""
        done = True

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                candy = self.board[row][col]
                if candy:
                    dy = candy.target_y - candy.y

                    if abs(dy) > FALL_SPEED:
                        candy.y += FALL_SPEED if dy > 0 else -FALL_SPEED
                        done = False
                    else:
                        candy.y = candy.target_y

        return done

    def refill_board(self) -> bool:
        """Add new candies at the top. Returns True if any candy was added."""
        added = False

        for col in range(BOARD_SIZE):
            empty_count = 0
            for row in range(BOARD_SIZE):
                if self.board[row][col] is None:
                    empty_count += 1

            # Fill empty spaces from top
            fill_row = 0
            for row in range(BOARD_SIZE):
                if self.board[row][col] is None:
                    color_index = random.randint(0, len(CANDY_COLORS) - 1)
                    px, py = self.grid_to_pixel(row, col)
                    # Start above the board for animation
                    start_y = BOARD_OFFSET_Y - (empty_count - fill_row) * CELL_SIZE
                    self.board[row][col] = Candy(color_index, px, start_y, px, py)
                    fill_row += 1
                    added = True

        return added

    def handle_click(self, pos: Tuple[int, int]):
        """Handle mouse click."""
        if self.state != GameState.IDLE:
            return

        grid_pos = self.pixel_to_grid(*pos)
        if not grid_pos:
            self.selected = None
            return

        if self.selected is None:
            self.selected = grid_pos
        elif self.selected == grid_pos:
            self.selected = None
        elif self.are_adjacent(self.selected, grid_pos):
            self.start_swap(self.selected, grid_pos)
            self.selected = None
        else:
            self.selected = grid_pos

    def update(self):
        """Update game state."""
        if self.state == GameState.SWAPPING:
            if self.update_swap_animation():
                self.complete_swap()
                matches = self.find_matches()
                if matches:
                    self.start_disappear(matches)
                else:
                    # No match, swap back
                    self.start_swap(self.swap_pos1, self.swap_pos2)
                    self.state = GameState.SWAP_BACK

        elif self.state == GameState.SWAP_BACK:
            if self.update_swap_animation():
                self.complete_swap()
                self.swap_pos1 = None
                self.swap_pos2 = None
                self.state = GameState.IDLE

        elif self.state == GameState.DISAPPEARING:
            if self.update_disappear_animation():
                self.remove_matched()
                self.apply_gravity()
                self.state = GameState.FALLING

        elif self.state == GameState.FALLING:
            if self.update_fall_animation():
                self.refill_board()
                self.state = GameState.REFILLING

        elif self.state == GameState.REFILLING:
            if self.update_fall_animation():
                # Check for new matches after refill
                matches = self.find_matches()
                if matches:
                    self.start_disappear(matches)
                else:
                    self.swap_pos1 = None
                    self.swap_pos2 = None
                    self.state = GameState.IDLE

    def draw_candy(self, candy: Candy):
        """Draw a single candy."""
        if candy.alpha <= 0:
            return

        size = int(CELL_SIZE * 0.8 * candy.scale)
        if size <= 0:
            return

        # Create candy surface with alpha
        candy_surface = pygame.Surface((size, size), pygame.SRCALPHA)

        # Draw candy (circle with highlight)
        color_with_alpha = (*candy.color, candy.alpha)
        center = size // 2
        radius = size // 2 - 2

        pygame.draw.circle(candy_surface, color_with_alpha, (center, center), radius)

        # Draw highlight
        highlight_color = (255, 255, 255, min(100, candy.alpha))
        pygame.draw.circle(candy_surface, highlight_color,
                          (center - radius // 3, center - radius // 3), radius // 3)

        # Draw border
        border_color = (0, 0, 0, candy.alpha)
        pygame.draw.circle(candy_surface, border_color, (center, center), radius, 2)

        # Blit to screen
        rect = candy_surface.get_rect(center=(int(candy.x), int(candy.y)))
        self.screen.blit(candy_surface, rect)

    def draw(self):
        """Draw the game."""
        self.screen.fill(BACKGROUND_COLOR)

        # Draw title
        title = self.font.render("Candy Crush", True, TEXT_COLOR)
        self.screen.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 20))

        # Draw score
        score_text = self.small_font.render(f"Score: {self.score}", True, TEXT_COLOR)
        self.screen.blit(score_text, (WINDOW_WIDTH // 2 - score_text.get_width() // 2, 60))

        # Draw board background
        board_rect = pygame.Rect(
            BOARD_OFFSET_X - 5, BOARD_OFFSET_Y - 5,
            BOARD_SIZE * CELL_SIZE + 10, BOARD_SIZE * CELL_SIZE + 10
        )
        pygame.draw.rect(self.screen, BOARD_COLOR, board_rect, border_radius=10)

        # Draw grid
        for row in range(BOARD_SIZE + 1):
            y = BOARD_OFFSET_Y + row * CELL_SIZE
            pygame.draw.line(self.screen, GRID_COLOR,
                           (BOARD_OFFSET_X, y),
                           (BOARD_OFFSET_X + BOARD_SIZE * CELL_SIZE, y))

        for col in range(BOARD_SIZE + 1):
            x = BOARD_OFFSET_X + col * CELL_SIZE
            pygame.draw.line(self.screen, GRID_COLOR,
                           (x, BOARD_OFFSET_Y),
                           (x, BOARD_OFFSET_Y + BOARD_SIZE * CELL_SIZE))

        # Draw selection highlight
        if self.selected:
            row, col = self.selected
            select_rect = pygame.Rect(
                BOARD_OFFSET_X + col * CELL_SIZE + 2,
                BOARD_OFFSET_Y + row * CELL_SIZE + 2,
                CELL_SIZE - 4, CELL_SIZE - 4
            )
            pygame.draw.rect(self.screen, SELECTED_COLOR, select_rect, 3, border_radius=5)

        # Draw candies
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                candy = self.board[row][col]
                if candy:
                    self.draw_candy(candy)

        # Draw instructions
        instructions = self.small_font.render("Click two adjacent candies to swap", True, (150, 150, 150))
        self.screen.blit(instructions,
                        (WINDOW_WIDTH // 2 - instructions.get_width() // 2,
                         WINDOW_HEIGHT - 40))

        pygame.display.flip()

    def run(self):
        """Main game loop."""
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        # Reset game
                        self.score = 0
                        self.selected = None
                        self.state = GameState.IDLE
                        self.init_board()

            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = CandyCrushGame()
    game.run()
