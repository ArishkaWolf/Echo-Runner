import math
import random
import pygame


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit(self, pos, color, amount=10, speed=4, life=0.55, size=4, spread=math.tau):
        for _ in range(amount):
            angle = random.uniform(-spread / 2, spread / 2)
            if spread == math.tau:
                angle = random.uniform(0, math.tau)
            velocity = pygame.Vector2(math.cos(angle), math.sin(angle)) * random.uniform(0.4, speed)
            self.particles.append(
                {
                    "pos": pygame.Vector2(pos),
                    "vel": velocity,
                    "life": random.uniform(life * 0.55, life),
                    "max_life": life,
                    "color": color,
                    "size": random.uniform(size * 0.45, size),
                }
            )

    def burst_direction(self, pos, direction, color, amount=14):
        base = math.atan2(direction.y, direction.x) if direction.length_squared() else 0
        for _ in range(amount):
            angle = base + random.uniform(-0.8, 0.8)
            velocity = pygame.Vector2(math.cos(angle), math.sin(angle)) * random.uniform(2, 8)
            self.particles.append(
                {"pos": pygame.Vector2(pos), "vel": velocity, "life": 0.5, "max_life": 0.5, "color": color, "size": 4}
            )

    def update(self, dt):
        for p in self.particles[:]:
            p["life"] -= dt
            p["pos"] += p["vel"] * 60 * dt
            p["vel"] *= 0.94
            if p["life"] <= 0:
                self.particles.remove(p)

    def draw(self, surface, camera):
        for p in self.particles:
            alpha = max(0, min(255, int(255 * (p["life"] / p["max_life"]))))
            radius = max(1, int(p["size"] * (p["life"] / p["max_life"])))
            color = (*p["color"], alpha)
            image = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
            pygame.draw.circle(image, color, (radius * 2, radius * 2), radius)
            surface.blit(image, p["pos"] - camera - pygame.Vector2(radius * 2, radius * 2))
