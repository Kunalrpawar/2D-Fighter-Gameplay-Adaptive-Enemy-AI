"""
Game Configuration Settings
"""

# Screen settings
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (46, 204, 113)
RED = (231, 76, 60)
BLUE = (52, 152, 219)
YELLOW = (241, 196, 15)
PURPLE = (155, 89, 182)
GRAY = (149, 165, 166)
DARK_GRAY = (52, 73, 94)
LIGHT_GRAY = (236, 240, 241)

# Fighter settings
FIGHTER_WIDTH = 40
FIGHTER_HEIGHT = 80
FIGHTER_SPEED = 6
HEAD_RADIUS = 15
JUMP_FORCE = -12
GRAVITY = 0.8
JUMP_COOLDOWN = 30  # Frames before can jump again

# Health settings
MAX_HEALTH = 100
PUNCH_DAMAGE = 8
KICK_DAMAGE = 12

# Attack settings
ATTACK_RANGE = 100  # Increased range
ATTACK_DURATION = 15  # Faster attacks
BLOCK_DURATION = 20  # Faster blocking

# UI settings
HEALTH_BAR_WIDTH = 250
HEALTH_BAR_HEIGHT = 25
CHAT_BOX_WIDTH = 300
CHAT_BOX_HEIGHT = 120

# Gemini API Configuration
GEMINI_API_KEY = "#"  # Replace with your actual API key
GEMINI_MODEL = "gemini-2.0-flash"

# Animation settings
ATTACK_ANIMATION_FRAMES = 15
IDLE_ANIMATION_SPEED = 0.1
BREATHING_AMPLITUDE = 2