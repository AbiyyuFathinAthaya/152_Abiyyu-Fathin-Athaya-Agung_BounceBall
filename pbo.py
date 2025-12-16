import pygame
import sys
import random

# === INISIALISASI PYGAME ===
pygame.init()

# === UKURAN LAYAR ===
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bounce Ball Game")

# === WARNA ===
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
PURPLE = (150, 0, 255)
ORANGE = (200, 80, 0)
BLUE = (0, 150, 255)
RED = (255, 80, 80)

# === FONT ===
font = pygame.font.SysFont("Arial", 24)
title_font = pygame.font.SysFont("Arial", 40, bold=True)

# === ANIMASI BINTANG ===
stars = []
for _ in range(100):
    x = random.randint(0, WIDTH)
    y = random.randint(0, HEIGHT)
    size = random.randint(1, 3)
    speed = random.uniform(0.5, 1.5)
    stars.append([x, y, size, speed])

def draw_stars():
    """Gambar dan gerakkan bintang"""
    for star in stars:
        pygame.draw.circle(screen, WHITE, (int(star[0]), int(star[1])), star[2])
        star[1] += star[3]
        if star[1] > HEIGHT:
            star[1] = 0
            star[0] = random.randint(0, WIDTH)
            star[2] = random.randint(1, 3)
            star[3] = random.uniform(0.5, 1.5)

# === FUNGSI TOMBOL MENU ===
def draw_button(text, x, y, width, height, color, hover_color, mouse_pos):
    rect = pygame.Rect(x, y, width, height)
    if rect.collidepoint(mouse_pos):
        pygame.draw.rect(screen, hover_color, rect, border_radius=8)
    else:
        pygame.draw.rect(screen, color, rect, border_radius=8)
    label = font.render(text, True, WHITE)
    screen.blit(label, (x + (width - label.get_width()) // 2,
                        y + (height - label.get_height()) // 2))
    return rect

# === PARAMETER GAME ===
ball_radius = 10
paddle_width = 100
paddle_height = 15
brick_width = 80
brick_height = 25
brick_gap = 10
brick_cols = 8
brick_rows = 5

# === BUAT BRICKS BERDASARKAN LEVEL ===
def create_bricks(level):
    bricks = []
    start_y = 60
    for row in range(brick_rows):
        for col in range(brick_cols):
            # Pola berbeda tergantung level
            if level % 3 == 1 or (row + col) % 2 == 0:
                brick_x = 60 + col * (brick_width + brick_gap)
                brick_y = start_y + row * (brick_height + brick_gap)
                bricks.append(pygame.Rect(brick_x, brick_y, brick_width, brick_height))
            elif level % 3 == 2:
                if (row + col) % 2 == 0:
                    brick_x = 60 + col * (brick_width + brick_gap)
                    brick_y = start_y + row * (brick_height + brick_gap)
                    bricks.append(pygame.Rect(brick_x, brick_y, brick_width, brick_height))
            else:
                if row % 2 == 0:
                    brick_x = 60 + col * (brick_width + brick_gap)
                    brick_y = start_y + row * (brick_height + brick_gap)
                    bricks.append(pygame.Rect(brick_x, brick_y, brick_width, brick_height))
    return bricks

# === RESET GAME ===
def reset_game(level=1):
    global ball_x, ball_y, ball_speed_x, ball_speed_y, paddle_x, score, bricks, current_level
    ball_x = WIDTH // 2
    ball_y = HEIGHT // 2
    ball_speed_x = 4 + level - 1
    ball_speed_y = -4 - (level - 1)
    paddle_x = WIDTH // 2 - paddle_width // 2
    bricks = create_bricks(level)
    current_level = level

# === VARIABEL GLOBAL ===
clock = pygame.time.Clock()
in_menu = True
score = 0
current_level = 1
reset_game(current_level)

# === LOOP UTAMA ===
while True:
    mouse_pos = pygame.mouse.get_pos()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        # Klik di menu
        if in_menu and event.type == pygame.MOUSEBUTTONDOWN:
            if start_button.collidepoint(mouse_pos):
                in_menu = False
                reset_game(1)
                score = 0
            elif quit_button.collidepoint(mouse_pos):
                pygame.quit()
                sys.exit()

    # === MENU UTAMA ===
    if in_menu:
        screen.fill(BLACK)
        draw_stars()

        title_text = title_font.render("Bounce Ball Game", True, WHITE)
        screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 150))

        # Tombol Start & Quit
        start_button = draw_button("START", WIDTH // 2 - 100, 300, 200, 60,
                                   BLUE, (0, 200, 255), mouse_pos)
        quit_button = draw_button("QUIT", WIDTH // 2 - 100, 400, 200, 60,
                                  RED, (255, 120, 120), mouse_pos)

        pygame.display.flip()
        clock.tick(60)
        continue

    # === GAMEPLAY ===
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and paddle_x > 0:
        paddle_x -= 8
    if keys[pygame.K_RIGHT] and paddle_x + paddle_width < WIDTH:
        paddle_x += 8

    # Gerak bola
    ball_x += ball_speed_x
    ball_y += ball_speed_y

    # Pantulan dinding
    if ball_x - ball_radius <= 0 or ball_x + ball_radius >= WIDTH:
        ball_speed_x = -ball_speed_x
    if ball_y - ball_radius <= 0:
        ball_speed_y = -ball_speed_y

    # Pantulan paddle
    if (HEIGHT - 50 <= ball_y + ball_radius <= HEIGHT - 50 + paddle_height and
        paddle_x <= ball_x <= paddle_x + paddle_width):
        ball_speed_y = -ball_speed_y

    # Pantulan bricks
    hit_index = None
    for i, brick in enumerate(bricks):
        if brick.collidepoint(ball_x, ball_y - ball_radius):
            hit_index = i
            ball_speed_y = -ball_speed_y
            break
    if hit_index is not None:
        del bricks[hit_index]
        score += 1

    # Naik level bila brick habis
    if len(bricks) == 0:
        current_level += 1
        reset_game(current_level)

    # Game over (bola jatuh)
    if ball_y > HEIGHT:
        in_menu = True
        reset_game(1)
        score = 0

    # === RENDERING ===
    screen.fill(BLACK)
    draw_stars()

    # Teks skor dan level
    score_text = font.render(f"SCORE: {score}", True, WHITE)
    level_text = font.render(f"LEVEL: {current_level}", True, WHITE)
    screen.blit(score_text, (20, 20))
    screen.blit(level_text, (WIDTH - 150, 20))

    # Bricks
    for brick in bricks:
        pygame.draw.rect(screen, ORANGE, brick)

    # Paddle dan bola
    pygame.draw.rect(screen, PURPLE, (paddle_x, HEIGHT - 50, paddle_width, paddle_height))
    pygame.draw.circle(screen, PURPLE, (ball_x, ball_y), ball_radius)

    pygame.display.flip()
    clock.tick(60)