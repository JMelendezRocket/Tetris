"""
Tetris GUI Client - Pygame Version
A graphical desktop interface that connects to the existing backend server
Uses Pygame for smooth graphics and animations
"""
import pygame
import sys
import math
import requests
from socketio import Client
import threading
import time

# Server configuration
SERVER_URL = 'http://localhost:5000'

# Window dimensions
WINDOW_WIDTH = 650
WINDOW_HEIGHT = 600
BOARD_WIDTH = 10
BOARD_HEIGHT = 20
BLOCK_SIZE = 25

# UI Layout - Perfectly centered game board
# Board (250) centered at 325 = starts at 200, ends at 450
# Right panels (120) at 480 (30px spacing from board), ends at 600 (30px margin from edge)
GAME_BOARD_X = 200  # Perfectly centered: (650 - 250) / 2 = 200
GAME_BOARD_Y = 60
NEXT_PIECE_X = 480  # 200 + 250 + 30 = 480
NEXT_PIECE_Y = 60
HOLD_PIECE_X = 30  # Left side panel (independent of centering)
HOLD_PIECE_Y = 60
SCORE_PANEL_X = 480  # Align with next piece panel
SCORE_PANEL_Y = 210

# Color palette - Pastel Beach Theme (7 unique colors)
COLORS = {
    'I': (139, 207, 229),  # Bright turquoise/cyan
    'O': (255, 182, 193),  # Soft pink
    'T': (255, 192, 203),  # Light pink
    'S': (176, 196, 222),  # Light steel blue
    'Z': (230, 190, 138),  # Peach/sandy
    'J': (221, 160, 221),  # Plum/lavender
    'L': (255, 222, 89)    # Soft yellow
}

# Theme configurations
THEMES = {
    'dark': {
        'bg': (20, 20, 35),
        'grid': (60, 60, 80),
        'text': (255, 255, 255),
        'panel_bg': (35, 35, 55),
        'button': (100, 100, 150),
        'button_hover': (130, 130, 180),
        'input_box': (60, 60, 90),
        'input_box_active': (80, 80, 110)
    },
    'light': {
        'bg': (255, 250, 240),  # Lighter background (floral white)
        'grid': (150, 150, 180),  # Darker grid for visibility
        'text': (50, 30, 80),  # Darker purple text
        'panel_bg': (245, 240, 255),  # Light lavender panels
        'button': (200, 180, 220),  # Light purple buttons
        'button_hover': (180, 160, 200),  # Darker purple on hover
        'input_box': (235, 230, 245),  # Very light purple input
        'input_box_active': (220, 210, 240)  # Slightly darker when active
    }
}

# UI Colors - will be updated based on theme
BG_COLOR = (20, 20, 35)
GRID_COLOR = (60, 60, 80)
TEXT_COLOR = (255, 255, 255)
PANEL_BG = (35, 35, 55)
BUTTON_COLOR = (100, 100, 150)
BUTTON_HOVER = (130, 130, 180)
INPUT_BOX_COLOR = (60, 60, 90)
INPUT_BOX_ACTIVE = (80, 80, 110)


class Button:
    """Simple button class for menu interactions"""
    def __init__(self, x, y, width, height, text, callback):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.hovered = False
    
    def draw(self, screen, font):
        color = BUTTON_HOVER if self.hovered else BUTTON_COLOR
        pygame.draw.rect(screen, color, self.rect, border_radius=5)
        pygame.draw.rect(screen, TEXT_COLOR, self.rect, 2, border_radius=5)
        
        text_surf = font.render(self.text, True, TEXT_COLOR)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.hovered and event.button == 1:
                self.callback()
                return True
        return False


class TextInput:
    """Text input box for initials"""
    def __init__(self, x, y, width, height, max_length=3):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = ""
        self.max_length = max_length
        self.active = True
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                return True  # Submit
            elif len(self.text) < self.max_length:
                # Only allow letters and numbers
                if event.unicode.isalnum():
                    self.text += event.unicode.upper()
        return False
    
    def draw(self, screen, font):
        # Draw box
        color = INPUT_BOX_ACTIVE if self.active else INPUT_BOX_COLOR
        pygame.draw.rect(screen, color, self.rect, border_radius=5)
        pygame.draw.rect(screen, TEXT_COLOR, self.rect, 2, border_radius=5)
        
        # Draw text
        text_surf = font.render(self.text, True, TEXT_COLOR)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
        
        # Draw cursor if active
        if self.active and len(self.text) < self.max_length:
            cursor_x = text_rect.right + 5
            cursor_y = self.rect.centery
            pygame.draw.line(screen, TEXT_COLOR, 
                           (cursor_x, cursor_y - 10), 
                           (cursor_x, cursor_y + 10), 2)

class TetrisGUIClient:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Tetris - Next Gen Edition")
        self.clock = pygame.time.Clock()
        
        # Fonts
        self.title_font = pygame.font.Font(None, 48)
        self.normal_font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        
        # Background image
        try:
            self.background_image = pygame.image.load('assets/background.png')
            self.background_image = pygame.transform.scale(self.background_image, (WINDOW_WIDTH, WINDOW_HEIGHT))
        except (pygame.error, FileNotFoundError) as e:
            self.background_image = None
            print(f"Warning: Could not load background image: {e}")
        
        # Socket connection
        self.socket = Client()
        self.game_id = 'player1'
        self.game_state = None
        self.is_playing = False
        self.game_over_shown = False
        self.lock = threading.Lock()
        
        # Screen state
        self.current_screen = 'home'  # 'home', 'game', 'high_scores', 'key_bindings', 'enter_initials'
        self.show_pause = False
        
        # Theme
        self.current_theme = 'dark'  # 'dark' or 'light'
        self.update_theme_colors()
        
        # High score entry
        self.entering_initials = False
        self.initials_input = None
        self.final_score_for_entry = 0
        
        # Gravity system - pieces fall automatically
        self.gravity_timer = 0  # Tracks time since last automatic fall
        self.last_gravity_time = time.time()
        
        # Soft drop tracking
        self.soft_drop_active = False  # Track if down key is held
        self.soft_drop_speed = 0.05  # Much faster fall speed when holding down (50ms)
        
        # Key bindings
        self.key_bindings = {
            'left': pygame.K_LEFT,
            'right': pygame.K_RIGHT,
            'down': pygame.K_DOWN,
            'rotate': pygame.K_UP,
            'hard_drop': pygame.K_RETURN,
            'hold': pygame.K_c,
            'pause': pygame.K_ESCAPE
        }
        
        # Key binding customization
        self.waiting_for_key = None  # Which binding is being changed
        self.key_buttons = {}  # Buttons for each key binding
        
        # High scores
        self.high_scores = []
        
        # Buttons
        self.buttons = {}
        self.create_buttons()
        
        # Setup socket
        self.setup_socket()
        self.connect()
        
        self.running = True
    
    def create_buttons(self):
        """Create buttons for different screens"""
        # Home screen buttons - centered at (650-200)/2 = 225
        self.buttons['home'] = [
            Button(225, 200, 200, 50, "Start Game", self.start_game),
            Button(225, 270, 200, 50, "High Scores", self.show_high_scores),
            Button(225, 340, 200, 50, "Key Bindings", self.show_key_bindings),
            Button(225, 410, 200, 50, "Quit", self.quit_game)
        ]
        
        # Game over buttons - centered side by side
        self.buttons['game_over'] = [
            Button(200, 350, 120, 40, "Play Again", self.reset_game),
            Button(330, 350, 120, 40, "Main Menu", self.return_to_home)
        ]
        
        # Pause menu buttons - centered
        self.buttons['pause'] = [
            Button(225, 250, 200, 50, "Resume", self.toggle_pause),
            Button(225, 320, 200, 50, "Main Menu", self.return_to_home)
        ]
        
        # In-game pause button (appears during gameplay)
        self.buttons['game_active'] = [
            Button(490, 470, 120, 35, "Pause", self.toggle_pause)
        ]
        
        # High scores back button - centered
        self.buttons['high_scores'] = [
            Button(225, 500, 200, 50, "Back", self.return_to_home)
        ]
        
        # Key bindings back button - centered
        self.buttons['key_bindings'] = [
            Button(225, 500, 200, 50, "Back", self.return_to_home)
        ]
        
        # Enter initials buttons
        self.buttons['enter_initials'] = [
            Button(225, 400, 200, 50, "Submit", self.submit_high_score),
            Button(225, 470, 200, 50, "Skip", self.return_to_home)
        ]
    
    def setup_socket(self):
        """Setup socket.io event handlers"""
        @self.socket.on('connect')
        def on_connect():
            print("Connected to server")
        
        @self.socket.on('game_update')
        def on_game_update(data):
            with self.lock:
                self.game_state = data
                if data.get('game_over') and self.is_playing and not self.game_over_shown:
                    self.is_playing = False
                    self.game_over_shown = True
                    # Check if score qualifies for high scores
                    self.check_high_score_entry(data.get('score', 0))
        
        @self.socket.on('error')
        def on_error(data):
            print(f"Socket error: {data}")
    
    def connect(self):
        """Connect to the backend server"""
        try:
            self.socket.connect(SERVER_URL, wait_timeout=5)
            return True
        except Exception as e:
            print(f"Failed to connect: {e}")
            return False
    
    def start_game(self):
        """Start a new game"""
        if not self.socket.connected:
            print("Error: Not connected to server")
            return
        
        self.socket.emit('start_game', {'game_id': self.game_id})
        self.is_playing = True
        self.game_over_shown = False
        self.current_screen = 'game'
        self.show_pause = False
        # Reset gravity timer for new game
        self.last_gravity_time = time.time()
    
    def reset_game(self):
        """Reset the current game"""
        if not self.socket.connected:
            print("Error: Not connected to server")
            return
        
        self.socket.emit('reset', {'game_id': self.game_id})
        self.is_playing = True
        self.game_over_shown = False
        self.current_screen = 'game'
        self.show_pause = False
        # Reset gravity timer for new game
        self.last_gravity_time = time.time()
    
    def return_to_home(self):
        """Return to home screen"""
        self.current_screen = 'home'
        self.is_playing = False
        self.show_pause = False
        self.game_over_shown = False
    
    def toggle_pause(self):
        """Toggle pause state"""
        self.show_pause = not self.show_pause
    
    def toggle_theme(self):
        """Toggle between light and dark themes"""
        self.current_theme = 'light' if self.current_theme == 'dark' else 'dark'
        self.update_theme_colors()
    
    def update_theme_colors(self):
        """Update global color variables based on current theme"""
        global BG_COLOR, GRID_COLOR, TEXT_COLOR, PANEL_BG, BUTTON_COLOR, BUTTON_HOVER, INPUT_BOX_COLOR, INPUT_BOX_ACTIVE
        theme = THEMES[self.current_theme]
        BG_COLOR = theme['bg']
        GRID_COLOR = theme['grid']
        TEXT_COLOR = theme['text']
        PANEL_BG = theme['panel_bg']
        BUTTON_COLOR = theme['button']
        BUTTON_HOVER = theme['button_hover']
        INPUT_BOX_COLOR = theme['input_box']
        INPUT_BOX_ACTIVE = theme['input_box_active']
    
    def draw_background(self):
        """Draw background image or fallback to solid color"""
        if self.background_image:
            self.screen.blit(self.background_image, (0, 0))
            
            # Apply lightening overlay for light mode
            if self.current_theme == 'light':
                overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
                overlay.set_alpha(180)  # Semi-transparent white
                overlay.fill((255, 255, 255))
                self.screen.blit(overlay, (0, 0))
        else:
            self.screen.fill(BG_COLOR)
    
    def show_high_scores(self):
        """Show high scores screen"""
        self.fetch_high_scores()
        self.current_screen = 'high_scores'
    
    def show_key_bindings(self):
        """Show key bindings screen"""
        self.current_screen = 'key_bindings'
    
    def start_key_rebind(self, action):
        """Start waiting for a new key for the specified action"""
        self.waiting_for_key = action
    
    def set_key_binding(self, action, key):
        """Set a new key binding for the specified action"""
        self.key_bindings[action] = key
        self.waiting_for_key = None
    
    def quit_game(self):
        """Quit the application"""
        self.running = False
    
    def check_high_score_entry(self, score):
        """Check if score qualifies for high scores and show entry if it does"""
        # Always ask for initials when game ends
        self.entering_initials = True
        self.final_score_for_entry = score
        self.initials_input = TextInput(225, 300, 200, 50, max_length=3)
    
    def submit_high_score(self):
        """Submit high score with initials"""
        if self.initials_input and len(self.initials_input.text) > 0:
            try:
                data = {
                    'initials': self.initials_input.text,
                    'score': self.final_score_for_entry
                }
                response = requests.post(f'{SERVER_URL}/api/high_scores', json=data, timeout=2)
                if response.status_code == 200:
                    print(f"High score submitted: {self.initials_input.text} - {self.final_score_for_entry}")
            except Exception as e:
                print(f"Error submitting high score: {e}")
        
        self.entering_initials = False
        self.initials_input = None
        self.return_to_home()
    
    def fetch_high_scores(self):
        """Fetch high scores from server"""
        try:
            response = requests.get(f'{SERVER_URL}/api/high_scores', timeout=2)
            if response.status_code == 200:
                data = response.json()
                # Backend returns {'high_scores': [...]}
                if isinstance(data, dict) and 'high_scores' in data:
                    self.high_scores = data['high_scores']
                elif isinstance(data, list):
                    self.high_scores = data
                else:
                    self.high_scores = []
            else:
                self.high_scores = []
        except requests.exceptions.ConnectionError:
            print("Error: Cannot connect to server to fetch high scores")
            self.high_scores = []
        except requests.exceptions.Timeout:
            print("Error: Server timeout while fetching high scores")
            self.high_scores = []
        except Exception as e:
            print(f"Error fetching high scores: {e}")
            self.high_scores = []
    
    def move(self, action):
        """Send move action to server"""
        if not self.socket.connected:
            return
        
        with self.lock:
            if self.is_playing and self.game_state and not self.game_state.get('game_over'):
                self.socket.emit('move', {'game_id': self.game_id, 'action': action})
    
    def get_fall_speed(self):
        """Calculate fall speed based on current level
        Returns delay in seconds between automatic falls
        Higher levels = faster falling"""
        with self.lock:
            if not self.game_state:
                return 1.0  # Default: 1 second per fall
            
            level = self.game_state.get('level', 1)
        
        # If soft drop is active, use the faster soft drop speed
        if self.soft_drop_active:
            return self.soft_drop_speed
        
        # Formula: starts at 1 second for level 1, decreases by 0.05 per level
        # Minimum speed of 0.1 seconds (level 18+)
        fall_delay = max(0.1, 1.0 - (level - 1) * 0.05)
        return fall_delay
    
    def apply_gravity(self):
        """Automatically move piece down based on current level"""
        if not self.is_playing or self.show_pause:
            return
        
        with self.lock:
            if not self.game_state or self.game_state.get('game_over'):
                return
        
        current_time = time.time()
        time_elapsed = current_time - self.last_gravity_time
        
        # Check if enough time has passed for gravity to apply
        if time_elapsed >= self.get_fall_speed():
            self.move('down')
            self.last_gravity_time = current_time
    
    def handle_input(self):
        """Handle keyboard input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            
            # Handle button clicks
            if self.current_screen == 'home':
                # Handle theme toggle button
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if hasattr(self, 'theme_button_rect') and self.theme_button_rect.collidepoint(event.pos):
                        self.toggle_theme()
                
                for button in self.buttons['home']:
                    button.handle_event(event)
            elif self.current_screen == 'high_scores':
                for button in self.buttons['high_scores']:
                    button.handle_event(event)
            elif self.current_screen == 'key_bindings':
                # Handle key binding customization
                if self.waiting_for_key:
                    if event.type == pygame.KEYDOWN:
                        # Set the new key binding
                        self.set_key_binding(self.waiting_for_key, event.key)
                else:
                    # Handle button clicks for key binding buttons
                    for button in self.key_buttons.values():
                        button.handle_event(event)
                    for button in self.buttons['key_bindings']:
                        button.handle_event(event)
            elif self.entering_initials:
                # Handle initials entry
                if self.initials_input:
                    if self.initials_input.handle_event(event):
                        self.submit_high_score()
                for button in self.buttons['enter_initials']:
                    button.handle_event(event)
            elif self.current_screen == 'game':
                if self.show_pause:
                    for button in self.buttons['pause']:
                        button.handle_event(event)
                else:
                    # Check game over state with lock
                    with self.lock:
                        game_over = self.game_state.get('game_over', False) if self.game_state else False
                    
                    if game_over:
                        for button in self.buttons['game_over']:
                            button.handle_event(event)
                    else:
                        # Handle in-game pause button during active gameplay
                        for button in self.buttons['game_active']:
                            button.handle_event(event)
            
            # Game controls
            if event.type == pygame.KEYDOWN and self.current_screen == 'game':
                if event.key == self.key_bindings['pause']:
                    with self.lock:
                        game_over = self.game_state.get('game_over', False) if self.game_state else False
                    if not game_over:
                        self.toggle_pause()
                elif not self.show_pause and self.is_playing:
                    if event.key == self.key_bindings['left']:
                        self.move('left')
                    elif event.key == self.key_bindings['right']:
                        self.move('right')
                    elif event.key == self.key_bindings['down']:
                        # Activate soft drop when down key is pressed
                        self.soft_drop_active = True
                        self.move('down')
                    elif event.key == self.key_bindings['rotate']:
                        self.move('rotate')
                    elif event.key == self.key_bindings['hard_drop']:
                        self.move('hard_drop')
                    elif event.key == self.key_bindings['hold']:
                        self.move('hold')
            
            # Detect when down key is released
            if event.type == pygame.KEYUP and self.current_screen == 'game':
                if event.key == self.key_bindings['down']:
                    # Deactivate soft drop when down key is released
                    self.soft_drop_active = False
    
    def draw_block(self, surface, x, y, color, size=BLOCK_SIZE):
        """Draw a single tetris block with border"""
        rect = pygame.Rect(x, y, size, size)
        pygame.draw.rect(surface, color, rect)
        # Border
        pygame.draw.rect(surface, (min(color[0] + 30, 255), 
                                   min(color[1] + 30, 255), 
                                   min(color[2] + 30, 255)), rect, 2)
    
    def draw_board(self):
        """Draw the game board"""
        with self.lock:
            if not self.game_state:
                return
            
            board = self.game_state.get('board', [])
        
        # Draw board background
        board_rect = pygame.Rect(GAME_BOARD_X, GAME_BOARD_Y, 
                                BOARD_WIDTH * BLOCK_SIZE, 
                                BOARD_HEIGHT * BLOCK_SIZE)
        pygame.draw.rect(self.screen, PANEL_BG, board_rect)
        
        # Draw grid lines
        for x in range(BOARD_WIDTH + 1):
            pygame.draw.line(self.screen, GRID_COLOR, 
                           (GAME_BOARD_X + x * BLOCK_SIZE, GAME_BOARD_Y),
                           (GAME_BOARD_X + x * BLOCK_SIZE, GAME_BOARD_Y + BOARD_HEIGHT * BLOCK_SIZE))
        for y in range(BOARD_HEIGHT + 1):
            pygame.draw.line(self.screen, GRID_COLOR,
                           (GAME_BOARD_X, GAME_BOARD_Y + y * BLOCK_SIZE),
                           (GAME_BOARD_X + BOARD_WIDTH * BLOCK_SIZE, GAME_BOARD_Y + y * BLOCK_SIZE))
        
            # Draw blocks
            for y, row in enumerate(board):
                for x, cell in enumerate(row):
                    if cell:
                        color = COLORS.get(cell, (150, 150, 150))
                        self.draw_block(self.screen, 
                                      GAME_BOARD_X + x * BLOCK_SIZE,
                                      GAME_BOARD_Y + y * BLOCK_SIZE,
                                      color)
    
    def draw_piece(self, shape, color, x, y, block_size=BLOCK_SIZE):
        """Draw a tetris piece"""
        if not shape:
            return
        
        for row_idx, row in enumerate(shape):
            for col_idx, cell in enumerate(row):
                if cell:
                    self.draw_block(self.screen,
                                  x + col_idx * block_size,
                                  y + row_idx * block_size,
                                  color, block_size)
    
    def draw_ghost_piece(self):
        """Draw ghost piece showing where current piece will land"""
        with self.lock:
            if not self.game_state or self.game_state.get('game_over'):
                return
            
            current_shape = self.game_state.get('current_shape')
            current_piece = self.game_state.get('current_piece')
            current_x = self.game_state.get('current_x')
            current_y = self.game_state.get('current_y')
            ghost_y = self.game_state.get('ghost_y')
            
            if not current_shape or ghost_y is None or current_y == ghost_y:
                return
            
            # Get piece color but make it semi-transparent/outlined
            base_color = COLORS.get(current_piece, (150, 150, 150))
            # Make it much darker and semi-transparent looking
            ghost_color = (base_color[0] // 3, base_color[1] // 3, base_color[2] // 3)
            
            # Draw ghost piece as outlined blocks
            for row_idx, row in enumerate(current_shape):
                for col_idx, cell in enumerate(row):
                    if cell:
                        x_pos = GAME_BOARD_X + (current_x + col_idx) * BLOCK_SIZE
                        y_pos = GAME_BOARD_Y + (ghost_y + row_idx) * BLOCK_SIZE
                        
                        # Draw just an outline
                        rect = pygame.Rect(x_pos, y_pos, BLOCK_SIZE, BLOCK_SIZE)
                        pygame.draw.rect(self.screen, ghost_color, rect, 2)  # 2px border only
    
    def draw_current_piece(self):
        """Draw the current falling piece on the board"""
        with self.lock:
            if not self.game_state or self.game_state.get('game_over'):
                return
            
            current_shape = self.game_state.get('current_shape')
            current_piece = self.game_state.get('current_piece')
            current_x = self.game_state.get('current_x')
            current_y = self.game_state.get('current_y')
            
            if not current_shape or current_piece is None:
                return
            
            # Get piece color
            color = COLORS.get(current_piece, (150, 150, 150))
            
            # Draw current piece
            for row_idx, row in enumerate(current_shape):
                for col_idx, cell in enumerate(row):
                    if cell:
                        board_x = current_x + col_idx
                        board_y = current_y + row_idx
                        
                        # Only draw if within board bounds
                        if 0 <= board_x < BOARD_WIDTH and 0 <= board_y < BOARD_HEIGHT:
                            x_pos = GAME_BOARD_X + board_x * BLOCK_SIZE
                            y_pos = GAME_BOARD_Y + board_y * BLOCK_SIZE
                            self.draw_block(self.screen, x_pos, y_pos, color)
    
    def draw_next_piece(self):
        """Draw next piece preview"""
        with self.lock:
            if not self.game_state:
                return
            
            # Panel background
            panel_rect = pygame.Rect(NEXT_PIECE_X, NEXT_PIECE_Y, 120, 120)
            pygame.draw.rect(self.screen, PANEL_BG, panel_rect, border_radius=5)
            pygame.draw.rect(self.screen, TEXT_COLOR, panel_rect, 2, border_radius=5)
            
            # Title
            title = self.small_font.render("NEXT", True, TEXT_COLOR)
            self.screen.blit(title, (NEXT_PIECE_X + 40, NEXT_PIECE_Y + 10))
            
            # Draw piece
            next_shape = self.game_state.get('next_shape', [])
            next_color_hex = self.game_state.get('next_color', '#9BA3D6')
            
            if next_shape and len(next_shape) > 0 and len(next_shape[0]) > 0:
                # Convert hex to RGB safely
                try:
                    next_color = tuple(int(next_color_hex[i:i+2], 16) for i in (1, 3, 5))
                except (ValueError, TypeError):
                    next_color = (155, 163, 214)  # Default color
                
                # Center the piece
                piece_width = len(next_shape[0])
                piece_height = len(next_shape)
                offset_x = NEXT_PIECE_X + (120 - piece_width * 20) // 2
                offset_y = NEXT_PIECE_Y + 40 + (80 - piece_height * 20) // 2
                
                self.draw_piece(next_shape, next_color, offset_x, offset_y, 20)
    
    def draw_hold_piece(self):
        """Draw hold piece"""
        with self.lock:
            if not self.game_state:
                return
            
            # Panel background
            panel_rect = pygame.Rect(HOLD_PIECE_X, HOLD_PIECE_Y, 120, 120)
            pygame.draw.rect(self.screen, PANEL_BG, panel_rect, border_radius=5)
            pygame.draw.rect(self.screen, TEXT_COLOR, panel_rect, 2, border_radius=5)
            
            # Title
            title = self.small_font.render("HOLD", True, TEXT_COLOR)
            self.screen.blit(title, (HOLD_PIECE_X + 40, HOLD_PIECE_Y + 10))
            
            # Draw piece if exists
            hold_shape = self.game_state.get('hold_shape')
            hold_color_hex = self.game_state.get('hold_color')
            
            if hold_shape and hold_color_hex and len(hold_shape) > 0 and len(hold_shape[0]) > 0:
                # Convert hex to RGB safely
                try:
                    hold_color = tuple(int(hold_color_hex[i:i+2], 16) for i in (1, 3, 5))
                except (ValueError, TypeError):
                    hold_color = (155, 163, 214)  # Default color
                
                # Center the piece
                piece_width = len(hold_shape[0])
                piece_height = len(hold_shape)
                offset_x = HOLD_PIECE_X + (120 - piece_width * 20) // 2
                offset_y = HOLD_PIECE_Y + 40 + (80 - piece_height * 20) // 2
                
                self.draw_piece(hold_shape, hold_color, offset_x, offset_y, 20)
    
    def draw_key_bindings_panel(self):
        """Draw key bindings panel below hold piece"""
        # Panel background - below hold piece
        panel_y = HOLD_PIECE_Y + 130  # 10px gap below hold piece
        panel_rect = pygame.Rect(HOLD_PIECE_X, panel_y, 120, 210)
        pygame.draw.rect(self.screen, PANEL_BG, panel_rect, border_radius=5)
        pygame.draw.rect(self.screen, TEXT_COLOR, panel_rect, 2, border_radius=5)
        
        # Title
        title = self.small_font.render("CONTROLS", True, TEXT_COLOR)
        self.screen.blit(title, (HOLD_PIECE_X + 22, panel_y + 8))
        
        # Key bindings - use actual bound keys
        bindings = [
            ("left", "Left"),
            ("right", "Right"),
            ("down", "Down"),
            ("rotate", "Rotate"),
            ("hard_drop", "Drop"),
            ("hold", "Hold"),
            ("pause", "Pause")
        ]
        
        y_offset = panel_y + 35
        for action, label in bindings:
            # Get the actual key name from bindings
            key_name = pygame.key.name(self.key_bindings[action]).upper()
            text = self.small_font.render(f"{key_name}: {label}", True, TEXT_COLOR)
            self.screen.blit(text, (HOLD_PIECE_X + 10, y_offset))
            y_offset += 26
    
    def draw_score_panel(self):
        """Draw score, level, and lines"""
        with self.lock:
            if not self.game_state:
                return
            
            # Panel background (120px wide to match other panels)
            panel_rect = pygame.Rect(SCORE_PANEL_X, SCORE_PANEL_Y, 120, 240)
            pygame.draw.rect(self.screen, PANEL_BG, panel_rect, border_radius=5)
            pygame.draw.rect(self.screen, TEXT_COLOR, panel_rect, 2, border_radius=5)
            
            y_offset = SCORE_PANEL_Y + 20
            
            # Score
            score_title = self.normal_font.render("SCORE", True, TEXT_COLOR)
            self.screen.blit(score_title, (SCORE_PANEL_X + 25, y_offset))
            y_offset += 30
            
            score = self.normal_font.render(str(self.game_state.get('score', 0)), True, TEXT_COLOR)
            score_rect = score.get_rect(center=(SCORE_PANEL_X + 60, y_offset))
            self.screen.blit(score, score_rect)
            y_offset += 50
            
            # Level
            level_title = self.normal_font.render("LEVEL", True, TEXT_COLOR)
            self.screen.blit(level_title, (SCORE_PANEL_X + 30, y_offset))
            y_offset += 30
            
            level = self.normal_font.render(str(self.game_state.get('level', 1)), True, TEXT_COLOR)
            level_rect = level.get_rect(center=(SCORE_PANEL_X + 60, y_offset))
            self.screen.blit(level, level_rect)
            y_offset += 50
            
            # Lines
            lines_title = self.normal_font.render("LINES", True, TEXT_COLOR)
            self.screen.blit(lines_title, (SCORE_PANEL_X + 30, y_offset))
            y_offset += 30
            
            lines = self.normal_font.render(str(self.game_state.get('lines', 0)), True, TEXT_COLOR)
            lines_rect = lines.get_rect(center=(SCORE_PANEL_X + 60, y_offset))
            self.screen.blit(lines, lines_rect)
    
    def draw_theme_toggle_button(self):
        """Draw theme toggle button with sun/moon icon in top right"""
        button_size = 40
        button_x = WINDOW_WIDTH - button_size - 20
        button_y = 20
        
        # Draw button background
        button_rect = pygame.Rect(button_x, button_y, button_size, button_size)
        pygame.draw.rect(self.screen, BUTTON_COLOR, button_rect, border_radius=20)
        pygame.draw.rect(self.screen, TEXT_COLOR, button_rect, 2, border_radius=20)
        
        center_x = button_x + button_size // 2
        center_y = button_y + button_size // 2
        
        if self.current_theme == 'dark':
            # Draw sun icon (switch to light mode)
            pygame.draw.circle(self.screen, (255, 220, 100), (center_x, center_y), 8)
            # Sun rays
            for angle in range(0, 360, 45):
                rad = math.radians(angle)
                start_x = center_x + int(math.cos(rad) * 11)
                start_y = center_y + int(math.sin(rad) * 11)
                end_x = center_x + int(math.cos(rad) * 15)
                end_y = center_y + int(math.sin(rad) * 15)
                pygame.draw.line(self.screen, (255, 220, 100), (start_x, start_y), (end_x, end_y), 2)
        else:
            # Draw moon icon (switch to dark mode)
            pygame.draw.circle(self.screen, (240, 240, 100), (center_x - 2, center_y), 10)
            pygame.draw.circle(self.screen, BG_COLOR, (center_x + 4, center_y - 2), 10)
        
        return button_rect
    
    def draw_home_screen(self):
        """Draw home screen"""
        self.draw_background()
        
        # Theme toggle button
        self.theme_button_rect = self.draw_theme_toggle_button()
        
        # Title
        title = self.title_font.render("TETRIS", True, TEXT_COLOR)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 100))
        self.screen.blit(title, title_rect)
        
        subtitle = self.normal_font.render("Next Gen Edition", True, COLORS['T'])
        subtitle_rect = subtitle.get_rect(center=(WINDOW_WIDTH // 2, 150))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Draw buttons
        for button in self.buttons['home']:
            button.draw(self.screen, self.normal_font)
    
    def draw_game_screen(self):
        """Draw main game screen"""
        self.draw_background()
        
        # Draw title at top
        title = self.title_font.render("TETRIS", True, TEXT_COLOR)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 25))
        self.screen.blit(title, title_rect)
        
        self.draw_board()
        self.draw_ghost_piece()  # Draw ghost piece AFTER board but BEFORE current piece
        self.draw_current_piece()  # Draw the current falling piece
        self.draw_next_piece()
        self.draw_hold_piece()
        self.draw_key_bindings_panel()  # Show key bindings on left
        self.draw_score_panel()
        
        # Check game state with lock for overlays
        with self.lock:
            game_over = self.game_state.get('game_over', False) if self.game_state else False
            final_score = self.game_state.get('score', 0) if self.game_state else 0
        
        # Game over overlay - but not if entering initials
        if game_over and not self.entering_initials:
            # Semi-transparent overlay
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            # Game over text
            game_over_text = self.title_font.render("GAME OVER", True, TEXT_COLOR)
            game_over_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, 200))
            self.screen.blit(game_over_text, game_over_rect)
            
            score_text = self.normal_font.render(
                f"Final Score: {final_score}", 
                True, TEXT_COLOR
            )
            score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, 270))
            self.screen.blit(score_text, score_rect)
            
            # Draw buttons
            for button in self.buttons['game_over']:
                button.draw(self.screen, self.normal_font)
        
        # Pause overlay
        elif self.show_pause:
            # Semi-transparent overlay
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            # Pause text
            pause_text = self.title_font.render("PAUSED", True, TEXT_COLOR)
            pause_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, 150))
            self.screen.blit(pause_text, pause_rect)
            
            # Draw buttons
            for button in self.buttons['pause']:
                button.draw(self.screen, self.normal_font)
        else:
            # Draw in-game pause button during active gameplay
            for button in self.buttons['game_active']:
                button.draw(self.screen, self.small_font)
    
    def draw_high_scores_screen(self):
        """Draw high scores screen"""
        self.draw_background()
        
        # Title
        title = self.title_font.render("HIGH SCORES", True, TEXT_COLOR)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 50))
        self.screen.blit(title, title_rect)
        
        # Draw table box
        table_x = 150
        table_y = 110
        table_width = 350
        table_height = 360
        table_rect = pygame.Rect(table_x, table_y, table_width, table_height)
        pygame.draw.rect(self.screen, PANEL_BG, table_rect, border_radius=5)
        pygame.draw.rect(self.screen, TEXT_COLOR, table_rect, 2, border_radius=5)
        
        # Olympic colors for top 3
        medal_colors = {
            1: (255, 215, 0),    # Gold
            2: (192, 192, 192),  # Silver
            3: (205, 127, 50)    # Bronze/Copper
        }
        
        # Create a dictionary of scores for easy lookup
        scores_dict = {}
        if self.high_scores and len(self.high_scores) > 0:
            for i, score_entry in enumerate(self.high_scores[:10]):
                if isinstance(score_entry, dict):
                    scores_dict[i + 1] = {
                        'initials': score_entry.get('initials', '???'),
                        'score': score_entry.get('score', 0)
                    }
        
        # Always show all 10 positions
        y_offset = table_y + 20
        for i in range(1, 11):
            # Determine color based on position
            if i in medal_colors and i in scores_dict:
                text_color = medal_colors[i]
            elif i in scores_dict:
                text_color = TEXT_COLOR
            else:
                text_color = (100, 100, 120)  # Dimmed color for empty slots
            
            if i in scores_dict:
                # Show actual score
                initials = scores_dict[i]['initials']
                score = scores_dict[i]['score']
                
                # Format with proper spacing - rank, initials, and score
                rank_text = f"{i}."
                
                # Draw rank
                rank_surf = self.normal_font.render(rank_text, True, text_color)
                self.screen.blit(rank_surf, (table_x + 15, y_offset))
                
                # Draw initials (left-aligned after rank)
                initials_surf = self.normal_font.render(initials, True, text_color)
                self.screen.blit(initials_surf, (table_x + 50, y_offset))
                
                # Draw score (right-aligned)
                score_surf = self.normal_font.render(str(score), True, text_color)
                score_rect = score_surf.get_rect(right=table_x + table_width - 15)
                score_rect.top = y_offset
                self.screen.blit(score_surf, score_rect)
            else:
                # Show empty slot
                rank_text = f"{i}."
                rank_surf = self.normal_font.render(rank_text, True, text_color)
                self.screen.blit(rank_surf, (table_x + 15, y_offset))
                
                empty_surf = self.normal_font.render("---", True, text_color)
                self.screen.blit(empty_surf, (table_x + 50, y_offset))
                
                empty_score = self.normal_font.render("---", True, text_color)
                empty_rect = empty_score.get_rect(right=table_x + table_width - 15)
                empty_rect.top = y_offset
                self.screen.blit(empty_score, empty_rect)
            
            y_offset += 35
        
        # Draw back button
        for button in self.buttons['high_scores']:
            button.draw(self.screen, self.normal_font)
    
    def draw_enter_initials_screen(self):
        """Draw enter initials screen"""
        self.draw_background()
        
        # Title
        title = self.title_font.render("GAME OVER", True, TEXT_COLOR)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 100))
        self.screen.blit(title, title_rect)
        
        # Score display
        score_text = self.title_font.render(f"{self.final_score_for_entry}", True, COLORS['I'])
        score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, 170))
        self.screen.blit(score_text, score_rect)
        
        # Instructions
        instruction = self.normal_font.render("Enter your initials (up to 3 letters):", True, TEXT_COLOR)
        instruction_rect = instruction.get_rect(center=(WINDOW_WIDTH // 2, 240))
        self.screen.blit(instruction, instruction_rect)
        
        # Draw input box
        if self.initials_input:
            self.initials_input.draw(self.screen, self.title_font)
        
        # Draw buttons
        for button in self.buttons['enter_initials']:
            button.draw(self.screen, self.normal_font)
    
    def draw_key_bindings_screen(self):
        """Draw key bindings screen"""
        self.draw_background()
        
        # Title
        title = self.title_font.render("KEY BINDINGS", True, TEXT_COLOR)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 50))
        self.screen.blit(title, title_rect)
        
        # Instruction
        if self.waiting_for_key:
            instruction = self.normal_font.render(f"Press a key for {self.waiting_for_key.upper()}...", True, COLORS['S'])
            instruction_rect = instruction.get_rect(center=(WINDOW_WIDTH // 2, 110))
            self.screen.blit(instruction, instruction_rect)
        else:
            instruction = self.small_font.render("Click on a key to change it", True, TEXT_COLOR)
            instruction_rect = instruction.get_rect(center=(WINDOW_WIDTH // 2, 110))
            self.screen.blit(instruction, instruction_rect)
        
        # Key bindings list with clickable buttons
        bindings_order = ['left', 'right', 'down', 'rotate', 'hard_drop', 'hold', 'pause']
        bindings_labels = {
            'left': "Move Left",
            'right': "Move Right",
            'down': "Move Down",
            'rotate': "Rotate",
            'hard_drop': "Hard Drop",
            'hold': "Hold Piece",
            'pause': "Pause"
        }
        
        y_offset = 150
        # Create buttons for each binding if not already created
        if not self.key_buttons:
            for action in bindings_order:
                self.key_buttons[action] = Button(
                    350, y_offset - 15, 150, 35,
                    pygame.key.name(self.key_bindings[action]),
                    lambda a=action: self.start_key_rebind(a)
                )
                y_offset += 45
        
        # Draw bindings
        y_offset = 150
        for action in bindings_order:
            # Draw label
            label = self.normal_font.render(bindings_labels[action] + ":", True, TEXT_COLOR)
            label_rect = label.get_rect(midright=(330, y_offset))
            self.screen.blit(label, label_rect)
            
            # Update and draw button
            self.key_buttons[action].text = pygame.key.name(self.key_bindings[action]).upper()
            self.key_buttons[action].rect.y = y_offset - 15
            self.key_buttons[action].draw(self.screen, self.small_font)
            
            y_offset += 45
        
        # Draw back button
        for button in self.buttons['key_bindings']:
            button.draw(self.screen, self.normal_font)
    
    def render(self):
        """Main render function"""
        if self.entering_initials:
            self.draw_enter_initials_screen()
        elif self.current_screen == 'home':
            self.draw_home_screen()
        elif self.current_screen == 'game':
            self.draw_game_screen()
        elif self.current_screen == 'high_scores':
            self.draw_high_scores_screen()
        elif self.current_screen == 'key_bindings':
            self.draw_key_bindings_screen()
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        try:
            while self.running:
                self.handle_input()
                self.apply_gravity()  # Apply gravity to make pieces fall
                self.render()
                self.clock.tick(60)  # 60 FPS
        except Exception as e:
            print(f"Error in main loop: {e}")
        finally:
            # Cleanup
            try:
                if self.socket.connected:
                    self.socket.disconnect()
            except Exception as e:
                print(f"Error disconnecting socket: {e}")
            
            pygame.quit()
            sys.exit()


def main():
    """Entry point"""
    print("Starting Tetris GUI Client...")
    print("Connecting to backend server...")
    
    try:
        client = TetrisGUIClient()
        
        if not client.socket.connected:
            print("\n⚠️  WARNING: Could not connect to backend server!")
            print("Make sure the backend server is running:")
            print("  cd backend")
            print("  python app.py")
            print("\nStarting client anyway (will retry connection)...\n")
        
        client.run()
    except KeyboardInterrupt:
        print("\nGame interrupted by user")
    except Exception as e:
        print(f"\nFatal error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Ensure pygame is cleaned up
        try:
            pygame.quit()
        except Exception as e:
            print(f"Error cleaning up pygame: {e}")


if __name__ == '__main__':
    main()
