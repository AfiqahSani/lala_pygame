import asyncio
from array import array
import math
import random
import sys
import pygame

pygame.init()
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=2)
except pygame.error:
    pass

# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------
WIDTH, HEIGHT = 1000, 600
FPS = 60
TITLE = "The Quest of Knowledge"
WORLD_WIDTH = 5000

SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(TITLE)
CLOCK = pygame.time.Clock()

FONT = pygame.font.SysFont("arial", 22)
SMALL = pygame.font.SysFont("arial", 16)
MEDIUM = pygame.font.SysFont("arial", 26, bold=True)
BIG = pygame.font.SysFont("arial", 44, bold=True)

# ---------------------------------------------------------------------
# Fun sound effects
# ---------------------------------------------------------------------
SAMPLE_RATE = 44100
MUSIC_MUTED = False


def make_tune(notes):
    samples = array("h")

    for frequency, duration in notes:
        sample_count = int(SAMPLE_RATE * duration)
        fade_samples = min(120, sample_count // 4)

        for i in range(sample_count):
            envelope = 1.0
            if i < fade_samples:
                envelope *= i / fade_samples
            if i > sample_count - fade_samples:
                envelope *= (sample_count - i) / fade_samples

            value = int(7000 * envelope * math.sin(2 * math.pi * frequency * i / SAMPLE_RATE))
            samples.append(value)
            samples.append(value)

    if sys.byteorder != "little":
        samples.byteswap()

    return pygame.mixer.Sound(samples.tobytes())


if pygame.mixer.get_init():
    SOUNDS = {
        "jump": make_tune([(250, 0.08), (380, 0.10)]),
        "coin": make_tune([(880, 0.05), (1320, 0.08)]),
        "correct": make_tune([(523, 0.07), (659, 0.07), (784, 0.11)]),
        "incorrect": make_tune([(220, 0.10), (180, 0.14)]),
        "checkpoint": make_tune([(440, 0.07), (554, 0.07), (659, 0.12)]),
        "win": make_tune([(523, 0.10), (659, 0.10), (784, 0.10), (1047, 0.20)]),
    }
else:
    SOUNDS = {}


def play_sound(name):
    if not MUSIC_MUTED and name in SOUNDS:
        SOUNDS[name].play()


# Palette
SKY = (222, 232, 255)
WHITE = (255, 255, 255)
INK = (45, 39, 76)
PURPLE = (112, 72, 166)
LAVENDER = (174, 130, 231)
PALE_LAVENDER = (239, 231, 255)
CREAM = (255, 237, 211)
GOLD = (255, 205, 75)
GREEN = (91, 157, 112)
DARK_GREEN = (65, 119, 87)
PINK = (246, 166, 205)
RED = (190, 75, 85)
BLUE = (110, 166, 226)

# ---------------------------------------------------------------------
# Characters (placeholder visuals until the individual PNGs are ready)
# ---------------------------------------------------------------------
CHARACTERS = [
    {"name": "Lala", "subtitle": "The Curious Problem Solver",
     "main": LAVENDER, "accent": (49, 48, 91)},
    {"name": "Hijabi Grandma", "subtitle": "The Cheerful Guardian",
     "main": (184, 116, 205), "accent": (78, 55, 102)},
    {"name": "Modest Sprinter", "subtitle": "The Swift Adventurer",
     "main": (100, 173, 207), "accent": (35, 70, 110)},
    {"name": "Little Boy", "subtitle": "The Curious Explorer",
     "main": (245, 190, 130), "accent": (65, 94, 145)},
    {"name": "Pink Hijabi Princess", "subtitle": "The Royal Adventurer",
     "main": (242, 155, 205), "accent": (126, 65, 130)},
]

PLAYER_W, PLAYER_H = 40, 56
MOVE_SPEED = 3.0  # automatic forward speed
JUMP_SPEED = -12.5
GRAVITY = 0.62
MAX_FALL_SPEED = 13

# ---------------------------------------------------------------------
# Quest bank
# Answers are deliberately mixed across positions.
# Maths is aimed at roughly age 13+; grammar uses a multiple-choice format.
# ---------------------------------------------------------------------
QUESTS = [
    {
        "type": "MATHEMATICS",
        "story": "A bridge mechanism is locked. Solve the equation to power it.",
        "question": "Solve for x:  3x + 7 = 25",
        "choices": ["x = 4", "x = 5", "x = 6", "x = 7"],
        "answer": 2,
        "explanation": "Subtract 7 from both sides: 3x = 18. Divide by 3, so x = 6.",
    },
    {
        "type": "ENGLISH GRAMMAR",
        "story": "A missing word is blocking the path through the Whispering Woods.",
        "question": "The cat is ____ the tree. (It is higher than the ground, supported by a branch.)",
        "choices": ["up", "in", "under", "over"],
        "answer": 0,
        "explanation": "'Up the tree' means the cat has climbed to a higher position in the tree.",
    },
    {
        "type": "MATHEMATICS",
        "story": "The crystal vault needs the correct value to open.",
        "question": "What is 15% of 240?",
        "choices": ["24", "30", "36", "40"],
        "answer": 2,
        "explanation": "10% of 240 is 24 and 5% is 12. Together, 15% is 36.",
    },
    {
        "type": "ENGLISH GRAMMAR",
        "story": "The talking signpost has forgotten its preposition.",
        "question": "Mira has lived in this town ____ 2021.",
        "choices": ["for", "since", "during", "from"],
        "answer": 1,
        "explanation": "Use 'since' with a starting point in time (2021). Use 'for' with a duration.",
    },
    {
        "type": "MATHEMATICS",
        "story": "The number stones must be arranged in the right order.",
        "question": "Simplify:  2(3a - 4) + 5",
        "choices": ["6a - 8", "6a - 3", "5a + 1", "6a + 1"],
        "answer": 1,
        "explanation": "Expand first: 6a - 8 + 5. Combine constants to get 6a - 3.",
    },
    {
        "type": "ENGLISH GRAMMAR",
        "story": "A sentence on the ancient scroll needs a verb form.",
        "question": "If I ____ enough time, I would learn another language.",
        "choices": ["have", "will have", "had", "am having"],
        "answer": 2,
        "explanation": "This is a second conditional sentence: If + past simple, would + base verb.",
    },
    {
        "type": "MATHEMATICS",
        "story": "The final gate asks for a little geometry.",
        "question": "A triangle has angles of 48 degrees and 67 degrees. What is the third angle?",
        "choices": ["55 degrees", "65 degrees", "75 degrees", "85 degrees"],
        "answer": 1,
        "explanation": "Angles in a triangle total 180 degrees. 180 - 48 - 67 = 65 degrees.",
    },
    {
        "type": "ENGLISH GRAMMAR",
        "story": "The last page is scrambled. Choose the grammatically correct sentence.",
        "question": "Which sentence is correct?",
        "choices": [
            "She don't enjoy reading.",
            "She doesn't enjoys reading.",
            "She doesn't enjoy reading.",
            "She not enjoy reading.",
        ],
        "answer": 2,
        "explanation": "With 'doesn't', use the base form of the verb: 'enjoy'.",
    },
]

# ---------------------------------------------------------------------
# Level layout and quest gates
# ---------------------------------------------------------------------
def build_level():
    platforms = [
        # One continuous ground strip prevents unintended holes and falls.
        pygame.Rect(0, 500, WORLD_WIDTH, 100),
        pygame.Rect(320, 390, 155, 18),
        pygame.Rect(650, 340, 145, 18),
        pygame.Rect(1040, 390, 155, 18),
        pygame.Rect(1380, 340, 150, 18),
        pygame.Rect(1840, 390, 155, 18),
        pygame.Rect(2200, 340, 150, 18),
        pygame.Rect(2690, 390, 155, 18),
        pygame.Rect(3040, 340, 150, 18),
        pygame.Rect(3650, 390, 155, 18),
        pygame.Rect(4100, 340, 160, 18),
        pygame.Rect(4520, 390, 155, 18),
    ]

    # Five knowledge gates. The player must answer the next question to pass.
    gate_xs = [760, 1570, 2420, 3270, 4120]
    gates = [
        {"x": x, "rect": pygame.Rect(x, 365, 30, 135), "cleared": False}
        for x in gate_xs
    ]

    # Coins are optional collectibles; the quest gates are the main progression.
    coins = []
    for x in range(150, WORLD_WIDTH - 100, 135):
        y = random.choice([420, 440, 385])
        coins.append({"rect": pygame.Rect(x, y, 18, 18), "taken": False})

    return platforms, gates, coins


# ---------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------
def draw_text(surface, text, font, colour, center):
    rendered = font.render(text, True, colour)
    surface.blit(rendered, rendered.get_rect(center=center))


def draw_wrapped(surface, text, font, colour, rect, line_gap=5):
    words = text.split()
    lines, current = [], ""
    for word in words:
        test = f"{current} {word}".strip()
        if font.size(test)[0] <= rect.width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    y = rect.y
    for line in lines:
        surface.blit(font.render(line, True, colour), (rect.x, y))
        y += font.get_linesize() + line_gap
    return y


def draw_background(surface, camera_x):
    surface.fill(SKY)

    # Distant hills and trees create a gentle storybook setting.
    for i in range(8):
        x = (i * 190 - int(camera_x * 0.25)) % (WIDTH + 240) - 120
        pygame.draw.ellipse(surface, (202, 220, 245), (x, 350, 300, 170))
    for i in range(9):
        x = (i * 165 - int(camera_x * 0.42)) % (WIDTH + 220) - 110
        pygame.draw.ellipse(surface, (185, 215, 205), (x, 425, 250, 110))

    for i in range(6):
        x = (i * 245 - int(camera_x * 0.12)) % (WIDTH + 180) - 90
        y = 75 + (i % 2) * 55
        pygame.draw.circle(surface, WHITE, (x, y), 22)
        pygame.draw.circle(surface, WHITE, (x + 24, y - 8), 27)
        pygame.draw.circle(surface, WHITE, (x + 50, y), 21)


def draw_platforms(surface, platforms, camera_x):
    for p in platforms:
        r = p.move(-camera_x, 0)
        if r.right < 0 or r.left > WIDTH:
            continue
        pygame.draw.rect(surface, DARK_GREEN, r, border_radius=7)
        pygame.draw.rect(surface, (137, 190, 137), (r.x, r.y, r.width, 8), border_radius=5)


def draw_gates(surface, gates, camera_x):
    for gate in gates:
        if gate["cleared"]:
            continue
        r = gate["rect"].move(-camera_x, 0)
        if -50 < r.x < WIDTH + 50:
            pygame.draw.rect(surface, PURPLE, r, border_radius=9)
            pygame.draw.rect(surface, (218, 198, 255), (r.x + 7, r.y + 8, 16, r.height - 16),
                             border_radius=6)
            draw_text(surface, "?", MEDIUM, WHITE, (r.centerx, r.y - 18))


def draw_level_markers(surface, camera_x, checkpoint_x, checkpoint_active):
    # A visible checkpoint post and the finish flag make the journey readable.
    cx = checkpoint_x - camera_x
    if -40 < cx < WIDTH + 40:
        pygame.draw.rect(surface, PURPLE, (cx, 438, 7, 62), border_radius=3)
        pygame.draw.polygon(surface, GOLD, [(cx + 7, 440), (cx + 38, 450), (cx + 7, 461)])
        draw_text(surface, "CHECKPOINT", SMALL, INK, (cx + 23, 420))
        if checkpoint_active:
            pygame.draw.circle(surface, WHITE, (cx + 4, 438), 5)

    fx = WORLD_WIDTH - 105 - camera_x
    if -50 < fx < WIDTH + 50:
        pygame.draw.rect(surface, INK, (fx, 390, 6, 110), border_radius=2)
        pygame.draw.polygon(surface, PINK, [(fx + 6, 392), (fx + 48, 405), (fx + 6, 420)])
        draw_text(surface, "FINISH", SMALL, INK, (fx + 22, 370))


def draw_coins(surface, coins, camera_x):
    for coin in coins:
        if coin["taken"]:
            continue
        r = coin["rect"].move(-camera_x, 0)
        if -30 < r.x < WIDTH + 30:
            pygame.draw.circle(surface, GOLD, r.center, 10)
            pygame.draw.circle(surface, (255, 240, 166), (r.centerx - 3, r.centery - 3), 3)


def draw_player(surface, rect, character, facing):
    """Temporary drawn character. Replace with the character's PNG animation."""
    x, y = rect.x, rect.y
    pygame.draw.ellipse(surface, (105, 111, 135), (x + 3, y + PLAYER_H - 3, PLAYER_W - 2, 8))
    pygame.draw.rect(surface, character["accent"], (x + 9, y + 37, 9, 14), border_radius=4)
    pygame.draw.rect(surface, character["accent"], (x + 23, y + 37, 9, 14), border_radius=4)
    pygame.draw.ellipse(surface, WHITE, (x + 4, y + 48, 18, 8))
    pygame.draw.ellipse(surface, WHITE, (x + 20, y + 48, 18, 8))
    pygame.draw.rect(surface, CREAM, (x + 5, y + 21, 30, 24), border_radius=9)
    pygame.draw.ellipse(surface, character["main"], (x + 4, y, 32, 34))
    pygame.draw.ellipse(surface, CREAM, (x + 12, y + 9, 17, 18))
    eye_x = x + (24 if facing >= 0 else 16)
    pygame.draw.circle(surface, INK, (eye_x, y + 17), 2)
    pygame.draw.arc(surface, PINK, (x + 16, y + 18, 9, 6), 0, 3.14, 2)
    if character["name"] == "Lala":
        fx, fy = x + 9, y + 8
        for dx, dy in [(0, -4), (4, 0), (0, 4), (-4, 0)]:
            pygame.draw.circle(surface, WHITE, (fx + dx, fy + dy), 3)
        pygame.draw.circle(surface, GOLD, (fx, fy), 2)


def draw_hud(surface, score, seals, total_seals, character):
    pygame.draw.rect(surface, WHITE, (16, 14, 340, 76), border_radius=14)
    draw_text(surface, f"{character['name']}   Score: {score}", FONT, INK, (180, 40))
    draw_text(surface, f"Knowledge Crystals: {seals}/{total_seals}", SMALL, PURPLE, (180, 68))
    pygame.draw.rect(surface, WHITE, (WIDTH - 230, 14, 205, 76), border_radius=12)
    draw_text(surface, "QUEST ADVENTURE", SMALL, PURPLE, (WIDTH - 127, 40))
    sound_status = "OFF" if MUSIC_MUTED else "ON"
    draw_text(surface, f"Sound: {sound_status}  (N)", SMALL, PURPLE, (WIDTH - 127, 68))


# ---------------------------------------------------------------------
# Screens
# ---------------------------------------------------------------------
async def character_select():
    selected = 0
    while True:
        CLOCK.tick(FPS)
        await asyncio.sleep(0)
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
        draw_text(SCREEN, "THE QUEST OF KNOWLEDGE", BIG, INK, (WIDTH // 2, 76))
        draw_text(SCREEN, "Choose your adventurer", FONT, PURPLE, (WIDTH // 2, 124))

        card_w, card_h, gap = 174, 250, 16
        total = len(CHARACTERS) * card_w + (len(CHARACTERS) - 1) * gap
        start_x = (WIDTH - total) // 2

        for i, character in enumerate(CHARACTERS):
            x, y = start_x + i * (card_w + gap), 175
            card = pygame.Rect(x, y, card_w, card_h)
            border = PURPLE if i == selected else (205, 194, 228)
            pygame.draw.rect(SCREEN, WHITE, card, border_radius=18)
            pygame.draw.rect(SCREEN, border, card, 4 if i == selected else 2, border_radius=18)
            preview = pygame.Rect(x + 67, y + 38, PLAYER_W, PLAYER_H)
            draw_player(SCREEN, preview, character, 1)
            draw_text(SCREEN, character["name"], SMALL, INK, (x + card_w // 2, y + 125))
            draw_text(SCREEN, character["subtitle"], SMALL, PURPLE, (x + card_w // 2, y + 153))
            if i == selected:
                draw_text(SCREEN, "SELECTED", SMALL, PURPLE, (x + card_w // 2, y + 207))

        draw_text(SCREEN, "A / D or <- / -> to choose     ENTER to begin",
                  FONT, INK, (WIDTH // 2, 475))
        draw_text(SCREEN, "Every adventurer must solve quests to restore the Knowledge Crystals.",
                  SMALL, PURPLE, (WIDTH // 2, 520))
        pygame.display.flip()


async def intro_screen():
    waiting = True
    while waiting:
        CLOCK.tick(FPS)
        await asyncio.sleep(0)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                waiting = False

        draw_background(SCREEN, 0)
        panel = pygame.Rect(115, 115, 770, 370)
        pygame.draw.rect(SCREEN, WHITE, panel, border_radius=24)
        draw_text(SCREEN, "THE KINGDOM OF PAGES", BIG, PURPLE, (WIDTH // 2, 170))
        story = (
            "The Kingdom of Pages is losing its stories. The Great Storybook has "
            "scattered its pages, and five Knowledge Crystals have gone dark. "
            "Without them, words become jumbled and the kingdom's number paths "
            "stop working.\n\nLala must travel through the kingdom, solve the "
            "challenges left by its guardians, and restore the crystals. Jump, "
            "explore and collect coins - but the real way forward is to think!"
        )
        y = draw_wrapped(SCREEN, story, FONT, INK, pygame.Rect(165, 225, 670, 170), 8)
        draw_text(SCREEN, "Press ENTER to begin your quest", MEDIUM, PURPLE, (WIDTH // 2, 435))
        pygame.display.flip()


async def show_quest(quest, quest_number, total_quests):
    """Question screen. Returns True for correct, False for incorrect."""
    selected = 0
    feedback = None
    feedback_timer = 0

    while True:
        CLOCK.tick(FPS)
        await asyncio.sleep(0)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if feedback is not None:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        return feedback
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                    selected = event.key - pygame.K_1
                    feedback = selected == quest["answer"]
                elif event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % 4
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % 4
                elif event.key == pygame.K_RETURN:
                    feedback = selected == quest["answer"]

        draw_background(SCREEN, 0)
        panel = pygame.Rect(90, 55, 820, 490)
        pygame.draw.rect(SCREEN, WHITE, panel, border_radius=24)
        draw_text(SCREEN, f"KNOWLEDGE GATE  {quest_number}/{total_quests}",
                  SMALL, PURPLE, (WIDTH // 2, 91))
        draw_text(SCREEN, quest["type"], MEDIUM, INK, (WIDTH // 2, 133))
        draw_wrapped(SCREEN, quest["story"], SMALL, PURPLE, pygame.Rect(145, 160, 710, 42))
        draw_wrapped(SCREEN, quest["question"], MEDIUM, INK, pygame.Rect(145, 210, 710, 75), 6)

        for i, choice in enumerate(quest["choices"]):
            r = pygame.Rect(145, 300 + i * 47, 710, 39)
            bg = PALE_LAVENDER if i == selected else (247, 247, 252)
            if feedback is not None and i == quest["answer"]:
                bg = (218, 244, 220)
            pygame.draw.rect(SCREEN, bg, r, border_radius=10)
            pygame.draw.rect(SCREEN, (205, 194, 228), r, 1, border_radius=10)
            label = f"{i + 1}.  {choice}"
            SCREEN.blit(SMALL.render(label, True, INK), (r.x + 15, r.y + 10))

        if feedback is None:
            draw_text(SCREEN, "Press 1-4 to answer, or use UP / DOWN and ENTER.",
                      SMALL, PURPLE, (WIDTH // 2, 510))
        else:
            if feedback:
                draw_text(SCREEN, "Correct! The Knowledge Crystal is restored.",
                          MEDIUM, DARK_GREEN, (WIDTH // 2, 505))
            else:
                draw_text(SCREEN, "Not quite. The correct answer is highlighted.",
                          SMALL, RED, (WIDTH // 2, 495))
                draw_wrapped(SCREEN, quest["explanation"], SMALL, INK,
                             pygame.Rect(145, 520, 710, 45), 2)
                # Panel needs a little extra room for the explanation; keep it readable.
                pygame.draw.rect(SCREEN, WHITE, (90, 540, 820, 55), border_radius=10)
                draw_wrapped(SCREEN, quest["explanation"], SMALL, INK,
                             pygame.Rect(115, 548, 770, 40), 1)
            draw_text(SCREEN, "Press ENTER to continue.",
                      SMALL, PURPLE, (WIDTH // 2, 575))

        pygame.display.flip()


# ---------------------------------------------------------------------
# Main gameplay
# ---------------------------------------------------------------------
async def game_loop(character_index):
    global MUSIC_MUTED
    character = CHARACTERS[character_index]
    platforms, gates, coins = build_level()
    player = pygame.Rect(75, 420, PLAYER_W, PLAYER_H)
    velocity_y = 0.0
    on_ground = False
    facing = 1
    camera_x = 0
    checkpoint_x = 2500
    respawn_x = 75
    checkpoint_active = False
    score = 0
    seals = 0
    quest_index = 0
    paused = False
    completed = False
    game_over = False
    win_sound_played = False

    # Use five of the question bank in this run; shuffle so repeat plays vary.
    quest_order = list(range(len(QUESTS)))
    random.shuffle(quest_order)
    selected_quests = [QUESTS[i] for i in quest_order[:len(gates)]]

    while True:
        CLOCK.tick(FPS)
        await asyncio.sleep(0)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE and not completed and not game_over:
                    paused = not paused
                elif event.key == pygame.K_r and (completed or game_over):
                    return "restart"
                elif event.key == pygame.K_m:
                    return "menu"
                elif event.key == pygame.K_n:
                    MUSIC_MUTED = not MUSIC_MUTED
                elif not paused and not completed and not game_over and event.key in (
                    pygame.K_SPACE, pygame.K_UP, pygame.K_w
                ):
                    if on_ground:
                        velocity_y = JUMP_SPEED
                        on_ground = False
                        play_sound("jump")

        keys = pygame.key.get_pressed()

        if not paused and not completed and not game_over:
            # Lala keeps moving forward automatically; the player controls jumps only.
            dx = MOVE_SPEED
            facing = 1

            # Stop the player at the next uncleared gate.
            next_gate = next((g for g in gates if not g["cleared"]), None)
            if next_gate:
                if dx > 0 and player.right + dx > next_gate["x"]:
                    dx = max(0, next_gate["x"] - player.right)

            player.x += int(dx)
            player.x = max(0, min(player.x, WORLD_WIDTH - PLAYER_W))

            # Horizontal collisions.
            for p in platforms:
                if player.colliderect(p):
                    if dx > 0:
                        player.right = p.left
                    elif dx < 0:
                        player.left = p.right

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

            # Coin collection.
            for coin in coins:
                if not coin["taken"] and player.colliderect(coin["rect"]):
                    coin["taken"] = True
                    score += 5
                    play_sound("coin")

            # Trigger a question when Lala reaches an uncleared gate.
            if next_gate and player.right >= next_gate["x"] - 1:
                player.right = next_gate["x"]
                paused = True
                is_correct = await show_quest(selected_quests[quest_index], quest_index + 1, len(gates))
                paused = False
                if is_correct:
                    play_sound("correct")
                    next_gate["cleared"] = True
                    seals += 1
                    score += 100
                    quest_index += 1
                else:
                    play_sound("incorrect")
                    # Incorrect responses teach through an explanation, then let the player retry.
                    # The gate remains closed and the same question is presented again.
                    while not is_correct:
                        is_correct = await show_quest(selected_quests[quest_index], quest_index + 1, len(gates))
                        if not is_correct:
                            play_sound("incorrect")
                    play_sound("correct")
                    next_gate["cleared"] = True
                    seals += 1
                    score += 100
                    quest_index += 1

            # Activate the single mid-journey checkpoint once reached.
            if player.centerx >= checkpoint_x and not checkpoint_active:
                checkpoint_active = True
                respawn_x = checkpoint_x + 35
                play_sound("checkpoint")

            # Safety recovery: if a future level edit creates a fall, respawn
            # at the checkpoint (or the start) instead of ending the run.
            if player.top > HEIGHT + 100:
                player.x = respawn_x
                player.y = 420
                velocity_y = 0
                on_ground = False

            camera_x = max(0, min(player.centerx - WIDTH // 3, WORLD_WIDTH - WIDTH))

            if seals == len(gates) and player.right >= WORLD_WIDTH - 125:
                completed = True

        draw_background(SCREEN, camera_x)
        draw_platforms(SCREEN, platforms, camera_x)
        draw_coins(SCREEN, coins, camera_x)
        draw_gates(SCREEN, gates, camera_x)
        draw_level_markers(SCREEN, camera_x, checkpoint_x, checkpoint_active)
        draw_player(SCREEN, player.move(-camera_x, 0), character, facing)
        draw_hud(SCREEN, score, seals, len(gates), character)

        if paused and not completed and not game_over:
            pygame.draw.rect(SCREEN, WHITE, (310, 215, 380, 130), border_radius=20)
            draw_text(SCREEN, "PAUSED", BIG, INK, (WIDTH // 2, 260))
            draw_text(SCREEN, "Press ESC to continue", FONT, PURPLE, (WIDTH // 2, 310))

        if game_over:
            pygame.draw.rect(SCREEN, WHITE, (245, 180, 510, 230), border_radius=22)
            draw_text(SCREEN, "Try again!", BIG, INK, (WIDTH // 2, 245))
            draw_text(SCREEN, f"Crystals restored: {seals}/{len(gates)}",
                      FONT, PURPLE, (WIDTH // 2, 305))
            draw_text(SCREEN, "R = restart     M = character select",
                      FONT, INK, (WIDTH // 2, 360))

        if completed:
            if not win_sound_played:
                play_sound("win")
                win_sound_played = True
            pygame.draw.rect(SCREEN, WHITE, (190, 150, 620, 300), border_radius=24)
            draw_text(SCREEN, "THE KINGDOM IS RESTORED!", BIG, PURPLE, (WIDTH // 2, 220))
            draw_text(SCREEN, "Lala brought the pages together with curiosity and courage.",
                      SMALL, INK, (WIDTH // 2, 275))
            draw_text(SCREEN, f"Final score: {score}", MEDIUM, INK, (WIDTH // 2, 325))
            draw_text(SCREEN, "R = play again     M = choose another character",
                      FONT, PURPLE, (WIDTH // 2, 390))

        pygame.display.flip()


async def main():
    while True:
        selected = await character_select()
        await intro_screen()
        result = await game_loop(selected)
        if result == "restart":
            continue
        await asyncio.sleep(0)


if __name__ == "__main__":
    asyncio.run(main())
