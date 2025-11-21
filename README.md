# Tetris Game - Next Gen Edition 🎮

A beautiful graphical Tetris game built with Python and Pygame, featuring a stunning pastel beach color palette with smooth graphics, animations, and dual theme support (dark/light modes)!

## 🚀 Quick Start

### Run the Game (Easiest!)

**Windows:**
```batch
start-game.bat
```

The script will automatically:
- ✅ Create Python virtual environment (if needed)
- ✅ Install all dependencies (if needed)
- ✅ Start the backend server
- ✅ Launch the GUI client

**Note:** The game runs in its own graphical window - no terminal or browser needed!

### Manual Start

**Terminal 1 - Backend:**
```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

**Terminal 2 - Game Client:**
```powershell
pip install -r gui_requirements.txt
python gui_client.py
```

## ✨ Features

- 🎮 Classic Tetris gameplay with smooth 60 FPS graphics
- 🎨 Beautiful pastel beach color palette
- 🌓 **Dual theme support** - Toggle between dark and light modes
- 🖱️ Mouse and keyboard controls
- 📊 Real-time statistics tracking
- 🏆 Score, level, and lines counter with persistent high scores
- 👀 Next piece preview panel
- 🎯 Hold piece functionality (press C)
- 📈 Top 10 high scores leaderboard with initials
- 👻 Ghost piece showing landing position
- ⏸️ Pause menu (press Escape)
- ⚙️ **Customizable key bindings** - Remap any control
- 💾 Dedicated GUI window with polished interface
- ⚡ WebSocket-based real-time communication
- 🎚️ Dynamic difficulty - Game speed increases with levels

## 🎹 Controls

### Keyboard
- **← (Left Arrow)**: Move piece left
- **→ (Right Arrow)**: Move piece right
- **↓ (Down Arrow)**: Soft drop (faster fall)
- **↑ (Up Arrow)**: Rotate piece clockwise
- **Enter**: Hard drop (instant drop to bottom)
- **C**: Hold current piece / swap with held piece
- **Escape**: Pause game / Return to menu

### Mouse
- Click buttons in menus and screens
- Navigate through game over options
- Click on key bindings to customize controls
- Toggle dark/light theme with sun/moon button (top right)

## 🎨 Color Palette - Pastel Beach Theme

The game uses a beautiful pastel beach color palette:
- **I-piece**: Bright turquoise/cyan (139, 207, 229)
- **O-piece**: Soft pink (255, 182, 193)
- **T-piece**: Light pink (255, 192, 203)
- **S-piece**: Light steel blue (176, 196, 222)
- **Z-piece**: Peach/sandy (230, 190, 138)
- **J-piece**: Plum/lavender (221, 160, 221)
- **L-piece**: Soft yellow (255, 222, 89)

**Theme Support:**
- 🌙 **Dark Mode**: Deep purple background with subtle grid
- ☀️ **Light Mode**: Floral white background with semi-transparent overlay

## Prerequisites

- Python 3.7 or higher
- Windows (tested), macOS, or Linux

## Installation & Setup

The easiest way is to just run `start-game.bat` which handles everything automatically!

### Manual Backend Setup

1. Navigate to the backend directory:
```powershell
cd backend
```

2. Create a virtual environment:
```powershell
python -m venv venv
```

3. Activate the virtual environment:
```powershell
.\venv\Scripts\activate
```

4. Install Python dependencies:
```powershell
pip install -r requirements.txt
```

5. Run the Flask server:
```powershell
python app.py
```

The backend server will start on `http://localhost:5000`

### Manual GUI Client Setup

1. Install GUI client dependencies:
```powershell
pip install -r gui_requirements.txt
```

2. Run the GUI client:
```powershell
python gui_client.py
```

## How to Play

### Game Rules

- Complete horizontal lines to clear them and score points
- Game speeds up as you advance through levels (pieces fall faster)
- Levels increase every 10 lines cleared
- Use the **Hold** feature (press C) to save a piece for later
- Game ends when pieces stack to the top

### Scoring

- **1 line**: 40 × level
- **2 lines**: 100 × level
- **3 lines**: 300 × level
- **4 lines (Tetris)**: 1200 × level
- **Hard drop**: 2 points per row dropped

### Menu Options

From the main menu (home screen):
- **Start Game** - Begin a new game
- **High Scores** - View the top 10 high scores with gold/silver/bronze medals
- **Key Bindings** - View and customize control scheme (click any key to remap)
- **Quit** - Exit the game
- **Theme Toggle** - Sun/moon button (top right) switches between dark/light modes

## 📁 Project Structure

```
Tetris-Game/
├── assets/
│   └── background.png      # Game background image
├── backend/
│   ├── app.py              # Flask server with WebSocket
│   ├── tetris_game.py      # Core game logic
│   ├── requirements.txt    # Backend dependencies
│   └── high_scores.json    # Persistent high scores database
├── gui_client.py           # Pygame GUI client ⭐ MAIN GAME
├── gui_requirements.txt    # GUI client dependencies
├── run_gui.py              # Quick launch script
├── start-game.bat          # Windows batch launcher
├── start-game.ps1          # PowerShell launcher
├── GETTING_STARTED.md      # Quick start guide for users
└── README.md               # This file (comprehensive documentation)
```

## Technologies Used

### Backend
- **Flask**: Web framework
- **Flask-SocketIO**: WebSocket support for real-time communication
- **Flask-CORS**: Cross-origin resource sharing

### GUI Client ⭐
- **Pygame**: 2D game graphics library (2.5.0+)
- **Python Socket.IO Client**: WebSocket client for real-time communication (5.9.0+)
- **Requests**: HTTP client for API calls (2.31.0+)

## 🔧 Development Notes

### Architecture
- **Backend**: Authoritative game state management with Flask + Socket.IO
- **Frontend**: Pygame client for rendering and user input
- **Communication**: WebSocket for real-time game updates

### Game Mechanics
- Auto-drop timer adjusts speed based on current level (1.0s at level 1, decreases by 0.05s per level, min 0.1s)
- Collision detection prevents invalid moves
- Wall kicks allow rotation near boundaries
- Hold piece can only be used once per piece (resets when piece locks)
- Ghost piece shows exact landing position for precision
- Score multipliers increase with combo clears

### Technical Details
- Pygame renders at 60 FPS for smooth animations
- Threading lock ensures thread-safe game state access
- Customizable key bindings stored in memory (not persisted)
- High scores persist to JSON file with top 10 rankings
- Theme switching updates global color variables dynamically
- Background image supports both themes with overlay blending

## 📚 Documentation

- **GETTING_STARTED.md** - Quick start guide for new players
- **README.md** - This comprehensive documentation
- Backend API documentation available in `backend/app.py`

## 🆕 Recent Updates

- ✅ Improved error handling with specific exception types
- ✅ Production-ready backend (debug mode disabled)
- ✅ Optimized imports for better performance
- ✅ Enhanced error messages for debugging
- ✅ Code follows Python best practices
- ✅ Comprehensive startup documentation

## Troubleshooting

### Backend won't start
- Make sure Python 3.7+ is installed
- Verify virtual environment is activated
- Check that port 5000 is not in use

### GUI client won't connect
- Ensure backend is running on port 5000
- Run `pip install -r gui_requirements.txt` to install dependencies
- Check that Pygame is properly installed

### Pygame installation issues
- Try: `pip install --upgrade pip`
- Then: `pip install pygame`
- On Linux, you may need: `sudo apt-get install python3-pygame`

### Window won't open or crashes
- Update graphics drivers
- Make sure display is properly configured
- Check Python version compatibility (3.7+)

## 🤝 Contributing

This is an educational project, but feel free to fork and customize! Some ideas:
- Add sound effects and music
- Implement online multiplayer
- Add more themes and color schemes
- Create additional game modes
- Add achievements system

## 📝 Credits

- **Color Palette**: Pastel beach theme
- **Game Concept**: Classic Tetris
- **Development**: Custom implementation with modern Python technologies
- **Graphics**: Pygame framework
- **Architecture**: Client-server model with WebSocket

## 📄 License

This project is created for educational and entertainment purposes.

---

**Enjoy playing Tetris with beautiful pastel colors in a polished GUI!** 🎮✨

For quick setup instructions, see **[GETTING_STARTED.md](GETTING_STARTED.md)**
