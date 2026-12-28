
import pygame
import random
import math
import sys

pygame.init()

# ================= SETTINGS =================

WIDTH, HEIGHT = 1920, 1080
FPS = 60

screen = pygame.display.set_mode(
    (WIDTH, HEIGHT), pygame.RESIZABLE
)

pygame.display.set_caption("NEON SURVIVAL | DARK CYBERPUNK")

canvas = pygame.Surface((WIDTH, HEIGHT))
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("arial", 32, bold=True)
BIG_FONT = pygame.font.SysFont("arial", 100, bold=True)
SMALL_FONT = pygame.font.SysFont("arial", 22)

BLACK = (7, 6, 15)
WHITE = (240, 245, 255)
CYAN = (0, 230, 255)
PINK = (255, 40, 130)
RED = (255, 55, 70)
GREEN = (50, 255, 140)
PURPLE = (150, 70, 255)

# ================= GAME DATA =================

player = pygame.Vector2(WIDTH / 2, HEIGHT / 2)
player_speed = 520
player_health = 100

score = 0
wave = 1

bullets = []
enemies = []
particles = []

shoot_timer = 0
spawn_timer = 0

game_state = "menu"
fullscreen = False

# ================= BACKGROUND =================

def draw_background():
    canvas.fill((9, 8, 18))

    # Dark industrial floor
    pygame.draw.rect(
        canvas,
        (13, 12, 25),
        (0, 0, WIDTH, HEIGHT)
    )

    # Dark futuristic buildings
    random.seed(42)

    for i in range(35):
        x = i * 60
        h = random.randint(100, 300)

        pygame.draw.rect(
            canvas,
            (15, 13, 29),
            (x, 0, 48, h)
        )

        pygame.draw.line(
            canvas,
            (55, 20, 65),
            (x, h),
            (x + 48, h),
            2
        )

        for wy in range(25, h - 15, 35):
            pygame.draw.rect(
                canvas,
                (85, 25, 65),
                (x + 10, wy, 5, 9)
            )

    random.seed()

    # Neon floor grid
    for x in range(0, WIDTH, 100):
        pygame.draw.line(
            canvas,
            (30, 17, 43),
            (x, 0),
            (x, HEIGHT),
            1
        )

    for y in range(0, HEIGHT, 100):
        pygame.draw.line(
            canvas,
            (30, 17, 43),
            (0, y),
            (WIDTH, y),
            1
        )

    # Neon arena borders
    pygame.draw.rect(
        canvas,
        (100, 15, 65),
        (8, 8, WIDTH - 16, HEIGHT - 16),
        3
    )

    # Neon corners
    for x, y in [
        (20, 20),
        (WIDTH - 20, 20),
        (20, HEIGHT - 20),
        (WIDTH - 20, HEIGHT - 20)
    ]:
        pygame.draw.circle(
            canvas,
            (255, 35, 100),
            (x, y),
            9
        )

    # Warning lines
    for i in range(0, WIDTH, 180):
        pygame.draw.line(
            canvas,
            (65, 20, 75),
            (i, HEIGHT - 12),
            (i + 80, HEIGHT - 12),
            4
        )


# ================= TEXT =================

def draw_text(surface, value, font, color, x, y, center=False):
    image = font.render(str(value), True, color)
    rect = image.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    surface.blit(image, rect)


# ================= ENEMIES =================

def spawn_enemy():

    side = random.randint(0, 3)

    if side == 0:
        pos = pygame.Vector2(
            random.randint(0, WIDTH), -50
        )

    elif side == 1:
        pos = pygame.Vector2(
            WIDTH + 50, random.randint(0, HEIGHT)
        )

    elif side == 2:
        pos = pygame.Vector2(
            random.randint(0, WIDTH), HEIGHT + 50
        )

    else:
        pos = pygame.Vector2(
            -50, random.randint(0, HEIGHT)
        )

    enemy_type = random.choices(
        ["normal", "fast", "tank"],
        weights=[65, 25, 10]
    )[0]

    if enemy_type == "normal":
        enemies.append({
            "pos": pos,
            "speed": 150 + wave * 5,
            "hp": 2,
            "radius": 25,
            "color": PINK
        })

    elif enemy_type == "fast":
        enemies.append({
            "pos": pos,
            "speed": 270 + wave * 5,
            "hp": 1,
            "radius": 17,
            "color": CYAN
        })

    else:
        enemies.append({
            "pos": pos,
            "speed": 85 + wave * 3,
            "hp": 7,
            "radius": 39,
            "color": PURPLE
        })


# ================= EXPLOSIONS =================

def explosion(pos, color, amount=12):

    for _ in range(amount):

        angle = random.uniform(0, math.tau)
        speed = random.uniform(70, 400)

        particles.append({
            "pos": pygame.Vector2(pos),
            "vel": pygame.Vector2(
                math.cos(angle),
                math.sin(angle)
            ) * speed,
            "life": random.uniform(0.3, 0.8),
            "color": color,
            "size": random.randint(3, 9)
        })


# ================= RESET GAME =================

def reset_game():

    global player
    global player_health
    global score
    global wave
    global bullets
    global enemies
    global particles
    global shoot_timer
    global spawn_timer
    global game_state

    player = pygame.Vector2(
        WIDTH / 2, HEIGHT / 2
    )

    player_health = 100
    score = 0
    wave = 1

    bullets = []
    enemies = []
    particles = []

    shoot_timer = 0
    spawn_timer = 0

    game_state = "playing"


# ================= MAIN LOOP =================

running = True

while running:

    dt = min(clock.tick(FPS) / 1000, 0.033)

    window_width, window_height = screen.get_size()

    mouse_x, mouse_y = pygame.mouse.get_pos()

    mouse_pos = pygame.Vector2(
        mouse_x * WIDTH / max(1, window_width),
        mouse_y * HEIGHT / max(1, window_height)
    )

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.VIDEORESIZE:
            screen = pygame.display.set_mode(
                event.size,
                pygame.RESIZABLE
            )
            fullscreen = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                if fullscreen:
                    screen = pygame.display.set_mode(
                        (WIDTH, HEIGHT),
                        pygame.RESIZABLE
                    )
                    fullscreen = False

                else:
                    running = False

            if event.key == pygame.K_F11:

                fullscreen = not fullscreen

                if fullscreen:
                    screen = pygame.display.set_mode(
                        (0, 0),
                        pygame.FULLSCREEN
                    )

                else:
                    screen = pygame.display.set_mode(
                        (WIDTH, HEIGHT),
                        pygame.RESIZABLE
                    )

            if event.key == pygame.K_RETURN:

                if game_state in ("menu", "gameover"):
                    reset_game()

        if event.type == pygame.MOUSEBUTTONDOWN:

            if game_state in ("menu", "gameover"):
                reset_game()

    # ================= DRAW BACKGROUND =================

    draw_background()

    # ================= MENU =================

    if game_state == "menu":

        draw_text(
            canvas,
            "NEON SURVIVAL",
            BIG_FONT,
            CYAN,
            WIDTH // 2,
            350,
            True
        )

        draw_text(
            canvas,
            "DARK CYBERPUNK ARENA",
            FONT,
            PINK,
            WIDTH // 2,
            455,
            True
        )

        draw_text(
            canvas,
            "SURVIVE THE ENEMY WAVES",
            FONT,
            WHITE,
            WIDTH // 2,
            520,
            True
        )

        draw_text(
            canvas,
            "WASD : MOVE",
            FONT,
            GREEN,
            WIDTH // 2,
            620,
            True
        )

        draw_text(
            canvas,
            "MOUSE : AIM & SHOOT",
            FONT,
            GREEN,
            WIDTH // 2,
            675,
            True
        )

        draw_text(
            canvas,
            "CLICK OR PRESS ENTER TO START",
            FONT,
            PINK,
            WIDTH // 2,
            780,
            True
        )

        draw_text(
            canvas,
            "F11 : FULLSCREEN     ESC : EXIT",
            SMALL_FONT,
            WHITE,
            WIDTH // 2,
            860,
            True
        )

    # ================= GAMEPLAY =================

    elif game_state == "playing":

        keys = pygame.key.get_pressed()

        movement = pygame.Vector2(0, 0)

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            movement.y -= 1

        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            movement.y += 1

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            movement.x -= 1

        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            movement.x += 1

        if movement.length_squared() > 0:
            movement = movement.normalize()
            player += movement * player_speed * dt

        player.x = max(25, min(WIDTH - 25, player.x))
        player.y = max(25, min(HEIGHT - 25, player.y))

        # Shooting
        shoot_timer -= dt

        mouse_buttons = pygame.mouse.get_pressed()

        if mouse_buttons[0] and shoot_timer <= 0:

            direction = mouse_pos - player

            if direction.length_squared() > 0:

                direction = direction.normalize()

                bullets.append({
                    "pos": player.copy(),
                    "vel": direction * 1050,
                    "life": 1.5
                })

                shoot_timer = 0.13

        # Enemy spawning
        spawn_timer -= dt

        spawn_delay = max(
            0.25,
            1.15 - wave * 0.045
        )

        if spawn_timer <= 0:
            spawn_enemy()
            spawn_timer = spawn_delay

        # Wave progression
        wave = 1 + score // 150

        # Update bullets
        for bullet in bullets[:]:

            bullet["pos"] += bullet["vel"] * dt
            bullet["life"] -= dt

            if (
                bullet["life"] <= 0
                or not (
                    0 <= bullet["pos"].x <= WIDTH
                    and 0 <= bullet["pos"].y <= HEIGHT
                )
            ):
                bullets.remove(bullet)

        # Update enemies
        for enemy in enemies[:]:

            direction = player - enemy["pos"]

            if direction.length_squared() > 0:
                direction = direction.normalize()

            enemy["pos"] += direction * enemy["speed"] * dt

            # Player collision
            if enemy["pos"].distance_to(player) < enemy["radius"] + 23:

                player_health -= 25 * dt

                if player_health <= 0:

                    player_health = 0
                    game_state = "gameover"

            # Bullet collision
            for bullet in bullets[:]:

                if enemy["pos"].distance_to(
                    bullet["pos"]
                ) < enemy["radius"] + 7:

                    enemy["hp"] -= 1

                    if bullet in bullets:
                        bullets.remove(bullet)

                    if enemy["hp"] <= 0:

                        explosion(
                            enemy["pos"],
                            enemy["color"]
                        )

                        enemies.remove(enemy)
                        score += 10

                    break

        # Update particles
        for particle in particles[:]:

            particle["pos"] += particle["vel"] * dt
            particle["vel"] *= 0.96
            particle["life"] -= dt

            if particle["life"] <= 0:
                particles.remove(particle)

        # Draw bullets
        for bullet in bullets:

            pygame.draw.circle(
                canvas,
                CYAN,
                (
                    int(bullet["pos"].x),
                    int(bullet["pos"].y)
                ),
                8
            )

            pygame.draw.circle(
                canvas,
                WHITE,
                (
                    int(bullet["pos"].x),
                    int(bullet["pos"].y)
                ),
                3
            )

        # Draw enemies
        for enemy in enemies:

            p = enemy["pos"]
            r = enemy["radius"]

            pygame.draw.circle(
                canvas,
                enemy["color"],
                (int(p.x), int(p.y)),
                r
            )

            pygame.draw.circle(
                canvas,
                WHITE,
                (int(p.x), int(p.y)),
                r,
                3
            )

            pygame.draw.circle(
                canvas,
                BLACK,
                (int(p.x), int(p.y)),
                max(4, r // 3)
            )

        # Draw particles
        for particle in particles:

            size = max(
                1,
                int(particle["size"] * particle["life"] * 2)
            )

            pygame.draw.circle(
                canvas,
                particle["color"],
                (
                    int(particle["pos"].x),
                    int(particle["pos"].y)
                ),
                size
            )

        # Player aim
        aim = mouse_pos - player

        if aim.length_squared() > 0:
            aim = aim.normalize()

        pygame.draw.line(
            canvas,
            CYAN,
            (int(player.x), int(player.y)),
            (
                int(player.x + aim.x * 65),
                int(player.y + aim.y * 65)
            ),
            5
        )

        # Player
        pygame.draw.circle(
            canvas,
            (0, 100, 150),
            (int(player.x), int(player.y)),
            34
        )

        pygame.draw.circle(
            canvas,
            CYAN,
            (int(player.x), int(player.y)),
            24
        )

        pygame.draw.circle(
            canvas,
            WHITE,
            (int(player.x), int(player.y)),
            10
        )

        # HUD
        draw_text(
            canvas,
            f"SCORE: {score}",
            FONT,
            WHITE,
            45,
            35
        )

        draw_text(
            canvas,
            f"WAVE: {wave}",
            FONT,
            CYAN,
            45,
            85
        )

        draw_text(
            canvas,
            "HEALTH",
            SMALL_FONT,
            WHITE,
            45,
            145
        )

        pygame.draw.rect(
            canvas,
            (55, 25, 40),
            (45, 180, 300, 24)
        )

        pygame.draw.rect(
            canvas,
            GREEN if player_health > 30 else RED,
            (
                45,
                180,
                int(300 * player_health / 100),
                24
            )
        )

        pygame.draw.rect(
            canvas,
            WHITE,
            (45, 180, 300, 24),
            2
        )

        draw_text(
            canvas,
            "WASD: MOVE  |  MOUSE: SHOOT",
            SMALL_FONT,
            WHITE,
            WIDTH - 500,
            HEIGHT - 50
        )

    # ================= GAME OVER =================

    elif game_state == "gameover":

        draw_text(
            canvas,
            "GAME OVER",
            BIG_FONT,
            RED,
            WIDTH // 2,
            350,
            True
        )

        draw_text(
            canvas,
            f"FINAL SCORE: {score}",
            FONT,
            WHITE,
            WIDTH // 2,
            490,
            True
        )

        draw_text(
            canvas,
            f"REACHED WAVE: {wave}",
            FONT,
            CYAN,
            WIDTH // 2,
            550,
            True
        )

        draw_text(
            canvas,
            "CLICK OR PRESS ENTER TO PLAY AGAIN",
            FONT,
            GREEN,
            WIDTH // 2,
            700,
            True
        )

        draw_text(
            canvas,
            "ESC TO EXIT",
            SMALL_FONT,
            WHITE,
            WIDTH // 2,
            780,
            True
        )

    # ================= DISPLAY =================

    scaled = pygame.transform.scale(
        canvas,
        (window_width, window_height)
    )

    screen.blit(scaled, (0, 0))

    pygame.display.flip()

# ================= EXIT =================

pygame.quit()
sys.exit()
