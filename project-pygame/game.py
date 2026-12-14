import random
import sys
import pygame

# --- Configuration ---
WIDTH, HEIGHT = 500, 720
FPS = 60

ROAD_LEFT = 80
ROAD_RIGHT = WIDTH - 80
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT
NUM_LANES = 4
LANE_WIDTH = ROAD_WIDTH // NUM_LANES

# Colors
GRASS = (34, 120, 50)
ROAD = (45, 48, 54)
SHOULDER = (220, 220, 220)
LANE_LINE = (240, 200, 60)
WHITE = (255, 255, 255)
PLAYER_COLOR = (230, 57, 70)
NITRO_COLOR = (0, 210, 255)
ENEMY_COLORS = [
    (69, 123, 157),
    (244, 162, 97),
    (155, 93, 229),
    (42, 157, 143),
    (233, 196, 106),
]

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Top-Down Highway Racer")
clock = pygame.time.Clock()
font_sm = pygame.font.SysFont("consolas", 20, bold=True)
font_lg = pygame.font.SysFont("consolas", 42, bold=True)


def lane_center_x(lane_idx):
    return ROAD_LEFT + lane_idx * LANE_WIDTH + LANE_WIDTH // 2


def draw_car(surface, rect, color, is_player=False, nitro_active=False):
    # Main body
    pygame.draw.rect(surface, color, rect, border_radius=8)
    # Windshield
    windshield_y = rect.y + 14 if is_player else rect.y + rect.height - 26
    windshield = pygame.Rect(rect.x + 7, windshield_y, rect.width - 14, 14)
    pygame.draw.rect(surface, (25, 35, 45), windshield, border_radius=3)

    # Headlights / taillights
    if is_player:
        pygame.draw.rect(surface, (255, 255, 180), (rect.x + 5, rect.y + 2, 8, 5))
        pygame.draw.rect(surface, (255, 255, 180), (rect.right - 13, rect.y + 2, 8, 5))
        if nitro_active:
            flame = [
                (rect.centerx - 8, rect.bottom),
                (rect.centerx + 8, rect.bottom),
                (rect.centerx, rect.bottom + random.randint(18, 32)),
            ]
            pygame.draw.polygon(surface, NITRO_COLOR, flame)
    else:
        pygame.draw.rect(surface, (255, 255, 180), (rect.x + 5, rect.bottom - 7, 8, 5))
        pygame.draw.rect(surface, (255, 255, 180), (rect.right - 13, rect.bottom - 7, 8, 5))


class EnemyCar:
    def __init__(self, lane, speed_offset):
        self.width = 44
        self.height = 78
        self.rect = pygame.Rect(0, -self.height, self.width, self.height)
        self.rect.centerx = lane_center_x(lane)
        self.color = random.choice(ENEMY_COLORS)
        self.speed_offset = speed_offset

    def update(self, base_speed):
        self.rect.y += base_speed + self.speed_offset

    def draw(self, surface):
        draw_car(surface, self.rect, self.color, is_player=False)


class NitroPickup:
    def __init__(self, lane):
        self.radius = 14
        self.rect = pygame.Rect(0, -30, self.radius * 2, self.radius * 2)
        self.rect.centerx = lane_center_x(lane)

    def update(self, base_speed):
        self.rect.y += base_speed

    def draw(self, surface):
        pygame.draw.circle(surface, NITRO_COLOR, self.rect.center, self.radius)
        pygame.draw.circle(surface, WHITE, self.rect.center, self.radius - 5, 2)


def reset_game():
    player = pygame.Rect(0, HEIGHT - 130, 44, 80)
    player.centerx = lane_center_x(1)
    return {
        "player": player,
        "enemies": [],
        "pickups": [],
        "score": 0.0,
        "base_speed": 6.0,
        "nitro": 40.0,  # 0 to 100
        "road_scroll": 0,
        "spawn_timer": 0,
        "pickup_timer": 0,
        "game_over": False,
    }


def main():
    state = reset_game()
    high_score = 0

    while True:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and state["game_over"]:
                if event.key in (pygame.K_r, pygame.K_SPACE):
                    state = reset_game()

        keys = pygame.key.get_pressed()

        if not state["game_over"]:
            # Nitro logic
            nitro_active = keys[pygame.K_SPACE] and state["nitro"] > 0
            if nitro_active:
                state["nitro"] = max(0.0, state["nitro"] - 0.8)
                current_speed = state["base_speed"] * 1.65
            else:
                current_speed = state["base_speed"]

            # Player movement
            move_speed = 6.5 if not nitro_active else 8.0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                state["player"].x -= move_speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                state["player"].x += move_speed
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                state["player"].y -= move_speed * 0.7
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                state["player"].y += move_speed * 0.7

            # Keep player inside road bounds
            state["player"].left = max(ROAD_LEFT + 6, state["player"].left)
            state["player"].right = min(ROAD_RIGHT - 6, state["player"].right)
            state["player"].top = max(80, state["player"].top)
            state["player"].bottom = min(HEIGHT - 15, state["player"].bottom)

            # Ramp up speed & score
            state["base_speed"] = min(15.0, state["base_speed"] + 0.0025)
            state["score"] += (0.35 if nitro_active else 0.15) * (current_speed / 6.0)
            high_score = max(high_score, int(state["score"]))

            # Scroll road lines
            state["road_scroll"] = (state["road_scroll"] + current_speed) % 60

            # Spawn oncoming traffic
            state["spawn_timer"] += 1
            spawn_interval = max(22, int(65 - state["base_speed"] * 3))
            if state["spawn_timer"] >= spawn_interval:
                state["spawn_timer"] = 0
                lane = random.randint(0, NUM_LANES - 1)
                # Avoid spawning directly on top of another car
                lane_clear = all(
                    not (abs(e.rect.centerx - lane_center_x(lane)) < 20 and e.rect.y < 140)
                    for e in state["enemies"]
                )
                if lane_clear:
                    state["enemies"].append(EnemyCar(lane, random.uniform(0.5, 2.5)))

            # Spawn Nitro pickups
            state["pickup_timer"] += 1
            if state["pickup_timer"] >= 260:
                state["pickup_timer"] = 0
                lane = random.randint(0, NUM_LANES - 1)
                state["pickups"].append(NitroPickup(lane))

            # Update enemies & check collisions
            hitbox = state["player"].inflate(-8, -10)  # Forgiving hitbox
            for enemy in state["enemies"][:]:
                enemy.update(current_speed)
                if enemy.rect.top > HEIGHT:
                    state["enemies"].remove(enemy)
                elif hitbox.colliderect(enemy.rect.inflate(-6, -6)):
                    state["game_over"] = True

            # Update Nitro pickups
            for pickup in state["pickups"][:]:
                pickup.update(current_speed)
                if pickup.rect.top > HEIGHT:
                    state["pickups"].remove(pickup)
                elif state["player"].colliderect(pickup.rect):
                    state["nitro"] = min(100.0, state["nitro"] + 35.0)
                    state["pickups"].remove(pickup)
        else:
            nitro_active = False

        # --- Draw ---
        screen.fill(GRASS)
        pygame.draw.rect(screen, ROAD, (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT))
        pygame.draw.rect(screen, SHOULDER, (ROAD_LEFT - 6, 0, 6, HEIGHT))
        pygame.draw.rect(screen, SHOULDER, (ROAD_RIGHT, 0, 6, HEIGHT))

        # Dashed lane markers
        for lane in range(1, NUM_LANES):
            x = ROAD_LEFT + lane * LANE_WIDTH
            for y in range(-60, HEIGHT, 60):
                pygame.draw.rect(screen, LANE_LINE, (x - 2, y + state["road_scroll"], 4, 30))

        for pickup in state["pickups"]:
            pickup.draw(screen)
        for enemy in state["enemies"]:
            enemy.draw(screen)
        draw_car(screen, state["player"], PLAYER_COLOR, is_player=True, nitro_active=nitro_active)

        # HUD
        score_txt = font_sm.render(f"SCORE: {int(state['score'])}", True, WHITE)
        hi_txt = font_sm.render(f"BEST: {high_score}", True, WHITE)
        speed_kmh = int((state["base_speed"] * (1.65 if nitro_active else 1.0)) * 18)
        spd_txt = font_sm.render(f"{speed_kmh} KM/H", True, WHITE)

        screen.blit(score_txt, (16, 14))
        screen.blit(hi_txt, (16, 38))
        screen.blit(spd_txt, (WIDTH - spd_txt.get_width() - 16, 14))

        # Nitro bar
        pygame.draw.rect(screen, (30, 30, 30), (WIDTH - 136, 42, 120, 14), border_radius=4)
        pygame.draw.rect(
            screen, NITRO_COLOR, (WIDTH - 136, 42, int(1.2 * state["nitro"]), 14), border_radius=4
        )
        pygame.draw.rect(screen, WHITE, (WIDTH - 136, 42, 120, 14), 1, border_radius=4)

        # Game Over overlay
        if state["game_over"]:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))

            go_txt = font_lg.render("CRASHED!", True, PLAYER_COLOR)
            retry_txt = font_sm.render("Press R or SPACE to Restart", True, WHITE)
            screen.blit(go_txt, (WIDTH // 2 - go_txt.get_width() // 2, HEIGHT // 2 - 40))
            screen.blit(retry_txt, (WIDTH // 2 - retry_txt.get_width() // 2, HEIGHT // 2 + 20))

        pygame.display.flip()


if __name__ == "__main__":
    main()