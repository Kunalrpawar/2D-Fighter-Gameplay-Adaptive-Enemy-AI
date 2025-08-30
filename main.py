"""
AI Fighter - Main Game Entry Point
A 2D fighting game with AI opponent integration and chat functionality
"""

import pygame
import sys
from game.game_engine import GameEngine
from game.config import SCREEN_WIDTH, SCREEN_HEIGHT

def main():
    """Initialize and run the AI Fighter game"""
    # Initialize Pygame
    pygame.init()
    
    # Create display
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("AI Fighter - Chat & Fight!")
    
    print(" AI Fighter started!")
    print("Controls: Arrow Keys = Move, SPACE = Punch, CTRL = Kick")
    print("Click the chat box to talk with your AI opponent!")
    print("=" * 50)
    
    # Create and run game engine
    game_engine = GameEngine(screen)
    game_engine.run()
    
    # Cleanup
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()