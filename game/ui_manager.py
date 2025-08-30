"""
UI Manager for game interface, health bars, and chat system
"""

import pygame
import textwrap
from .config import *

class UIManager:
    def __init__(self, screen):
        self.screen = screen
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 24)
        self.font_small = pygame.font.Font(None, 18)
        
        # Chat system
        self.chat_input = ""
        self.chat_active = False
        chat_y_offset = 450  # Moved much higher up
        # Center the chat box horizontally
        center_x = (SCREEN_WIDTH - CHAT_BOX_WIDTH) // 2
        self.chat_rect = pygame.Rect(center_x,  # Centered horizontally
                                   150,  # Moved lower
                                   CHAT_BOX_WIDTH, 30)
        self.chat_display_rect = pygame.Rect(center_x,  # Centered horizontally
                                           190,  # Moved lower
                                           CHAT_BOX_WIDTH, CHAT_BOX_HEIGHT - 40)
        
        # Game over overlay
        self.overlay_alpha = 0
        self.target_alpha = 0
    
    def handle_chat_input(self, event):
        """Handle chat input events"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.chat_rect.collidepoint(event.pos):
                self.chat_active = True
            else:
                self.chat_active = False
        
        elif event.type == pygame.KEYDOWN and self.chat_active:
            if event.key == pygame.K_RETURN:
                if self.chat_input.strip():
                    return self.chat_input.strip()
                self.chat_input = ""
                self.chat_active = False
            elif event.key == pygame.K_BACKSPACE:
                self.chat_input = self.chat_input[:-1]
            elif event.key == pygame.K_ESCAPE:
                self.chat_active = False
                self.chat_input = ""
            else:
                if len(self.chat_input) < 50:  # Limit input length
                    self.chat_input += event.unicode
        
        return None
    
    def draw_health_bar(self, x, y, width, height, health, max_health, color, label):
        """Draw an animated health bar with gradient"""
        # Background
        bg_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, DARK_GRAY, bg_rect, border_radius=8)
        
        # Health fill with gradient effect
        health_width = int((health / max_health) * width)
        if health_width > 0:
            health_rect = pygame.Rect(x + 2, y + 2, health_width - 4, height - 4)
            
            # Create gradient effect
            for i in range(health_rect.width):
                gradient_color = tuple(min(255, int(c * (0.7 + 0.3 * (i / max(1, health_rect.width))))) for c in color)
                pygame.draw.line(self.screen, gradient_color, 
                               (health_rect.x + i, health_rect.y), 
                               (health_rect.x + i, health_rect.bottom - 1))
        
        # Border
        pygame.draw.rect(self.screen, WHITE, bg_rect, 2, border_radius=8)
        
        # Health text
        health_text = f"{label}: {health}/{max_health}"
        text_surface = self.font_small.render(health_text, True, WHITE)
        self.screen.blit(text_surface, (x, y - 20))
    
    def draw_chat_system(self, ai_response):
        """Draw the chat interface"""
        # Chat input box
        input_color = BLUE if self.chat_active else GRAY
        pygame.draw.rect(self.screen, WHITE, self.chat_rect, border_radius=5)
        pygame.draw.rect(self.screen, input_color, self.chat_rect, 2, border_radius=5)
        
        # Input text
        input_text = self.chat_input
        if self.chat_active and len(input_text) % 60 < 30:  # Blinking cursor effect
            input_text += "|"
        
        text_surface = self.font_small.render(input_text, True, BLACK)
        self.screen.blit(text_surface, (self.chat_rect.x + 5, self.chat_rect.y + 5))
        
        # Placeholder text
        if not self.chat_input and not self.chat_active:
            placeholder = self.font_small.render("Click to chat with AI...", True, GRAY)
            self.screen.blit(placeholder, (self.chat_rect.x + 5, self.chat_rect.y + 5))
        
        # AI response box
        pygame.draw.rect(self.screen, DARK_GRAY, self.chat_display_rect, border_radius=5)
        pygame.draw.rect(self.screen, WHITE, self.chat_display_rect, 2, border_radius=5)
        
        # AI response text (wrapped)
        if ai_response:
            wrapped_text = textwrap.fill(ai_response, width=35)
            lines = wrapped_text.split('\n')
            
            for i, line in enumerate(lines[:4]):  # Max 4 lines
                text_surface = self.font_small.render(line, True, WHITE)
                self.screen.blit(text_surface, 
                               (self.chat_display_rect.x + 10, 
                                self.chat_display_rect.y + 10 + i * 20))
        
        # Chat label
        chat_label = self.font_small.render("💬 AI Fighter Chat", True, WHITE)
        self.screen.blit(chat_label, (self.chat_rect.x, self.chat_rect.y - 25))
    
    def draw_game_info(self, player, enemy):
        """Draw game information and stats"""
        # Title
        title_surface = self.font_large.render("AI FIGHTER", True, WHITE)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 30))
        self.screen.blit(title_surface, title_rect)
        
        # Controls
        controls = [
            "⬅️➡️ Move  |  SPACE Punch  |  CTRL Kick",
        ]
        
        for i, control in enumerate(controls):
            text_surface = self.font_small.render(control, True, LIGHT_GRAY)
            text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, 60 + i * 20))
            self.screen.blit(text_surface, text_rect)
        
        # AI action display above enemy
        if hasattr(enemy, 'current_ai_action'):
            action_surface = self.font_small.render(enemy.current_ai_action, True, YELLOW)
            action_rect = action_surface.get_rect(center=(enemy.x + FIGHTER_WIDTH // 2, enemy.y - 25))
            
            # Background for better readability
            bg_rect = action_rect.inflate(10, 5)
            pygame.draw.rect(self.screen, DARK_GRAY, bg_rect, border_radius=3)
            self.screen.blit(action_surface, action_rect)
        
        # AI adaptation stats
        if hasattr(enemy, 'player_punch_count') and hasattr(enemy, 'player_kick_count'):
            total_attacks = enemy.player_punch_count + enemy.player_kick_count
            if total_attacks > 0:
                punch_pct = int((enemy.player_punch_count / total_attacks) * 100)
                kick_pct = int((enemy.player_kick_count / total_attacks) * 100)
                
                stats_text = f" AI Analysis: {punch_pct}% Punches, {kick_pct}% Kicks"
                stats_surface = self.font_small.render(stats_text, True, PURPLE)
                self.screen.blit(stats_surface, (20, SCREEN_HEIGHT - 40))
    
    def draw_game_over_screen(self, player_won):
        """Draw game over overlay with smooth transition"""
        self.target_alpha = 200
        
        # Smooth alpha transition
        if self.overlay_alpha < self.target_alpha:
            self.overlay_alpha += 5
        
        # Create semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(self.overlay_alpha)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Game over text
        if player_won:
            main_text = " VICTORY! "
            text_color = GREEN
            sub_text = "You defeated the AI fighter!"
        else:
            main_text = " DEFEAT "
            text_color = RED
            sub_text = "The AI fighter won this round!"
        
        # Main text
        main_surface = self.font_large.render(main_text, True, text_color)
        main_rect = main_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(main_surface, main_rect)
        
        # Sub text
        sub_surface = self.font_medium.render(sub_text, True, WHITE)
        sub_rect = sub_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 10))
        self.screen.blit(sub_surface, sub_rect)
        
        # Instructions
        restart_text = "Press R to restart or ESC to quit"
        restart_surface = self.font_small.render(restart_text, True, LIGHT_GRAY)
        restart_rect = restart_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40))
        self.screen.blit(restart_surface, restart_rect)
    
    def reset_overlay(self):
        """Reset the game over overlay"""
        self.overlay_alpha = 0
        self.target_alpha = 0
    
    def draw_background(self):
        """Draw animated background"""
        # Gradient background
        for y in range(SCREEN_HEIGHT):
            color_factor = y / SCREEN_HEIGHT
            bg_color = tuple(int(20 + color_factor * 15) for _ in range(3))
            pygame.draw.line(self.screen, bg_color, (0, y), (SCREEN_WIDTH, y))
        
        # Grid pattern
        grid_color = (40, 40, 40)
        for x in range(0, SCREEN_WIDTH, 50):
            pygame.draw.line(self.screen, grid_color, (x, 100), (x, SCREEN_HEIGHT - 50))
        for y in range(100, SCREEN_HEIGHT - 50, 50):
            pygame.draw.line(self.screen, grid_color, (0, y), (SCREEN_WIDTH, y))