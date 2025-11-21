"""
Create a temporary purple geometric background until the real image is added
"""
import pygame
import math

# Initialize pygame
pygame.init()

# Create surface
width, height = 650, 600
surface = pygame.Surface((width, height))

# Create gradient purple background
for y in range(height):
    # Gradient from dark purple to lighter purple
    ratio = y / height
    r = int(100 + (200 - 100) * ratio)
    g = int(50 + (100 - 50) * ratio)
    b = int(150 + (230 - 150) * ratio)
    pygame.draw.line(surface, (r, g, b), (0, y), (width, y))

# Add some geometric shapes
# Top triangular pattern
triangle_color = (150, 50, 200, 180)
for x in range(0, width, 100):
    for y in range(0, 200, 100):
        points = [
            (x, y),
            (x + 50, y + 100),
            (x - 50, y + 100)
        ]
        pygame.draw.polygon(surface, triangle_color, points, 2)

# Bottom triangular pattern
for x in range(0, width, 100):
    for y in range(400, height, 100):
        points = [
            (x, y + 100),
            (x + 50, y),
            (x - 50, y)
        ]
        pygame.draw.polygon(surface, triangle_color, points, 2)

# Save the image
pygame.image.save(surface, 'assets/background.png')
print("✓ Temporary background created!")
print("  You can replace 'assets/background.png' with your custom image anytime")
