"""
Fighter character class with human-like appearance and animations
"""

import pygame
import math
import random
from .config import *

class Fighter:
    def __init__(self, x, y, color, is_player=True, name="Fighter"):
        # Position and basic properties
        self.x = x
        self.y = y
        self.base_y = y  # For breathing animation
        self.color = color
        self.name = name
        self.health = MAX_HEALTH
        self.is_player = is_player
        
        # Jump mechanics
        self.velocity_y = 0
        self.is_jumping = False
        self.jump_cooldown = 0
        
        # Animation
        self.animation_timer = 0
        self.breathing_offset = 0
        
        # Combat state
        self.is_attacking = False
        self.attack_type = None
        self.attack_timer = 0
        self.attack_offset_x = 0  # For attack animations
        self.is_blocking = False
        self.block_type = None
        self.block_timer = 0
        self.facing_right = is_player  # Default facing direction
        self.attack_side = "right" if is_player else "left"  # Attack direction
        
        # Hit animation
        self.is_hit = False
        self.hit_timer = 0
        self.hit_offset_x = 0  # For hit recoil
        self.hit_flash_color = None
        
        # AI specific properties
        if not is_player:
            self.player_punch_count = 0
            self.player_kick_count = 0
            self.ai_action_timer = 0
            self.current_ai_action = "Ready to fight!"
            self.last_chat_message = "Let's see what you got!"
    
    def jump(self):
        """Make the fighter jump"""
        if not self.is_jumping and self.jump_cooldown <= 0:
            self.velocity_y = JUMP_FORCE
            self.is_jumping = True
            self.jump_cooldown = JUMP_COOLDOWN
    
    def move(self, direction):
        """Move the fighter left or right"""
        if direction == "left":
            self.x = max(50, self.x - FIGHTER_SPEED)
            self.facing_right = False
            self.attack_side = "left"
        elif direction == "right":
            self.x = min(SCREEN_WIDTH - 50, self.x + FIGHTER_SPEED)
            self.facing_right = True
            self.attack_side = "right"
    
    def update(self):
        """Update fighter state and animations"""
        # Update timers
        self.animation_timer += 1
        
        # Jump physics
        if self.is_jumping or self.y < self.base_y:
            self.velocity_y += GRAVITY
            self.y += self.velocity_y
            
            # Check if landed
            if self.y >= self.base_y:
                self.y = self.base_y
                self.velocity_y = 0
                self.is_jumping = False
        
        # Update jump cooldown
        if self.jump_cooldown > 0:
            self.jump_cooldown -= 1
        
        # Hit animation
        if self.hit_timer > 0:
            self.hit_timer -= 1
            # Gradual recoil recovery
            if self.hit_offset_x > 0:
                self.hit_offset_x = max(0, self.hit_offset_x - 2)
            else:
                self.hit_offset_x = min(0, self.hit_offset_x + 2)
            
            if self.hit_timer <= 0:
                self.is_hit = False
                self.hit_offset_x = 0
                self.hit_flash_color = None
        
        # Breathing animation (only when not jumping and not hit)
        if not self.is_jumping and not self.is_hit:
            self.breathing_offset = math.sin(self.animation_timer * IDLE_ANIMATION_SPEED) * BREATHING_AMPLITUDE
        
        # Combat timers and effects
        if self.attack_timer > 0:
            self.attack_timer -= 1
            
            # Add attack effect offset
            if self.is_attacking:
                attack_progress = self.attack_timer / ATTACK_DURATION
                if self.attack_type == "punch":
                    # Quick extend and retract motion
                    self.attack_offset_x = math.sin(attack_progress * math.pi) * 15
                elif self.attack_type == "kick":
                    # Smooth kick motion
                    self.attack_offset_x = math.sin(attack_progress * math.pi) * 10
            
            if self.attack_timer <= 0:
                self.is_attacking = False
                self.attack_type = None
                self.attack_offset_x = 0
                
        if self.block_timer > 0:
            self.block_timer -= 1
            if self.block_timer <= 0:
                self.is_blocking = False
                self.block_type = None
    
    def take_damage(self, amount):
        """Take damage and trigger hit animation"""
        self.health = max(0, self.health - amount)
        self.is_hit = True
        self.hit_timer = 15  # Hit animation frames
        # Recoil direction based on position
        self.hit_offset_x = 10 if self.is_player else -10
        self.hit_flash_color = RED  # Flash red when hit
    
    def punch(self):
        """Execute a punch attack"""
        if not self.is_attacking and not self.is_blocking:
            self.is_attacking = True
            self.attack_type = "punch"
            self.attack_timer = ATTACK_DURATION
    
    def kick(self):
        """Execute a kick attack"""
        if not self.is_attacking and not self.is_blocking:
            self.is_attacking = True
            self.attack_type = "kick"
            self.attack_timer = ATTACK_DURATION
    
    def block_punch(self):
        """Block high attacks"""
        if not self.is_attacking and not self.is_blocking:
            self.is_blocking = True
            self.block_type = "punch"
            self.block_timer = BLOCK_DURATION
    
    def block_kick(self):
        """Block low attacks"""
        if not self.is_attacking and not self.is_blocking:
            self.is_blocking = True
            self.block_type = "kick"
            self.block_timer = BLOCK_DURATION
        elif direction == "right" and self.x < SCREEN_WIDTH - FIGHTER_WIDTH - 50:
            self.x += FIGHTER_SPEED
    
    def punch(self):
        """Execute punch attack"""
        if not self.is_attacking and not self.is_blocking:
            self.is_attacking = True
            self.attack_type = "punch"
            self.attack_timer = ATTACK_DURATION
            if not self.is_player:
                self.current_ai_action = "Throwing Punch!"
    
    def kick(self):
        """Execute kick attack"""
        if not self.is_attacking and not self.is_blocking:
            self.is_attacking = True
            self.attack_type = "kick"
            self.attack_timer = ATTACK_DURATION
            if not self.is_player:
                self.current_ai_action = "Kicking!"
    
    def block_punch(self):
        """Block punch attacks"""
        if not self.is_attacking and not self.is_blocking:
            self.is_blocking = True
            self.block_type = "punch"
            self.block_timer = BLOCK_DURATION
            if not self.is_player:
                self.current_ai_action = "Blocking Punches"
    
    def block_kick(self):
        """Block kick attacks"""
        if not self.is_attacking and not self.is_blocking:
            self.is_blocking = True
            self.block_type = "kick"
            self.block_timer = BLOCK_DURATION
            if not self.is_player:
                self.current_ai_action = "Blocking Kicks"
    
    def attack_random(self):
        """AI performs random attack"""
        if not self.is_attacking and not self.is_blocking:
            if random.choice([True, False]):
                self.punch()
            else:
                self.kick()
    
    def get_attack_rect(self):
        """Get attack collision rectangle"""
        if self.is_attacking:
            if self.is_player:
                return pygame.Rect(self.x + FIGHTER_WIDTH, self.y + 20, ATTACK_RANGE, 40)
            else:
                return pygame.Rect(self.x - ATTACK_RANGE, self.y + 20, ATTACK_RANGE, 40)
        return None
    
    def get_rect(self):
        """Get fighter collision rectangle"""
        return pygame.Rect(self.x, self.y + self.breathing_offset, FIGHTER_WIDTH, FIGHTER_HEIGHT)
    
    def take_damage(self, damage):
        """Apply damage to fighter"""
        self.health -= damage
        if self.health < 0:
            self.health = 0
    
    def draw(self, screen):
        """Draw the fighter with human-like appearance"""
        # Calculate position with breathing animation
        draw_y = self.y + self.breathing_offset
        
        # Body (torso)
        body_rect = pygame.Rect(self.x + 10, draw_y + 25, 20, 40)
        pygame.draw.rect(screen, self.color, body_rect, border_radius=5)
        
        # Head
        head_center = (self.x + FIGHTER_WIDTH // 2, int(draw_y + HEAD_RADIUS + 5))
        pygame.draw.circle(screen, self.color, head_center, HEAD_RADIUS)
        
        # Arms
        arm_color = tuple(max(0, c - 30) for c in self.color)  # Darker shade
        
        if self.is_attacking and self.attack_type == "punch":
            if self.attack_side == "right":
                # Right arm extended
                pygame.draw.line(screen, arm_color, 
                               (self.x + 30, draw_y + 35), 
                               (self.x + 55, draw_y + 30), 5)
                # Left arm normal
                pygame.draw.line(screen, arm_color, 
                               (self.x + 10, draw_y + 35), 
                               (self.x + 5, draw_y + 45), 5)
            else:
                # Left arm extended
                pygame.draw.line(screen, arm_color, 
                               (self.x + 10, draw_y + 35), 
                               (self.x - 15, draw_y + 30), 5)
                # Right arm normal
                pygame.draw.line(screen, arm_color, 
                               (self.x + 30, draw_y + 35), 
                               (self.x + 35, draw_y + 45), 5)
        else:
            # Normal arms
            pygame.draw.line(screen, arm_color, 
                           (self.x + 10, draw_y + 35), 
                           (self.x + 5, draw_y + 50), 5)
            pygame.draw.line(screen, arm_color, 
                           (self.x + 30, draw_y + 35), 
                           (self.x + 35, draw_y + 50), 5)
        
        # Legs
        leg_color = tuple(max(0, c - 20) for c in self.color)  # Slightly darker
        
        if self.is_attacking and self.attack_type == "kick":
            # Extended leg for kick
            if self.attack_side == "right":
                # Right leg extended
                pygame.draw.line(screen, leg_color, 
                               (self.x + 25, draw_y + 65), 
                               (self.x + 45, draw_y + 70), 6)
                # Left leg normal
                pygame.draw.line(screen, leg_color, 
                               (self.x + 15, draw_y + 65), 
                               (self.x + 15, draw_y + 85), 6)
            else:
                # Left leg extended
                pygame.draw.line(screen, leg_color, 
                               (self.x + 15, draw_y + 65), 
                               (self.x - 5, draw_y + 70), 6)
                # Right leg normal
                pygame.draw.line(screen, leg_color, 
                               (self.x + 25, draw_y + 65), 
                               (self.x + 25, draw_y + 85), 6)
        else:
            # Normal legs
            pygame.draw.line(screen, leg_color, 
                           (self.x + 15, draw_y + 65), 
                           (self.x + 15, draw_y + 85), 6)
            pygame.draw.line(screen, leg_color, 
                           (self.x + 25, draw_y + 65), 
                           (self.x + 25, draw_y + 85), 6)
        
        # Eyes
        eye_color = WHITE if not self.is_blocking else YELLOW
        pygame.draw.circle(screen, eye_color, (self.x + 17, draw_y + 12), 3)
        pygame.draw.circle(screen, eye_color, (self.x + 23, draw_y + 12), 3)
        pygame.draw.circle(screen, BLACK, (self.x + 17, draw_y + 12), 1)
        pygame.draw.circle(screen, BLACK, (self.x + 23, draw_y + 12), 1)
        
        # Attack effects
        if self.is_attacking:
            effect_x = self.x + 55 if self.attack_side == "right" else self.x - 15
            if self.attack_type == "punch":
                # Punch effect circles
                for i in range(3):
                    radius = (self.attack_timer / ATTACK_DURATION) * 8
                    offset_x = random.randint(-5, 5)
                    offset_y = random.randint(-5, 5)
                    center = (effect_x + offset_x, draw_y + 30 + offset_y)
                    pygame.draw.circle(screen, YELLOW, center, radius)
                
                # Motion lines
                if self.attack_timer > ATTACK_DURATION * 0.5:
                    for i in range(2):
                        if self.attack_side == "right":
                            start_x = effect_x - 10
                            end_x = effect_x + 5
                        else:
                            start_x = effect_x + 10
                            end_x = effect_x - 5
                        pygame.draw.line(screen, WHITE,
                                       (start_x, draw_y + 25 + i * 10),
                                       (end_x, draw_y + 30 + i * 5), 2)
            
            elif self.attack_type == "kick":
                # Kick effect triangles
                kick_x = self.x + 45 if self.attack_side == "right" else self.x - 5
                direction = 1 if self.attack_side == "right" else -1
                points = [
                    (kick_x, draw_y + 70),
                    (kick_x + (10 * direction), draw_y + 65),
                    (kick_x + (10 * direction), draw_y + 75)
                ]
                if self.attack_timer > ATTACK_DURATION * 0.3:
                    pygame.draw.polygon(screen, YELLOW, points)
                
                # Motion blur
                if self.attack_timer > ATTACK_DURATION * 0.5:
                    blur_points = [
                        (points[0][0] - (5 * direction), points[0][1]),
                        (points[1][0] - (5 * direction), points[1][1]),
                        (points[2][0] - (5 * direction), points[2][1])
                    ]
                    pygame.draw.polygon(screen, WHITE, blur_points, 1)
        
        # Hit effect
        if self.is_hit:
            # Flash the character with hit color
            if self.hit_flash_color:
                pygame.draw.circle(screen, self.hit_flash_color, 
                                (self.x + 20 + self.hit_offset_x, draw_y + 30), 
                                25, 2)  # Outline flash
            
            # Add hit particles
            if self.hit_timer > 10:
                for _ in range(3):
                    particle_x = self.x + 20 + random.randint(-15, 15)
                    particle_y = draw_y + 30 + random.randint(-15, 15)
                    pygame.draw.circle(screen, YELLOW, (particle_x, particle_y), 2)
        
        # Blocking effect
        if self.is_blocking:
            shield_center = (self.x + FIGHTER_WIDTH // 2, int(draw_y + FIGHTER_HEIGHT // 2))
            pygame.draw.circle(screen, BLUE, shield_center, 35, 3)
            
        # Attack effect
        attack_rect = self.get_attack_rect()
        if attack_rect:
            effect_color = YELLOW if self.attack_type == "punch" else RED
            pygame.draw.rect(screen, effect_color, attack_rect, 3, border_radius=5)
            
            # Add impact particles
            for i in range(3):
                particle_x = attack_rect.centerx + random.randint(-10, 10)
                particle_y = attack_rect.centery + random.randint(-10, 10)
                pygame.draw.circle(screen, effect_color, (particle_x, particle_y), 2)