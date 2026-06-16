import pygame

from entities import Enemy, MovingPlatform, Platform, PuzzleObject
from settings import GREEN, RED, TILE_SIZE, YELLOW


class TileMap:
    def __init__(self, rows):
        self.rows = rows
        self.width = max(len(r) for r in rows)
        self.height = len(rows)

    def build(self):
        platforms = []
        moving = []
        spikes = []
        crystals = []
        enemies = []
        objects = []
        spawn = (TILE_SIZE, TILE_SIZE)
        for y, row in enumerate(self.rows):
            for x, ch in enumerate(row):
                px, py = x * TILE_SIZE, y * TILE_SIZE
                if ch == "#":
                    platforms.append(Platform(px, py))
                elif ch == "^":
                    spikes.append(pygame.Rect(px + 4, py + 14, TILE_SIZE - 8, TILE_SIZE - 14))
                elif ch == "M":
                    mp = MovingPlatform(px, py + 18)
                    platforms.append(mp)
                    moving.append(mp)
                elif ch == "X":
                    platforms.append(Platform(px, py, kind="fade"))
                elif ch == "H":
                    platforms.append(Platform(px, py, kind="hidden"))
                elif ch == "B":
                    objects.append(PuzzleObject(px, py, "button"))
                elif ch == "D":
                    objects.append(PuzzleObject(px, py, "door"))
                elif ch == "P":
                    objects.append(PuzzleObject(px, py, "portal"))
                elif ch == "C":
                    crystals.append(pygame.Rect(px + 14, py + 14, 20, 20))
                elif ch == "E":
                    enemies.append(Enemy(px, py, "patrol"))
                elif ch == "J":
                    enemies.append(Enemy(px, py, "jump"))
                elif ch == "F":
                    enemies.append(Enemy(px, py, "fly"))
                elif ch == "R":
                    enemies.append(Enemy(px, py, "reactive"))
                elif ch == "S":
                    spawn = (px, py)
        return spawn, platforms, moving, spikes, crystals, enemies, objects

    @staticmethod
    def draw_spike(surface, rect, camera):
        points = [(rect.left - camera.x, rect.bottom - camera.y), (rect.centerx - camera.x, rect.top - camera.y), (rect.right - camera.x, rect.bottom - camera.y)]
        pygame.draw.polygon(surface, RED, points)
        pygame.draw.polygon(surface, (255, 180, 190), points, 2)

    @staticmethod
    def draw_crystal(surface, rect, camera, t):
        r = rect.move(-camera.x, -camera.y)
        bob = int(pygame.math.Vector2(0, 1).rotate(t * 80).y * 3)
        points = [(r.centerx, r.top + bob), (r.right, r.centery + bob), (r.centerx, r.bottom + bob), (r.left, r.centery + bob)]
        pygame.draw.polygon(surface, YELLOW, points)
        pygame.draw.polygon(surface, GREEN, points, 2)
