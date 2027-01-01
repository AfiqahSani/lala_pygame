"""
Lala & Friends — Pygame side-scroller prototype
------------------------------------------------
Install:
    python -m pip install pygame

Run:
    python lala_side_scroller.py

Controls:
    Character select: LEFT/RIGHT or A/D, ENTER to start
    Move: LEFT/RIGHT or A/D
    Jump: SPACE / UP / W
    Pause: ESC
    Restart after game over: R
    Return to character select: M

This prototype uses simple drawn placeholder characters and scenery.
Replace the drawing functions with your cropped PNG frames later.
"""

import random
import sys
import pygame

pygame.init()

# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------
WIDTH, HEIGHT = 960, 540
FPS = 60
TITLE = "Lala & Friends"
WORLD_WIDTH = 4200

SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(TITLE)
CLOCK = pygame.time.Clock()

FONT = pygame.font.SysFont("arial", 22)
SMALL_FONT = pygame.font.SysFont("arial", 16)
BIG_FONT = pygame.font.SysFont("arial", 42, bold=True)

# Colours
SKY = (222, 232, 255)
WHITE = (255, 255, 255)
INK = (45, 39, 76)
LAVENDER = (174, 130, 231)
DARK_LAVENDER = (112, 72, 166)
NAVY = (37, 42, 91)
CREAM = (255, 237, 211)
GOLD = (255, 205, 75)
GREEN = (111, 177, 125)
GROUND = (93, 137, 105)
PINK = (246, 166, 205)
BLUE = (110, 166, 226)

# Character roster: visual placeholders until individual art is ready.
CHARACTERS = [
    {"name": "Lala", "subtitle": "Bonus Collector", "main": LAVENDER,
     "accent": NAVY, "special": "20% extra coin chance; rare stars give double points."},
    {"name": "Hijabi Grandma", "subtitle": "The Cheerful Guardian", "main": (184, 116, 205),
     "accent": (78, 55, 102), "special": "Standard abilities (placeholder)."},
    {"name": "Modest Sprinter", "subtitle": "The Swift Runner", "main": (100, 173, 207),
     "accent": (35, 70, 110), "special": "Standard abilities (placeholder)."},
    {"name": "Little Boy", "subtitle": "The Curious Explorer", "main": (245, 190, 130),
     "accent": (65, 94, 145), "special": "Standard abilities (placeholder)."},
    {"name": "Pink Hijabi Princess", "subtitle": "The Royal Adventurer", "main": (242, 155, 205),
     "accent": (126, 65, 130), "special": "Standard abilities (placeholder)."},
]

# Physics
PLAYER_W, PLAYER_H = 38, 54
MOVE_SPEED = 4.6
JUMP_SPEED = -12.5
GRAVITY = 0.62
MAX_FALL_SPEED = 13

# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------
def draw_text(surface, text, font, colour, center):
    image = font.render(text, True, colour)
    rect = image.get_rect(center=center)
    surface.blit(image, rect)


def make_level(character_index):
    """Create a deterministic-feeling platform layout and collectibles."""
    platforms = [
        pygame.Rect(0, 470, 650, 70),
        pygame.Rect(730, 470, 520, 70),
        pygame.Rect(1320, 470, 580, 70),
        pygame.Rect(1980, 470, 580, 70),
        pygame.Rect(2640, 470, 600, 70),
        pygame.Rect(3320, 470, 880, 70),
    ]

    # Floating platforms
    platforms += [
        pygame.Rect(300, 375, 150, 18),
        pygame.Rect(820, 365, 150, 18),
        pygame.Rect(1080, 315, 145, 18),
        pygame.Rect(1480, 370, 160, 18),
        pygame.Rect(1760, 320, 150, 18),
        pygame.Rect(2180, 370, 160, 18),
        pygame.Rect(2460, 310, 150, 18),
        pygame.Rect(2810, 365, 160, 18),
        pygame.Rect(3100, 315, 150, 18),
        pygame.Rect(3520, 370, 160, 18),
        pygame.Rect(3820, 315, 150, 18),
    ]

    coins = []
    for x in range(180, WORLD_WIDTH - 100, 145):
        # Small vertical variation makes the route feel less repetitive.
        y = random.choice([420, 405, 390, 345])
        coins.append({"rect": pygame.Rect(x, y, 18, 18), "rare": False, "taken": False})

    # Add coins above selected floating platforms.
    for p in platforms[6:]:
        coins.append({
            "rect": pygame.Rect(p.centerx - 9, p.top - 35, 18, 18),
            "rare": False,
            "taken": False,
        })

    # Rare stars. Lala's bonus increases the chance of extra coin drops.
    rare_count = 7
    for _ in range(rare_count):
        x = random.randint(250, WORLD_WIDTH - 150)
        y = random.choice([285, 330, 380])
        coins.append({"rect": pygame.Rect(x, y, 22, 22), "rare": True, "taken": False})

    if character_index == 0:
        extra_count = max(1, round(len(coins) * 0.20))
        for _ in range(extra_count):
            x = random.randint(180, WORLD_WIDTH - 100)
            y = random.choice([390, 410, 430])
            coins.append({"rect": pygame.Rect(x, y, 18, 18), "rare": False, "taken": False})

    return platforms, coins


def draw_background(surface, camera_x):
    surface.fill(SKY)

    # Soft hills with parallax movement.
    for i in range(7):
        x = (i * 190 - int(camera_x * 0.28)) % (WIDTH + 220) - 110
        pygame.draw.ellipse(surface, (202, 220, 245), (x, 355, 280, 150))
    for i in range(8):
        x = (i * 170 - int(camera_x * 0.48)) % (WIDTH + 200) - 100
        pygame.draw.ellipse(surface, (185, 215, 205), (x, 410, 250, 110))

    # Decorative clouds
    for i in range(5):
        x = (i * 250 - int(camera_x * 0.12)) % (WIDTH + 160) - 80
        y = 75 + (i % 2) * 55
        pygame.draw.circle(surface, WHITE, (x, y), 22)
        pygame.draw.circle(surface, WHITE, (x + 23, y - 8), 27)
        pygame.draw.circle(surface, WHITE, (x + 48, y), 21)


def draw_platforms(surface, platforms, camera_x):
    for platform in platforms:
        rect = platform.move(-camera_x, 0)
        if rect.right < 0 or rect.left > WIDTH:
            continue
        pygame.draw.rect(surface, GROUND, rect, border_radius=7)
        pygame.draw.rect(surface, (133, 184, 130),
                         (rect.x, rect.y, rect.width, 7), border_radius=5)


def draw_collectibles(surface, coins, camera_x):
    for item in coins:
        if item["taken"]:
            continue
        rect = item["rect"].move(-camera_x, 0)
        if rect.right < 0 or rect.left > WIDTH:
            continue
        if item["rare"]:
            # Simple star-like collectible placeholder.
            pygame.draw.circle(surface, (255, 236, 145), rect.center, 14)
            pygame.draw.circle(surface, (255, 190, 55), rect.center, 9)
            draw_text(surface, "★", SMALL_FONT, WHITE, rect.center)
        else:
            pygame.draw.circle(surface, GOLD, rect.center, 9)
            pygame.draw.circle(surface, (255, 239, 159), (rect.centerx - 3, rect.centery - 3), 3)


def draw_player(surface, rect, character, facing):
    """Temporary character placeholder. Replace with sprite animation later."""
    x, y = rect.x, rect.y
    # Shadow
    pygame.draw.ellipse(surface, (105, 111, 135), (x + 3, y + PLAYER_H - 3, PLAYER_W - 2, 8))

    # Legs and shoes
    pygame.draw.rect(surface, character["accent"], (x + 9, y + 34, 9, 16), border_radius=4)
    pygame.draw.rect(surface, character["accent"], (x + 22, y + 34, 9, 16), border_radius=4)
    pygame.draw.ellipse(surface, WHITE, (x + 4, y + 46, 18, 8))
    pygame.draw.ellipse(surface, WHITE, (x + 19, y + 46, 18, 8))

    # Body
    pygame.draw.rect(surface, CREAM, (x + 5, y + 20, 29, 23), border_radius=9)

    # Head / hijab-inspired silhouette for placeholder roster art.
    pygame.draw.ellipse(surface, character["main"], (x + 4, y, 31, 31))
    pygame.draw.ellipse(surface, CREAM, (x + 12, y + 8, 16, 17))

    # Face direction
    eye_x = x + (24 if facing >= 0 else 15)
    pygame.draw.circle(surface, INK, (eye_x, y + 16), 2)
    pygame.draw.arc(surface, PINK, (x + 15, y + 17, 9, 6), 0, 3.14, 2)

    # Lala's flower marker
    if character["name"] == "Lala":
        fx, fy = x + 9, y + 8
        for dx, dy in [(0, -4), (4, 0), (0, 4), (-4, 0)]:
            pygame.draw.circle(surface, WHITE, (fx + dx, fy + dy), 3)
        pygame.draw.circle(surface, GOLD, (fx, fy), 2)


def reset_player():
    return pygame.Rect(80, 390, PLAYER_W, PLAYER_H), 0.0, False


# ---------------------------------------------------------------------
# Screens
# ---------------------------------------------------------------------
def character_select():
    selected = 0
    while True:
        CLOCK.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RIGHT, pygame.K_d):
                    selected = (selected + 1) % len(CHARACTERS)
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    selected = (selected - 1) % len(CHARACTERS)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return selected

        draw_background(SCREEN, 0)
        draw_text(SCREEN, "Lala & Friends", BIG_FONT, INK, (WIDTH // 2, 75))
        draw_text(SCREEN, "Choose your character", FONT, DARK_LAVENDER, (WIDTH // 2, 120))

        card_w, card_h = 155, 225
        gap = 18
        total = len(CHARACTERS) * card_w + (len(CHARACTERS) - 1) * gap
        start_x = (WIDTH - total) // 2

        for i, character in enumerate(CHARACTERS):
            x = start_x + i * (card_w + gap)
            y = 175
            card = pygame.Rect(x, y, card_w, card_h)
            border = DARK_LAVENDER if i == selected else (205, 194, 228)
            pygame.draw.rect(SCREEN, WHITE, card, border_radius=18)
            pygame.draw.rect(SCREEN, border, card, 4 if i == selected else 2, border_radius=18)

            preview = pygame.Rect(x + 58, y + 43, PLAYER_W, PLAYER_H)
            draw_player(SCREEN, preview, character, 1)
            draw_text(SCREEN, character["name"], SMALL_FONT, INK, (x + card_w // 2, y + 125))
            draw_text(SCREEN, character["subtitle"], SMALL_FONT, DARK_LAVENDER,
                      (x + card_w // 2, y + 151))
            if i == selected:
                draw_text(SCREEN, "SELECTED", SMALL_FONT, DARK_LAVENDER,
                          (x + card_w // 2, y + 190))

        draw_text(SCREEN, "A / D or ← / → to choose     ENTER to play",
                  FONT, INK, (WIDTH // 2, 455))
        draw_text(SCREEN, "Character art is placeholder artwork for now.",
                  SMALL_FONT, DARK_LAVENDER, (WIDTH // 2, 492))
        pygame.display.flip()


def game_loop(character_index):
    character = CHARACTERS[character_index]
    platforms, coins = make_level(character_index)
    player, velocity_y, on_ground = reset_player()
    facing = 1
    camera_x = 0
    score = 0
    paused = False
    game_over = False
    message_timer = 0

    while True:
        CLOCK.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE and not game_over:
                    paused = not paused
                elif game_over and event.key == pygame.K_r:
                    return "restart"
                elif event.key == pygame.K_m:
                    return "menu"
                elif not paused and not game_over and event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    if on_ground:
                        velocity_y = JUMP_SPEED
                        on_ground = False

        keys = pygame.key.get_pressed()

        if not paused and not game_over:
            dx = 0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx -= MOVE_SPEED
                facing = -1
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx += MOVE_SPEED
                facing = 1

            player.x += int(dx)
            player.x = max(0, min(player.x, WORLD_WIDTH - PLAYER_W))

            # Horizontal collision against platforms.
            for p in platforms:
                if player.colliderect(p):
                    if dx > 0:
                        player.right = p.left
                    elif dx < 0:
                        player.left = p.right

            # Vertical movement and landing.
            previous_bottom = player.bottom
            velocity_y = min(velocity_y + GRAVITY, MAX_FALL_SPEED)
            player.y += int(velocity_y)
            on_ground = False

            for p in platforms:
                if player.colliderect(p):
                    if velocity_y >= 0 and previous_bottom <= p.top + 8:
                        player.bottom = p.top
                        velocity_y = 0
                        on_ground = True
                    elif velocity_y < 0:
                        player.top = p.bottom
                        velocity_y = 0

            # Collect coins and rare stars.
            for item in coins:
                if not item["taken"] and player.colliderect(item["rect"]):
                    item["taken"] = True
                    score += 20 if item["rare"] and character_index == 0 else (10 if item["rare"] else 5)
                    message_timer = 35

            # Falling off the level ends this prototype run.
            if player.top > HEIGHT + 80:
                game_over = True

            # Camera follows player, keeping them near the left third.
            camera_x = max(0, min(player.centerx - WIDTH // 3, WORLD_WIDTH - WIDTH))

        draw_background(SCREEN, camera_x)
        draw_platforms(SCREEN, platforms, camera_x)
        draw_collectibles(SCREEN, coins, camera_x)
        screen_player = player.move(-camera_x, 0)
        draw_player(SCREEN, screen_player, character, facing)

        # HUD
        pygame.draw.rect(SCREEN, WHITE, (18, 16, 250, 66), border_radius=14)
        draw_text(SCREEN, f"{character['name']}  |  Score: {score}",
                  FONT, INK, (143, 39))
        draw_text(SCREEN, "Move: A/D or arrows   Jump: SPACE",
                  SMALL_FONT, DARK_LAVENDER, (143, 63))

        progress = min(1, player.centerx / WORLD_WIDTH)
        pygame.draw.rect(SCREEN, (255, 255, 255), (WIDTH - 220, 24, 190, 12), border_radius=6)
        pygame.draw.rect(SCREEN, DARK_LAVENDER,
                         (WIDTH - 220, 24, int(190 * progress), 12), border_radius=6)

        if message_timer > 0:
            draw_text(SCREEN, "+ points!", FONT, DARK_LAVENDER, (WIDTH // 2, 110))
            message_timer -= 1

        if paused:
            pygame.draw.rect(SCREEN, (255, 255, 255), (300, 190, 360, 150), border_radius=20)
            draw_text(SCREEN, "PAUSED", BIG_FONT, INK, (WIDTH // 2, 240))
            draw_text(SCREEN, "Press ESC to continue", FONT, DARK_LAVENDER, (WIDTH // 2, 290))

        if game_over:
            pygame.draw.rect(SCREEN, WHITE, (250, 155, 460, 235), border_radius=22)
            draw_text(SCREEN, "Adventure over!", BIG_FONT, INK, (WIDTH // 2, 215))
            draw_text(SCREEN, f"Final score: {score}", FONT, DARK_LAVENDER, (WIDTH // 2, 270))
            draw_text(SCREEN, "R = play again     M = character select",
                      FONT, INK, (WIDTH // 2, 330))

        pygame.display.flip()


def main():
    while True:
        selected = character_select()
        result = game_loop(selected)
        if result == "restart":
            continue
        # "menu" returns to character selection naturally.


if __name__ == "__main__":
    main()
