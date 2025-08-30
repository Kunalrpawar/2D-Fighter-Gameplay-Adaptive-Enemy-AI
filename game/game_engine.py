"""
Main Game Engine - Orchestrates all game systems
"""

import pygame
import sys
import random
from .fighter import Fighter
from .ai_chat import AIChatManager
from .ai_logic import AILogic
from .ui_manager import UIManager
from .config import *

class GameEngine:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        
        # Initialize game systems
        self.ui_manager = UIManager(screen)
        self.chat_manager = AIChatManager()
        
        # Initialize fighters
        self.player = Fighter(150, SCREEN_HEIGHT - 200, GREEN, True, "Player")
        self.enemy = Fighter(750, SCREEN_HEIGHT - 200, RED, False, "AI Fighter")
        
        # Initialize AI logic
        self.ai_logic = AILogic(self.enemy)
        
        # Game state
        self.game_over = False
        self.player_won = False
        self.paused = False
        
        # Effects
        self.screen_shake = 0
        self.hit_effects = []
        
    def reset_game(self):
        """Reset game to initial state"""
        self.player = Fighter(150, SCREEN_HEIGHT - 200, GREEN, True, "Player")
        self.enemy = Fighter(750, SCREEN_HEIGHT - 200, RED, False, "AI Fighter")
        self.ai_logic = AILogic(self.enemy)
        self.game_over = False
        self.player_won = False
        self.screen_shake = 0
        self.hit_effects = []
        self.ui_manager.reset_overlay()
        
        # Reset chat
        self.chat_manager.last_response = "Ready for round 2! 🥊"
        
        print("🔄 Game restarted!")
    
    def handle_events(self):
        """Handle all game events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            # Handle chat input
            chat_message = self.ui_manager.handle_chat_input(event)
            if chat_message:
                print(f" You: {chat_message}")
                game_state = {
                    'player_health': self.player.health,
                    'ai_health': self.enemy.health
                }
                self.chat_manager.send_message_async(chat_message, game_state)
            
            # Handle game controls
            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_ESCAPE:
                        return False
                    elif event.key == pygame.K_r:
                        self.reset_game()
                else:
                    # Combat controls
                    if event.key == pygame.K_SPACE:
                        self.player.punch()
                        print(" Player punches!")
                    elif event.key == pygame.K_LCTRL or event.key == pygame.K_RCTRL:
                        self.player.kick()
                        print("🦵 Player kicks!")
                    elif event.key == pygame.K_p:
                        self.paused = not self.paused
        
        return True
    
    def update_game_logic(self):
        """Update all game logic"""
        if self.game_over or self.paused:
            return
        
        # Handle player movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.player.move("left")
        if keys[pygame.K_RIGHT]:
            self.player.move("right")
        if keys[pygame.K_UP]:
            self.player.jump()
        
        # Update fighters
        self.player.update()
        self.enemy.update()
        
        # Update AI logic
        self.ai_logic.update_ai_behavior(self.player)
        
        # Check combat
        self._check_combat()
        
        # Update effects
        self._update_effects()
        
        # Check win conditions
        self._check_win_conditions()
    
    def _check_combat(self):
        """Handle combat interactions with enhanced effects"""
        player_attack_rect = self.player.get_attack_rect()
        enemy_attack_rect = self.enemy.get_attack_rect()
        
        # Player attacks enemy
        if player_attack_rect and player_attack_rect.colliderect(self.enemy.get_rect()):
            if self.enemy.is_blocking and self.enemy.block_type == self.player.attack_type:
                # Blocked attack
                print(f"🛡️ AI blocked your {self.player.attack_type}!")
                self._add_hit_effect(self.enemy.x, self.enemy.y, BLUE, "BLOCKED!")
            else:
                # Successful hit
                damage = PUNCH_DAMAGE if self.player.attack_type == "punch" else KICK_DAMAGE
                self.enemy.take_damage(damage)
                
                print(f"💥 You hit AI with {self.player.attack_type} for {damage} damage!")
                
                # Visual effects
                self._add_hit_effect(self.enemy.x, self.enemy.y, YELLOW, f"-{damage}")
                self.screen_shake = 8
                
                # AI reaction
                self.ai_logic.react_to_hit(self.chat_manager)
            
            # Track player patterns
            if self.player.attack_type == "punch":
                self.enemy.player_punch_count += 1
            else:
                self.enemy.player_kick_count += 1
            
            # Reset to prevent multiple hits
            self.player.is_attacking = False
            self.player.attack_timer = 0
        
        # Enemy attacks player
        if enemy_attack_rect and enemy_attack_rect.colliderect(self.player.get_rect()):
            damage = PUNCH_DAMAGE if self.enemy.attack_type == "punch" else KICK_DAMAGE
            self.player.take_damage(damage)
            
            print(f"💢 AI hit you with {self.enemy.attack_type} for {damage} damage!")
            
            # Visual effects
            self._add_hit_effect(self.player.x, self.player.y, RED, f"-{damage}")
            self.screen_shake = 6
            
            # Reset to prevent multiple hits
            self.enemy.is_attacking = False
            self.enemy.attack_timer = 0
    
    def _add_hit_effect(self, x, y, color, text):
        """Add visual hit effect"""
        self.hit_effects.append({
            'x': x + FIGHTER_WIDTH // 2,
            'y': y,
            'color': color,
            'text': text,
            'timer': 60,
            'offset_y': 0
        })
    
    def _update_effects(self):
        """Update visual effects"""
        # Update screen shake
        if self.screen_shake > 0:
            self.screen_shake -= 1
        
        # Update hit effects
        for effect in self.hit_effects[:]:
            effect['timer'] -= 1
            effect['offset_y'] -= 1  # Float upward
            if effect['timer'] <= 0:
                self.hit_effects.remove(effect)
    
    def _check_win_conditions(self):
        """Check if game should end"""
        if self.player.health <= 0:
            self.game_over = True
            self.player_won = False
            self.chat_manager.react_to_victory()
            print("🏆 AI Wins the fight!")
            
        elif self.enemy.health <= 0:
            self.game_over = True
            self.player_won = True
            print("🏆 You Win the fight!")
    
    def draw_everything(self):
        """Render all game elements"""
        # Apply screen shake
        shake_offset_x = random.randint(-self.screen_shake, self.screen_shake) if self.screen_shake > 0 else 0
        shake_offset_y = random.randint(-self.screen_shake, self.screen_shake) if self.screen_shake > 0 else 0
        
        # Draw background
        self.ui_manager.draw_background()
        
        # Save current screen state for shake effect
        if self.screen_shake > 0:
            # Apply shake by offsetting the entire screen
            pass  # We'll handle this in the individual draw calls
        
        # Draw health bars
        self.ui_manager.draw_health_bar(50, 80, HEALTH_BAR_WIDTH, HEALTH_BAR_HEIGHT, 
                                      self.player.health, MAX_HEALTH, GREEN, "PLAYER")
        
        self.ui_manager.draw_health_bar(SCREEN_WIDTH - HEALTH_BAR_WIDTH - 50, 80, 
                                      HEALTH_BAR_WIDTH, HEALTH_BAR_HEIGHT, 
                                      self.enemy.health, MAX_HEALTH, RED, "AI FIGHTER")
        
        # Draw fighters with shake effect
        fighter_shake_x = shake_offset_x
        fighter_shake_y = shake_offset_y
        
        # Temporarily adjust positions for shake
        original_player_x = self.player.x
        original_player_y = self.player.y
        original_enemy_x = self.enemy.x
        original_enemy_y = self.enemy.y
        
        self.player.x += fighter_shake_x
        self.player.y += fighter_shake_y
        self.enemy.x += fighter_shake_x
        self.enemy.y += fighter_shake_y
        
        # Draw fighters
        self.player.draw(self.screen)
        self.enemy.draw(self.screen)
        
        # Restore original positions
        self.player.x = original_player_x
        self.player.y = original_player_y
        self.enemy.x = original_enemy_x
        self.enemy.y = original_enemy_y
        
        # Draw hit effects
        for effect in self.hit_effects:
            font = pygame.font.Font(None, 24)
            text_surface = font.render(effect['text'], True, effect['color'])
            alpha = int((effect['timer'] / 60) * 255)
            text_surface.set_alpha(alpha)
            self.screen.blit(text_surface, (effect['x'] - 20, effect['y'] + effect['offset_y']))
        
        # Draw UI elements
        self.ui_manager.draw_game_info(self.player, self.enemy)
        self.ui_manager.draw_chat_system(self.chat_manager.get_response())
        
        # Draw game over screen if needed
        if self.game_over:
            self.ui_manager.draw_game_over_screen(self.player_won)
        
        # Draw pause overlay
        if self.paused:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            pause_text = pygame.font.Font(None, 48).render("PAUSED", True, WHITE)
            pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(pause_text, pause_rect)
    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            # Handle events
            running = self.handle_events()
            
            # Update game logic
            self.update_game_logic()
            
            # Draw everything
            self.draw_everything()
            
            # Update display
            pygame.display.flip()
            self.clock.tick(60)  # 60 FPS
        
        print("👋 Thanks for playing AI Fighter!")