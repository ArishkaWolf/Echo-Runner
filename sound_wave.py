import pygame

from settings import CYAN, WAVE_MAX_RADIUS, WAVE_SPEED, WAVE_THICKNESS


class SoundWave:
    def __init__(self, pos):
        self.center = pygame.Vector2(pos)
        self.radius = 10
        self.dead = False
        self.hit_ids = set()

    def update(self, dt, level):
        self.radius += WAVE_SPEED * dt
        if self.radius >= WAVE_MAX_RADIUS:
            self.dead = True
        level.apply_wave(self)

    def touches_rect(self, rect):
        closest_x = max(rect.left, min(self.center.x, rect.right))
        closest_y = max(rect.top, min(self.center.y, rect.bottom))
        distance = pygame.Vector2(closest_x, closest_y).distance_to(self.center)
        return self.radius - WAVE_THICKNESS <= distance <= self.radius + WAVE_THICKNESS * 2

    def draw(self, surface, camera):
        alpha = max(0, 180 - int(120 * self.radius / WAVE_MAX_RADIUS))
        size = int((self.radius + WAVE_THICKNESS) * 2 + 4)
        image = pygame.Surface((size, size), pygame.SRCALPHA)
        center = (size // 2, size // 2)
        pygame.draw.circle(image, (*CYAN, alpha), center, int(self.radius), WAVE_THICKNESS)
        pygame.draw.circle(image, (255, 255, 255, alpha // 2), center, int(self.radius * 0.72), 2)
        surface.blit(image, self.center - camera - pygame.Vector2(size // 2, size // 2))
