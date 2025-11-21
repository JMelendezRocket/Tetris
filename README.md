# Tetris Game - Lilac Dreamer 🎮

A beautiful graphical Tetris game built with Python and Pygame, featuring a stunning pastel color palette inspired by the "Lilac Dreamer" theme. Play in a dedicated window with smooth graphics and animations!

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

## Features

- 🎮 Classic Tetris gameplay with smooth graphics
- 🎨 Beautiful pastel color scheme (Lilac Dreamer palette)
- 🖱️ Mouse and keyboard controls
- 📊 Real-time statistics tracking
- 🏆 Score, level, and lines counter
- 👀 Next piece preview panel
- 🎯 Hold piece functionality (press C)
- 📈 High scores leaderboard
- ⏸️ Pause menu (press Escape)
- � Dedicated GUI window with polished interface
- ⚡ WebSocket-based real-time communication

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

## 🎨 Color Palette

The game uses the "Lilac Dreamer" pastel color palette:
- **I-piece**: #9BA3D6 (Darker periwinkle)
- **O-piece**: #C9B3D8 (Darker lavender)
- **T-piece**: #D4BBDD (Darker pink-lavender)
- **S-piece**: #E9B5C1 (Darker pink)
- **Z-piece**: #B39AC7 (Darker medium lavender)
- **J-piece**: #8287C0 (Darker periwinkle)
- **L-piece**: #9BA3D6 (Darker periwinkle)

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
- **High Scores** - View the top 10 high scores
- **Key Bindings** - View control scheme
- **Quit** - Exit the game

## Project Structure

```
tetris-game/
├── backend/
│   ├── app.py              # Flask server with WebSocket
│   ├── tetris_game.py      # Core game logic
│   ├── requirements.txt    # Python dependencies
│   ├── high_scores.json    # High scores database
│   └── README.md
├── frontend/               # (Archived React web version)
├── gui_client.py           # Pygame GUI client ⭐ NEW!
├── gui_requirements.txt    # GUI client dependencies
├── terminal_client.py      # Legacy terminal client
├── terminal_requirements.txt  # Terminal client dependencies
├── start-game.bat          # Launch script (Windows)
├── start-game.ps1          # Launch script (PowerShell)
└── README.md               # This file
```

## Technologies Used

### Backend
- **Flask**: Web framework
- **Flask-SocketIO**: WebSocket support for real-time communication
- **Flask-CORS**: Cross-origin resource sharing

### GUI Client (NEW!)
- **Pygame**: 2D game graphics library
- **Socket.IO Client**: WebSocket client for real-time communication
- **Requests**: HTTP client for API calls

## Development Notes

- The game state is managed on the backend for authoritative gameplay
- WebSocket provides real-time updates for smooth gameplay
- Auto-drop timer adjusts speed based on current level (decreases by 0.05s per level)
- Collision detection prevents invalid moves
- Wall kicks allow rotation near boundaries
- Hold piece can only be used once per piece (resets when piece locks)
- Pygame renders at 60 FPS for smooth animations

## Alternative Versions

### Terminal Version (Legacy)
If you prefer the classic terminal experience:
```powershell
pip install -r terminal_requirements.txt
python terminal_client.py
```

### Web Version (Archived)
The React web version is preserved in the `frontend/` directory but no longer maintained. See `WEB-VERSION-ARCHIVED.md` for details.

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

## Credits

- Color palette: "Lilac Dreamer" inspired theme
- Game concept: Classic Tetris
- Development: Custom implementation with modern Python technologies
- Graphics: Pygame framework

## License

This project is created for educational and entertainment purposes.

Enjoy playing Tetris with beautiful pastel colors in a polished GUI! 🎮✨
