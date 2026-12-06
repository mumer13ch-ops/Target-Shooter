"""3D Target Shooter - pip install pygame
Aim with the mouse, click to shoot. Closer targets are easier but worth less.
R = restart, ESC = quit.
"""
import math
import random
import sys
import pygame

W, H, FOCAL = 900, 600, 520
GROUND_Y = -1.5          # world height of the floor (camera is at y=0)
GAME_TIME = 30.0

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("3D Target Shooter")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 24, bold=True)
big = pygame.font.SysFont("arial", 56, bold=True)
pygame.mouse.set_visible(False)


def project(x, y, z):
    """3D world point -> 2D screen point (simple perspective)."""
    return W / 2 + x * FOCAL / z, H * 0.45 - y * FOCAL / z


class Target:
    def __init__(self):
        self.x = random.uniform(-6, 6)
        self.y = random.uniform(-0.3, 2.5)
        self.z = random.uniform(8, 30)
        self.vx = random.choice([-1, 1]) * random.uniform(0.5, 2.5)
        self.r = 0.7
        self.life = random.uniform(3.5, 6)

    def update(self, dt):
        self.x += self.vx * dt
        if abs(self.x) > 8:
            self.vx *= -1
        self.life -= dt

    def draw(self):
        sx, sy = project(self.x, self.y, self.z)
        _, gy = project(self.x, GROUND_Y, self.z)
        rad = self.r * FOCAL / self.z
        pygame.draw.line(screen, (90, 90, 90), (sx, sy), (sx, gy), max(1, int(rad / 8)))
        pygame.draw.ellipse(screen, (20, 40, 20),
                            (sx - rad, gy - rad * 0.2, rad * 2, rad * 0.4))
        for i, col in enumerate([(240, 240, 240), (220, 50, 50), (240, 240, 240),
                                 (220, 50, 50), (250, 210, 40)]):
            pygame.draw.circle(screen, col, (sx, sy), max(1, rad * (1 - i * 0.2)))

    def hit_score(self, mx, my):
        sx, sy = project(self.x, self.y, self.z)
        rad = self.r * FOCAL / self.z
        d = math.hypot(mx - sx, my - sy) / rad
        if d > 1:
            return 0
        base = 10 if d < 0.2 else 5 if d < 0.6 else 2
        return base * (1 + int(self.z // 10))   # far = more points


def draw_world():
    screen.fill((120, 170, 230))                                   # sky
    horizon = project(0, GROUND_Y, 1e6)[1]
    pygame.draw.rect(screen, (60, 130, 60), (0, horizon, W, H - horizon))
    for z in range(2, 42, 2):                                      # grid lines
        a, b = project(-30, GROUND_Y, z), project(30, GROUND_Y, z)
        pygame.draw.line(screen, (50, 110, 50), a, b)
    for x in range(-30, 31, 3):
        a, b = project(x, GROUND_Y, 1.5), project(x, GROUND_Y, 45)
        pygame.draw.line(screen, (50, 110, 50), a, b)


def reset():
    return [Target() for _ in range(4)], 0, GAME_TIME, 0, 0, []


targets, score, time_left, shots, hits, marks = reset()
flash = 0.0

while True:
    dt = clock.tick(60) / 1000
    mx, my = pygame.mouse.get_pos()

    for e in pygame.event.get():
        if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
            pygame.quit()
            sys.exit()
        if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
            targets, score, time_left, shots, hits, marks = reset()
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and time_left > 0:
            shots += 1
            flash = 0.08
            for t in sorted(targets, key=lambda t: t.z):           # nearest first
                pts = t.hit_score(mx, my)
                if pts:
                    score += pts
                    hits += 1
                    marks.append([mx, my, 0.6, pts])
                    targets.remove(t)
                    break

    if time_left > 0:
        time_left -= dt
        for t in targets[:]:
            t.update(dt)
            if t.life <= 0:
                targets.remove(t)
        while len(targets) < 4:
            targets.append(Target())

    draw_world()
    for t in sorted(targets, key=lambda t: -t.z):                   # far to near
        t.draw()

    for m in marks[:]:                                              # floating "+pts"
        m[1] -= 40 * dt
        m[2] -= dt
        if m[2] <= 0:
            marks.remove(m)
        else:
            screen.blit(font.render(f"+{m[3]}", True, (255, 255, 0)), (m[0], m[1]))

    # crosshair
    c = (255, 60, 60)
    pygame.draw.circle(screen, c, (mx, my), 14, 2)
    pygame.draw.line(screen, c, (mx - 22, my), (mx - 6, my), 2)
    pygame.draw.line(screen, c, (mx + 6, my), (mx + 22, my), 2)
    pygame.draw.line(screen, c, (mx, my - 22), (mx, my - 6), 2)
    pygame.draw.line(screen, c, (mx, my + 6), (mx, my + 22), 2)

    if flash > 0:
        flash -= dt
        s = pygame.Surface((W, H))
        s.set_alpha(60)
        s.fill((255, 255, 200))
        screen.blit(s, (0, 0))

    acc = int(100 * hits / shots) if shots else 0
    screen.blit(font.render(f"Score: {score}", True, (255, 255, 255)), (15, 10))
    screen.blit(font.render(f"Time: {max(0, time_left):.1f}", True, (255, 255, 255)), (W - 150, 10))
    screen.blit(font.render(f"Accuracy: {acc}%", True, (255, 255, 255)), (15, 42))

    if time_left <= 0:
        txt = big.render("TIME UP!", True, (255, 255, 255))
        screen.blit(txt, txt.get_rect(center=(W / 2, H / 2 - 30)))
        sub = font.render(f"Final score {score}  -  press R to restart", True, (255, 255, 255))
        screen.blit(sub, sub.get_rect(center=(W / 2, H / 2 + 25)))

    pygame.display.flip()
