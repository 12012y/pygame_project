import pygame
import random
import asyncio
import os

pygame.init()

WIDTH = 600
HEIGHT = 600
CELL = 20
FOOD_COUNT = 5

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake")
clock = pygame.time.Clock()

# SysFont("Arial") w przeglądarce może nie zadziałać, None ładuje domyślną czcionkę Pygame
font = pygame.font.Font(None, 36)
big_font = pygame.font.Font(None, 70)

BLACK = (20, 20, 25)
GREEN = (50, 220, 100)
DARK_GREEN = (30, 150, 70)
RED = (240, 65, 65)
WHITE = (255, 255, 255)

RECORD_FILE = "record.txt"


# Wczytuje rekord (w przeglądarce zapisuje się w wirtualnym systemie plików)
def load_record():
    if os.path.exists(RECORD_FILE):
        try:
            with open(RECORD_FILE, "r") as file:
                return int(file.read())
        except Exception:
            return 0
    return 0


# Zapisuje nowy rekord
def save_record(record):
    try:
        with open(RECORD_FILE, "w") as file:
            file.write(str(record))
    except Exception:
        pass


def new_food(snake, current_foods):
    while True:
        food = (
            random.randrange(0, WIDTH, CELL),
            random.randrange(0, HEIGHT, CELL)
        )
        if food not in snake and food not in current_foods:
            return food


def draw_text(text, font, color, x, y):
    image = font.render(text, True, color)
    rect = image.get_rect(center=(x, y))
    screen.blit(image, rect)


def reset_game():
    snake = [(300, 300), (280, 300), (260, 300)]
    direction = (CELL, 0)
    foods = []
    for _ in range(FOOD_COUNT):
        foods.append(new_food(snake, foods))
    score = 0
    return snake, direction, foods, score


# Główna pętla musi być asynchroniczna dla pygbag
async def main():
    high_score = load_record()
    snake, direction, foods, score = reset_game()
    game_over = False
    started = False
    running = True

    while running:
        clock.tick(20)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                if not started:
                    started = True

                if game_over:
                    if event.key == pygame.K_SPACE:
                        snake, direction, foods, score = reset_game()
                        game_over = False
                    continue

                if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, CELL):
                    direction = (0, -CELL)
                elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -CELL):
                    direction = (0, CELL)
                elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (CELL, 0):
                    direction = (-CELL, 0)
                elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-CELL, 0):
                    direction = (CELL, 0)

        screen.fill(BLACK)

        if not started:
            draw_text("PYTHON", big_font, GREEN, WIDTH // 2, 220)
            draw_text("Press any key to start", font, WHITE, WIDTH // 2, 310)
            draw_text("WASD / Arrows", font, WHITE, WIDTH // 2, 360)

        elif not game_over:
            head = (
                snake[0][0] + direction[0],
                snake[0][1] + direction[1]
            )

            eating = head in foods
            if not eating:
                snake.pop()

            if (
                    head[0] < 0
                    or head[0] >= WIDTH
                    or head[1] < 0
                    or head[1] >= HEIGHT
                    or head in snake
            ):
                game_over = True
            else:
                snake.insert(0, head)

                if eating:
                    score += 1
                    foods.remove(head)
                    foods.append(new_food(snake, foods))

                    if score > high_score:
                        high_score = score
                        save_record(high_score)

            for f in foods:
                pygame.draw.rect(screen, RED, (*f, CELL, CELL))

            for i, segment in enumerate(snake):
                color = GREEN if i == 0 else DARK_GREEN
                pygame.draw.rect(
                    screen,
                    color,
                    (segment[0], segment[1], CELL - 2, CELL - 2),
                    border_radius=5
                )

            draw_text(f"Score: {score}", font, WHITE, 80, 25)
            draw_text(f"Record: {high_score}", font, GREEN, 490, 25)

        else:
            draw_text("GAME OVER", big_font, RED, WIDTH // 2, 220)
            draw_text(f"Your score: {score}", font, WHITE, WIDTH // 2, 300)
            draw_text(f"Best score: {high_score}", font, GREEN, WIDTH // 2, 350)
            draw_text("SPACE - Restart", font, WHITE, WIDTH // 2, 410)
            draw_text("ESC - Exit", font, WHITE, WIDTH // 2, 460)

        pygame.display.flip()


        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())
