# Getting Started with Tetris

**Version:** 1.0  
**Last Updated:** November 20, 2025

## Quick Start Guide

### Windows (Recommended)

Double-click `start-game.bat` in the game folder.

The launcher will automatically:

- Set up the Python environment
- Install required dependencies
- Start the backend server
- Launch the game window

### Manual Launch

If you prefer manual control or are on macOS/Linux:

**Step 1:** Open two terminal windows

**Step 2:** In Terminal 1, start the backend server:

```bash
cd backend
python -m venv venv

# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
python app.py
```

**Step 3:** In Terminal 2, launch the game client:

```bash
pip install -r gui_requirements.txt
python gui_client.py
```

## System Requirements

- **Python:** 3.7 or higher
- **Operating System:** Windows 10/11, macOS 10.14+, or Linux
- **RAM:** 512 MB minimum
- **Display:** 650x600 minimum resolution

## Game Controls

| Key | Action |
|-----|--------|
| ← → | Move piece left/right |
| ↓ | Soft drop (faster fall) |
| ↑ | Rotate piece |
| Enter | Hard drop (instant) |
| C | Hold/swap piece |
| Esc | Pause menu |

## Troubleshooting

**Backend won't start:**

- Verify Python 3.7+ is installed: `python --version`
- Check if port 5000 is available
- Try running: `pip install --upgrade pip setuptools`

**GUI won't connect:**

- Ensure the backend server is running
- Check for firewall blocking localhost connections
- Verify backend shows "Running on <http://0.0.0.0:5000>"

**Pygame installation fails:**

- Update pip: `pip install --upgrade pip`
- On Linux, install system dependencies: `sudo apt-get install python3-dev`
- On macOS, ensure Xcode Command Line Tools are installed

**Graphics issues:**

- Update your graphics drivers
- Try running in windowed mode (default)
- Ensure display resolution is at least 650x600

## Support

For additional help or to report bugs, check the main README.md file for full documentation.

## Quick Tips

- Use the Hold feature (C key) strategically to save pieces for later
- The ghost piece shows where your current piece will land
- Game speed increases with each level
- Pause the game (Esc) anytime to take a break
