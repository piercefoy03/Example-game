"""
Dodge the Falling Blocks
------------------------
A small arcade-style game built with pygame.

Controls:
- Move: Left/Right arrow keys or A/D
- Pause (during play): P
- Restart (game over): R
- Quit: Esc or window close button
"""

import pygame
import random
import sys

# -----------------------------
# Game Settings
# -----------------------------
WIDTH = 800
HEIGHT = 600
FPS = 60

PLAYER_WIDTH = 70
PLAYER_HEIGHT = 18
PLAYER_SPEED = 8

BLOCK_MIN_SIZE = 20
BLOCK_MAX_SIZE = 40

START_FALL_SPEED = 4
MAX_FALL_SPEED = 12

START_SPAWN_RATE = 30
MIN_SPAWN_RATE = 8

LIVES = 3
INVINCIBILITY_TIME = 1000  # milliseconds

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dodge the Falling Blocks")

clock = pygame.time.Clock()

# Colors
WHITE = (240, 240, 240)
BLACK = (15, 16, 20)
RED = (255, 80, 80)
BLUE = (80, 200, 255)
YELLOW = (255, 200, 80)
GRAY = (170, 170, 170)

# Fonts
font_big = pygame.font.SysFont(None, 64)
font_med = pygame.font.SysFont(None, 36)
font_small = pygame.font.SysFont(None, 24)


# -----------------------------
# Player Class
# -----------------------------
class Player:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH // 2 - PLAYER_WIDTH // 2, HEIGHT - 60, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.lives = LIVES
        self.invincible_until = 0

    def move(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += PLAYER_SPEED

        # Keep player inside screen
        self.rect.x = max(0, min(self.rect.x, WIDTH - PLAYER_WIDTH))

    def draw(self, screen):
        if pygame.time.get_ticks() < self.invincible_until:
            # Blink when invincible
            if (pygame.time.get_ticks() // 100) % 2 == 0:
                pygame.draw.rect(screen, BLUE, self.rect, border_radius=6)
        else:
            pygame.draw.rect(screen, BLUE, self.rect, border_radius=6)

    def hit(self):
        self.lives -= 1
        self.invincible_until = pygame.time.get_ticks() + INVINCIBILITY_TIME


# -----------------------------
# Block Class
# -----------------------------
class Block:
    def __init__(self, speed):
        size = random.randint(BLOCK_MIN_SIZE, BLOCK_MAX_SIZE)
        x = random.randint(0, WIDTH - size)
        self.rect = pygame.Rect(x, -size, size, size)
        self.speed = speed

    def update(self):
        self.rect.y += self.speed

    def draw(self, screen):
        pygame.draw.rect(screen, YELLOW, self.rect, border_radius=4)


# -----------------------------
# Helper Functions
# -----------------------------
def draw_text(surface, text, font, x, y, color, center=True):
    img = font.render(text, True, color)
    rect = img.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(img, rect)


# -----------------------------
# Game Loop
# -----------------------------
def main():
    player = Player()
    blocks = []

    score = 0
    spawn_timer = 0
    spawn_rate = START_SPAWN_RATE
    fall_speed = START_FALL_SPEED

    state = "start"
    paused = False

    while True:
        clock.tick(FPS)

        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                if state == "start":
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        state = "playing"

                elif state == "playing":
                    if event.key == pygame.K_p:
                        paused = not paused

                elif state == "gameover":
                    if event.key == pygame.K_r:
                        main()

        screen.fill(BLACK)

        # -----------------------------
        # Start Screen
        # -----------------------------
        if state == "start":

            draw_text(screen, "DODGE", font_big, WIDTH // 2, HEIGHT // 2 - 80, WHITE)
            draw_text(screen, "the Falling Blocks", font_med, WIDTH // 2, HEIGHT // 2 - 30, GRAY)
            draw_text(screen, "Move with ← → or A / D", font_small, WIDTH // 2, HEIGHT // 2 + 20, GRAY)
            draw_text(screen, "Press ENTER or SPACE to start", font_med, WIDTH // 2, HEIGHT // 2 + 70, WHITE)

        # -----------------------------
        # Playing State
        # -----------------------------
        elif state == "playing":

            if not paused:

                keys = pygame.key.get_pressed()
                player.move(keys)

                score += 1

                # Difficulty increase
                fall_speed = min(MAX_FALL_SPEED, START_FALL_SPEED + score / 200)
                spawn_rate = max(MIN_SPAWN_RATE, START_SPAWN_RATE - score / 200)

                spawn_timer += 1

                if spawn_timer >= spawn_rate:
                    blocks.append(Block(fall_speed))
                    spawn_timer = 0

                for block in blocks:
                    block.update()

                # Remove offscreen blocks
                blocks = [b for b in blocks if b.rect.y < HEIGHT + 50]

                # Collision
                if pygame.time.get_ticks() > player.invincible_until:
                    for block in blocks:
                        if player.rect.colliderect(block.rect):
                            player.hit()

                            if player.lives <= 0:
                                state = "gameover"

            # Draw blocks
            for block in blocks:
                block.draw(screen)

            # Draw player
            player.draw(screen)

            # HUD
            draw_text(screen, f"Score: {score}", font_small, 10, 10, WHITE, center=False)
            draw_text(screen, f"Lives: {player.lives}", font_small, 10, 35, WHITE, center=False)

            if paused:
                draw_text(screen, "PAUSED", font_big, WIDTH // 2, HEIGHT // 2, WHITE)

        # -----------------------------
        # Game Over
        # -----------------------------
        elif state == "gameover":

            draw_text(screen, "GAME OVER", font_big, WIDTH // 2, HEIGHT // 2 - 80, WHITE)
            draw_text(screen, f"Final Score: {score}", font_med, WIDTH // 2, HEIGHT // 2 - 20, GRAY)
            draw_text(screen, "Press R to Restart", font_med, WIDTH // 2, HEIGHT // 2 + 50, WHITE)
            draw_text(screen, "Press ESC to Quit", font_small, WIDTH // 2, HEIGHT // 2 + 100, GRAY)

        pygame.display.flip()


# -----------------------------
# Run Game
# -----------------------------
if __name__ == "__main__":
    main()
