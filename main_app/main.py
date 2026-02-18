import pygame
import random
import math
import os

# ─────────────────────────────────────────────
#  INIT
# ─────────────────────────────────────────────
pygame.init()
SCREEN_W, SCREEN_H = 800, 600
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Space Invaders — Enhanced")
clock = pygame.time.Clock()

# ─────────────────────────────────────────────
#  ASSETS
# ─────────────────────────────────────────────
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "asset")

def load(name, scale=None):
    img = pygame.image.load(os.path.join(ASSET_DIR, name)).convert_alpha()
    if scale:
        img = pygame.transform.scale(img, scale)
    return img

player_img    = load('player.png')
enemy_img_src = load('enemy.png')
bullet_img    = load('bullet.png')
enemy_bul_img = load('enemy_bullet.png')
powerup_img   = load('powerup.png')
heart_img     = load('heart.png', (28, 26))

# ─────────────────────────────────────────────
#  COLORS / FONTS
# ─────────────────────────────────────────────
WHITE  = (255, 255, 255)
BLACK  = (0,   0,   0)
RED    = (255,  60,  60)
YELLOW = (255, 230,   0)
CYAN   = (0,   220, 255)
GREEN  = (0,   220,  80)
PINK   = (255,  80, 200)

font      = pygame.font.Font(None, 32)
big_font  = pygame.font.Font(None, 72)
med_font  = pygame.font.Font(None, 44)

# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────
NUM_ENEMIES      = 6
PLAYER_SPEED     = 6
BULLET_SPEED     = 10
ENEMY_BULLET_SPD = 5
POWERUP_SPEED    = 3
MAX_PLAYER_LIVES = 5
MULTI_SHOT_TIME  = 600     # frames the multi-shot powerup lasts

# ─────────────────────────────────────────────
#  HELPER
# ─────────────────────────────────────────────
def dist(ax, ay, bx, by):
    return math.sqrt((ax - bx) ** 2 + (ay - by) ** 2)

# ─────────────────────────────────────────────
#  STAR BACKGROUND
# ─────────────────────────────────────────────
stars = [(random.randint(0, SCREEN_W), random.randint(0, SCREEN_H),
          random.choice([1, 1, 2])) for _ in range(120)]

def draw_stars():
    for sx, sy, sz in stars:
        pygame.draw.circle(screen, (180, 180, 220), (sx, sy), sz)

# ─────────────────────────────────────────────
#  PLAYER BULLETS  (list – supports spread shot)
# ─────────────────────────────────────────────
class PlayerBullet:
    def __init__(self, x, y, angle=0):
        self.x = float(x + 24)
        self.y = float(y)
        self.vx = math.sin(math.radians(angle)) * BULLET_SPEED
        self.vy = -math.cos(math.radians(angle)) * BULLET_SPEED
        self.alive = True

    def update(self):
        self.x += self.vx
        self.y += self.vy
        if self.y < -10 or self.x < -10 or self.x > SCREEN_W + 10:
            self.alive = False

    def draw(self):
        screen.blit(bullet_img, (int(self.x) - 8, int(self.y)))

# ─────────────────────────────────────────────
#  ENEMY BULLETS  (aimed at player)
# ─────────────────────────────────────────────
class EnemyBullet:
    def __init__(self, x, y, tx, ty):
        self.x = float(x + 32)
        self.y = float(y + 32)
        angle = math.atan2(ty - self.y, tx - self.x)
        self.vx = math.cos(angle) * ENEMY_BULLET_SPD
        self.vy = math.sin(angle) * ENEMY_BULLET_SPD
        self.alive = True

    def update(self):
        self.x += self.vx
        self.y += self.vy
        if self.y > SCREEN_H + 10 or self.x < -10 or self.x > SCREEN_W + 10:
            self.alive = False

    def draw(self):
        screen.blit(enemy_bul_img, (int(self.x) - 8, int(self.y)))

# ─────────────────────────────────────────────
#  POWER-UP BALL  (falls from top → shoot it for spread-shot)
# ─────────────────────────────────────────────
class PowerUp:
    def __init__(self):
        self.x = float(random.randint(32, SCREEN_W - 64))
        self.y = float(-32)
        self.alive = True

    def update(self):
        self.y += POWERUP_SPEED
        if self.y > SCREEN_H + 40:
            self.alive = False

    def draw(self):
        screen.blit(powerup_img, (int(self.x), int(self.y)))

    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), 32, 32)

# ─────────────────────────────────────────────
#  ENEMY CLASS
# ─────────────────────────────────────────────
TINTS = [(0,220,80),(0,180,220),(180,100,255),(255,150,0),(0,200,60),(180,220,0)]

class Enemy:
    def __init__(self, index):
        self.index = index
        self.x = float(random.randint(0, 736))
        self.y = float(random.randint(50, 150))
        self.vx = random.choice([-1, 1]) * random.uniform(3, 5)
        self.vy = 40
        self.alive = True
        self.shoot_timer = random.randint(60, 240)
        tint = TINTS[index % len(TINTS)]
        self.img = enemy_img_src.copy()
        tint_surf = pygame.Surface(self.img.get_size(), pygame.SRCALPHA)
        tint_surf.fill((*tint, 60))
        self.img.blit(tint_surf, (0, 0))

    def update(self, player_x, player_y, enemy_bullets):
        self.x += self.vx
        if self.x <= 0:
            self.vx = abs(self.vx)
            self.y += self.vy
        elif self.x >= 736:
            self.vx = -abs(self.vx)
            self.y += self.vy

        self.shoot_timer -= 1
        if self.shoot_timer <= 0:
            enemy_bullets.append(EnemyBullet(self.x, self.y, player_x, player_y))
            self.shoot_timer = random.randint(90, 300)

    def draw(self):
        screen.blit(self.img, (int(self.x), int(self.y)))

    def respawn(self):
        self.x = float(random.randint(0, 736))
        self.y = float(random.randint(50, 150))
        self.vx = random.choice([-1, 1]) * random.uniform(3, 6)

# ─────────────────────────────────────────────
#  EXPLOSION PARTICLES
# ─────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2, 6)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.randint(15, 35)
        self.max_life = self.life
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.15
        self.life -= 1

    def draw(self):
        if self.life > 0:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 3)

def spawn_explosion(x, y, color, particles):
    for _ in range(20):
        particles.append(Particle(x + 32, y + 32, color))

# ─────────────────────────────────────────────
#  HUD
# ─────────────────────────────────────────────
def draw_hud(score, lives, multi_frames):
    surf = font.render(f"Score: {score}", True, WHITE)
    screen.blit(surf, (10, 10))
    for i in range(lives):
        screen.blit(heart_img, (10 + i * 34, 44))
    if multi_frames > 0:
        bar_w = int((multi_frames / MULTI_SHOT_TIME) * 160)
        pygame.draw.rect(screen, (80, 0, 80),  (SCREEN_W - 175, 10, 160, 18), border_radius=4)
        pygame.draw.rect(screen, PINK,         (SCREEN_W - 175, 10, bar_w, 18), border_radius=4)
        label = font.render("MULTI-SHOT", True, PINK)
        screen.blit(label, (SCREEN_W - 175, 30))

def draw_message(text, color, y=270):
    surf = big_font.render(text, True, color)
    screen.blit(surf, ((SCREEN_W - surf.get_width()) // 2, y))

def draw_sub(text, color, y=355):
    surf = med_font.render(text, True, color)
    screen.blit(surf, ((SCREEN_W - surf.get_width()) // 2, y))

# ─────────────────────────────────────────────
#  GAME RESET
# ─────────────────────────────────────────────
def reset_game():
    return {
        "player_x":     370.0,
        "player_y":     480.0,
        "player_vx":    0.0,
        "player_vy":    0.0,
        "lives":        MAX_PLAYER_LIVES,
        "score":        0,
        "multi_frames": 0,
        "shoot_cd":     0,
        "enemies":      [Enemy(i) for i in range(NUM_ENEMIES)],
        "player_buls":  [],
        "enemy_buls":   [],
        "powerups":     [],
        "particles":    [],
        "powerup_timer": random.randint(300, 600),
        "state":        "play",
    }

g = reset_game()

# ─────────────────────────────────────────────
#  MAIN LOOP
# ─────────────────────────────────────────────
running = True
while running:
    clock.tick(60)
    screen.fill((5, 5, 20))
    draw_stars()

    # ── EVENTS ──────────────────────────────────────────────────────────────
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if g["state"] in ("dead", "win") and event.key == pygame.K_r:
                g = reset_game()

            if g["state"] == "play":
                if event.key == pygame.K_SPACE and g["shoot_cd"] <= 0:
                    px, py = g["player_x"], g["player_y"]
                    if g["multi_frames"] > 0:
                        for ang in (-15, 0, 15):
                            g["player_buls"].append(PlayerBullet(px, py, ang))
                    else:
                        g["player_buls"].append(PlayerBullet(px, py))
                    g["shoot_cd"] = 12

    # ── PLAY ────────────────────────────────────────────────────────────────
    if g["state"] == "play":

        g["shoot_cd"]     = max(0, g["shoot_cd"] - 1)
        g["multi_frames"] = max(0, g["multi_frames"] - 1)

        # Continuous key-held movement (left/right AND up/down)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            g["player_vx"] = -PLAYER_SPEED
        elif keys[pygame.K_RIGHT]:
            g["player_vx"] = PLAYER_SPEED
        else:
            g["player_vx"] = 0

        if keys[pygame.K_UP]:
            g["player_vy"] = -PLAYER_SPEED
        elif keys[pygame.K_DOWN]:
            g["player_vy"] = PLAYER_SPEED
        else:
            g["player_vy"] = 0

        g["player_x"] = max(0, min(SCREEN_W - 64, g["player_x"] + g["player_vx"]))
        g["player_y"] = max(0, min(SCREEN_H - 64, g["player_y"] + g["player_vy"]))

        # ── Bullet updates ───────────────────────────────────────────────────
        for b in g["player_buls"]:
            b.update()
        g["player_buls"] = [b for b in g["player_buls"] if b.alive]

        for b in g["enemy_buls"]:
            b.update()
        g["enemy_buls"] = [b for b in g["enemy_buls"] if b.alive]

        # ── Power-up spawn & update ──────────────────────────────────────────
        g["powerup_timer"] -= 1
        if g["powerup_timer"] <= 0:
            g["powerups"].append(PowerUp())
            g["powerup_timer"] = random.randint(300, 700)

        for pu in g["powerups"]:
            pu.update()
        g["powerups"] = [pu for pu in g["powerups"] if pu.alive]

        # Bullet hits powerup ball → multi-shot!
        for pu in g["powerups"][:]:
            pur = pu.rect()
            hit = False
            for b in g["player_buls"][:]:
                if pur.collidepoint(int(b.x), int(b.y)):
                    b.alive = False
                    hit = True
                    break
            # Walking into it also works
            if not hit and pur.colliderect(pygame.Rect(int(g["player_x"]), int(g["player_y"]), 64, 64)):
                hit = True
            if hit:
                spawn_explosion(pu.x, pu.y, PINK, g["particles"])
                pu.alive = False
                g["multi_frames"] = MULTI_SHOT_TIME
        g["powerups"] = [pu for pu in g["powerups"] if pu.alive]

        # ── Enemy updates ────────────────────────────────────────────────────
        px_c = g["player_x"] + 32
        py_c = g["player_y"] + 32

        for e in g["enemies"]:
            e.update(px_c, py_c, g["enemy_buls"])

            # Enemy reaches player zone → lose life & respawn
            if e.y > SCREEN_H - 64:
                g["lives"] -= 1
                spawn_explosion(e.x, e.y, RED, g["particles"])
                e.respawn()
                if g["lives"] <= 0:
                    g["state"] = "dead"

            # Player bullet hits enemy
            for b in g["player_buls"][:]:
                if dist(e.x + 32, e.y + 32, b.x, b.y) < 32:
                    spawn_explosion(e.x, e.y, GREEN, g["particles"])
                    e.respawn()
                    b.alive = False
                    g["score"] += 10

        # Filter dead bullets again after collision checks
        g["player_buls"] = [b for b in g["player_buls"] if b.alive]

        # ── Enemy bullet hits player ──────────────────────────────────────────
        for b in g["enemy_buls"][:]:
            if dist(px_c, py_c, b.x, b.y) < 28:
                b.alive = False
                g["lives"] -= 1
                spawn_explosion(g["player_x"], g["player_y"], CYAN, g["particles"])
                if g["lives"] <= 0:
                    g["state"] = "dead"
        g["enemy_buls"] = [b for b in g["enemy_buls"] if b.alive]

        # ── Particles ─────────────────────────────────────────────────────────
        for p in g["particles"]:
            p.update()
        g["particles"] = [p for p in g["particles"] if p.life > 0]

        # ── DRAW ──────────────────────────────────────────────────────────────
        for e in g["enemies"]:
            e.draw()
        for b in g["player_buls"]:
            b.draw()
        for b in g["enemy_buls"]:
            b.draw()
        for pu in g["powerups"]:
            pu.draw()
        for p in g["particles"]:
            p.draw()

        screen.blit(player_img, (int(g["player_x"]), int(g["player_y"])))
        draw_hud(g["score"], g["lives"], g["multi_frames"])

    # ── DEAD SCREEN ─────────────────────────────────────────────────────────
    elif g["state"] == "dead":
        for p in g["particles"]:
            p.update()
            p.draw()
        draw_message("GAME OVER", RED)
        draw_sub(f"Score: {g['score']}  |  Press R to restart", WHITE)

    pygame.display.update()

pygame.quit()