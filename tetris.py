import pygame
import random

# Initialize Pygame
pygame.init()

# Constants
BLOCK_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SCREEN_WIDTH = BLOCK_SIZE * (GRID_WIDTH + 8)
SCREEN_HEIGHT = BLOCK_SIZE * GRID_HEIGHT

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
COLORS = [
    (0, 255, 255),   # Cyan - I
    (255, 255, 0),   # Yellow - O
    (128, 0, 128),   # Purple - T
    (0, 255, 0),     # Green - S
    (255, 0, 0),     # Red - Z
    (0, 0, 255),     # Blue - J
    (255, 165, 0),   # Orange - L
]

# Tetris shapes represented as 2D arrays
# Each shape is a list of rows, where 1 indicates a filled cell
SHAPES = [
    [[1, 1, 1, 1]],              # I - horizontal line
    [[1, 1], [1, 1]],            # O - square
    [[0, 1, 0], [1, 1, 1]],      # T - T-shape
    [[0, 1, 1], [1, 1, 0]],      # S - S-shape
    [[1, 1, 0], [0, 1, 1]],      # Z - Z-shape
    [[1, 0, 0], [1, 1, 1]],      # J - J-shape
    [[0, 0, 1], [1, 1, 1]],      # L - L-shape
]


class Tetromino:
    """
    Represents a single Tetris piece (tetromino).
    Each piece has a shape, color, and position on the grid.
    """
    
    def __init__(self):
        """Initialize a new random tetromino at the top of the grid."""
        # Select a random shape
        self.shape_index = random.randint(0, len(SHAPES) - 1)
        # Create a deep copy of the shape to avoid modifying the original
        self.shape = [row[:] for row in SHAPES[self.shape_index]]
        # Assign the corresponding color
        self.color = COLORS[self.shape_index]
        # Center the piece horizontally at the top
        self.x = GRID_WIDTH // 2 - len(self.shape[0]) // 2
        self.y = 0

    def rotate(self):
        """
        Rotate the piece 90 degrees clockwise.
        Returns a new rotated shape without modifying the original.
        """
        rows = len(self.shape)
        cols = len(self.shape[0])
        # Transpose and reverse each row to rotate clockwise
        rotated = [[self.shape[rows - 1 - j][i] for j in range(rows)] for i in range(cols)]
        return rotated


class Tetris:
    """
    Main game class that handles game logic, rendering, and user input.
    """
    
    def __init__(self):
        """Initialize the game window and start a new game."""
        # Set up the display
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Tetris")
        
        # Set up timing
        self.clock = pygame.time.Clock()
        
        # Set up font for text rendering
        self.font = pygame.font.Font(None, 36)
        
        # Start a new game
        self.reset_game()

    def reset_game(self):
        """Reset all game state to start a new game."""
        # Create empty grid (None = empty cell, color tuple = filled cell)
        self.grid = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        
        # Create current and next pieces
        self.current_piece = Tetromino()
        self.next_piece = Tetromino()
        
        # Initialize score and level tracking
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        
        # Game state flags
        self.game_over = False
        
        # Timing for automatic piece falling
        self.fall_time = 0
        self.fall_speed = 500  # milliseconds between automatic drops

    def valid_move(self, piece, x, y, shape=None):
        """
        Check if a piece can be placed at the given position.
        
        Args:
            piece: The tetromino to check
            x: Target x position
            y: Target y position
            shape: Optional shape override (used for rotation checking)
        
        Returns:
            True if the move is valid, False otherwise
        """
        if shape is None:
            shape = piece.shape
        
        for row_idx, row in enumerate(shape):
            for col_idx, cell in enumerate(row):
                if cell:  # If this cell is part of the piece
                    new_x = x + col_idx
                    new_y = y + row_idx
                    
                    # Check horizontal boundaries
                    if new_x < 0 or new_x >= GRID_WIDTH:
                        return False
                    
                    # Check bottom boundary
                    if new_y >= GRID_HEIGHT:
                        return False
                    
                    # Check collision with existing pieces
                    if new_y >= 0 and self.grid[new_y][new_x] is not None:
                        return False
        
        return True

    def lock_piece(self):
        """
        Lock the current piece in place and spawn a new one.
        Called when a piece can no longer move down.
        """
        # Add the piece to the grid
        for row_idx, row in enumerate(self.current_piece.shape):
            for col_idx, cell in enumerate(row):
                if cell:
                    y = self.current_piece.y + row_idx
                    x = self.current_piece.x + col_idx
                    if y >= 0:  # Only lock cells that are on the visible grid
                        self.grid[y][x] = self.current_piece.color

        # Clear any completed lines
        self.clear_lines()
        
        # Spawn the next piece
        self.current_piece = self.next_piece
        self.next_piece = Tetromino()

        # Check for game over (new piece immediately collides)
        if not self.valid_move(self.current_piece, self.current_piece.x, self.current_piece.y):
            self.game_over = True

    def clear_lines(self):
        """
        Check for and clear any completed lines.
        Updates score, level, and fall speed accordingly.
        """
        lines_to_clear = []
        
        # Find all completed lines
        for row_idx, row in enumerate(self.grid):
            if all(cell is not None for cell in row):
                lines_to_clear.append(row_idx)

        # Remove completed lines and add empty ones at the top
        for row_idx in lines_to_clear:
            del self.grid[row_idx]
            self.grid.insert(0, [None for _ in range(GRID_WIDTH)])

        # Update score based on number of lines cleared
        lines_count = len(lines_to_clear)
        if lines_count > 0:
            self.lines_cleared += lines_count
            # Point values: 1 line = 100, 2 = 300, 3 = 500, 4 = 800 (Tetris!)
            points = [0, 100, 300, 500, 800]
            self.score += points[lines_count] * self.level
            
            # Level up every 10 lines
            self.level = self.lines_cleared // 10 + 1
            # Increase speed with each level (minimum 100ms)
            self.fall_speed = max(100, 500 - (self.level - 1) * 50)

    def drop_piece(self):
        """Instantly drop the current piece to the bottom."""
        while self.valid_move(self.current_piece, self.current_piece.x, self.current_piece.y + 1):
            self.current_piece.y += 1
        self.lock_piece()

    def draw_block(self, x, y, color, offset_x=0):
        """
        Draw a single block at the specified grid position.
        
        Args:
            x: Grid x coordinate
            y: Grid y coordinate
            color: RGB color tuple
            offset_x: Pixel offset for drawing (used for sidebar)
        """
        rect = pygame.Rect(
            offset_x + x * BLOCK_SIZE,
            y * BLOCK_SIZE,
            BLOCK_SIZE - 1,
            BLOCK_SIZE - 1
        )
        pygame.draw.rect(self.screen, color, rect)
        pygame.draw.rect(self.screen, WHITE, rect, 1)

    def draw_grid(self):
        """Draw the game grid with all locked pieces."""
        # Draw border around the playing field
        pygame.draw.rect(
            self.screen,
            WHITE,
            (0, 0, GRID_WIDTH * BLOCK_SIZE, GRID_HEIGHT * BLOCK_SIZE),
            2
        )

        # Draw all locked pieces on the grid
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x] is not None:
                    self.draw_block(x, y, self.grid[y][x])

    def draw_current_piece(self):
        """Draw the currently falling piece."""
        for row_idx, row in enumerate(self.current_piece.shape):
            for col_idx, cell in enumerate(row):
                if cell:
                    x = self.current_piece.x + col_idx
                    y = self.current_piece.y + row_idx
                    if y >= 0:  # Only draw visible cells
                        self.draw_block(x, y, self.current_piece.color)

    def draw_ghost_piece(self):
        """
        Draw a ghost (shadow) showing where the piece will land.
        This helps players see where their piece will end up.
        """
        # Find the lowest valid position
        ghost_y = self.current_piece.y
        while self.valid_move(self.current_piece, self.current_piece.x, ghost_y + 1):
            ghost_y += 1

        # Draw ghost piece as an outline
        for row_idx, row in enumerate(self.current_piece.shape):
            for col_idx, cell in enumerate(row):
                if cell:
                    x = self.current_piece.x + col_idx
                    y = ghost_y + row_idx
                    if y >= 0:
                        rect = pygame.Rect(
                            x * BLOCK_SIZE,
                            y * BLOCK_SIZE,
                            BLOCK_SIZE - 1,
                            BLOCK_SIZE - 1
                        )
                        pygame.draw.rect(self.screen, GRAY, rect, 1)

    def draw_sidebar(self):
        """Draw the sidebar with next piece preview, score, and controls."""
        sidebar_x = GRID_WIDTH * BLOCK_SIZE + 20

        # Next piece preview
        next_text = self.font.render("Next:", True, WHITE)
        self.screen.blit(next_text, (sidebar_x, 20))

        # Draw the next piece
        for row_idx, row in enumerate(self.next_piece.shape):
            for col_idx, cell in enumerate(row):
                if cell:
                    rect = pygame.Rect(
                        sidebar_x + col_idx * BLOCK_SIZE,
                        60 + row_idx * BLOCK_SIZE,
                        BLOCK_SIZE - 1,
                        BLOCK_SIZE - 1
                    )
                    pygame.draw.rect(self.screen, self.next_piece.color, rect)
                    pygame.draw.rect(self.screen, WHITE, rect, 1)

        # Score display
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (sidebar_x, 180))

        # Level display
        level_text = self.font.render(f"Level: {self.level}", True, WHITE)
        self.screen.blit(level_text, (sidebar_x, 220))

        # Lines cleared display
        lines_text = self.font.render(f"Lines: {self.lines_cleared}", True, WHITE)
        self.screen.blit(lines_text, (sidebar_x, 260))

        # Controls help
        controls = [
            "Controls:",
            "A / D - Move",
            "W - Rotate",
            "S - Soft drop",
            "Space - Hard drop",
            "R - Restart",
            "ESC - Quit"
        ]
        
        for i, text in enumerate(controls):
            control_text = self.font.render(text, True, WHITE)
            self.screen.blit(control_text, (sidebar_x, 320 + i * 30))

    def draw_game_over(self):
        """Draw the game over overlay."""
        # Create semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        # Draw game over text
        game_over_text = self.font.render("GAME OVER", True, WHITE)
        restart_text = self.font.render("Press R to restart", True, WHITE)

        # Center the text on screen
        self.screen.blit(
            game_over_text,
            (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 30)
        )
        self.screen.blit(
            restart_text,
            (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 10)
        )

    def run(self):
        """
        Main game loop.
        Handles events, updates game state, and renders each frame.
        """
        running = True

        while running:
            # Get time since last frame (for timing piece drops)
            delta_time = self.clock.tick(60)

            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.KEYDOWN:
                    # ESC to quit
                    if event.key == pygame.K_ESCAPE:
                        running = False

                    if self.game_over:
                        # Only allow restart when game is over
                        if event.key == pygame.K_r:
                            self.reset_game()
                    else:
                        # Game controls
                        if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                            # Move left
                            if self.valid_move(self.current_piece, self.current_piece.x - 1, self.current_piece.y):
                                self.current_piece.x -= 1

                        elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                            # Move right
                            if self.valid_move(self.current_piece, self.current_piece.x + 1, self.current_piece.y):
                                self.current_piece.x += 1

                        elif event.key == pygame.K_UP or event.key == pygame.K_w:
                            # Rotate piece
                            rotated = self.current_piece.rotate()
                            if self.valid_move(self.current_piece, self.current_piece.x, self.current_piece.y, rotated):
                                self.current_piece.shape = rotated

                        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                            # Soft drop (move down faster)
                            if self.valid_move(self.current_piece, self.current_piece.x, self.current_piece.y + 1):
                                self.current_piece.y += 1
                                self.score += 1  # Bonus point for soft drop

                        elif event.key == pygame.K_SPACE:
                            # Hard drop (instant drop)
                            self.drop_piece()

                        elif event.key == pygame.K_r:
                            # Restart game
                            self.reset_game()

            # Automatic piece falling
            if not self.game_over:
                self.fall_time += delta_time
                if self.fall_time >= self.fall_speed:
                    self.fall_time = 0
                    if self.valid_move(self.current_piece, self.current_piece.x, self.current_piece.y + 1):
                        self.current_piece.y += 1
                    else:
                        self.lock_piece()

            # Rendering
            self.screen.fill(BLACK)
            self.draw_grid()
            
            if not self.game_over:
                self.draw_ghost_piece()
                self.draw_current_piece()
            
            self.draw_sidebar()

            if self.game_over:
                self.draw_game_over()

            # Update the display
            pygame.display.flip()

        # Clean up
        pygame.quit()


# Entry point
if __name__ == "__main__":
    game = Tetris()
    game.run()