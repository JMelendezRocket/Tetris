"""
Script to save the background image
Please manually save the purple geometric background image as 'assets/background.png'
"""

import os

# Check if assets directory exists
if not os.path.exists('assets'):
    os.makedirs('assets')
    print("Created 'assets' directory")

# Instructions
print("\n" + "="*60)
print("BACKGROUND IMAGE SETUP INSTRUCTIONS")
print("="*60)
print("\n1. Save your purple geometric background image")
print("2. Name it 'background.png'")
print("3. Place it in the 'assets' folder of your project")
print("   Location: Tetris-Game/assets/background.png")
print("\n4. The image should be 650x600 pixels (or it will be automatically scaled)")
print("\nOnce the image is in place, run 'python run_gui.py' to see it!")
print("="*60 + "\n")

# Check if image exists
if os.path.exists('assets/background.png'):
    print("✓ Background image found!")
    
    # Try to get image info
    try:
        from PIL import Image
        img = Image.open('assets/background.png')
        print(f"  - Size: {img.size[0]}x{img.size[1]} pixels")
        print(f"  - Format: {img.format}")
    except ImportError:
        print("  (Install pillow to see image details: pip install pillow)")
    except Exception as e:
        print(f"  - File exists but could not read it: {e}")
else:
    print("✗ Background image not found yet")
    print("  Please save the image as 'assets/background.png'")
