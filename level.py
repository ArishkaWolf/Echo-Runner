import pygame

from entities import Player
from settings import CYAN, HEIGHT, TILE_SIZE, WIDTH
from tilemap import TileMap


class Level:
    def __init__(self, index, rows):
        self.index = index
        self.map = TileMap(rows)
        spawn, self.platforms, self.moving_platforms, self.spikes, self.crystals, self.enemies, self.objects = self.map.build()
        self.player = Player(*spawn)
        self.pixel_width = self.map.width * TILE_SIZE
        self.pixel_height = self.map.height * TILE_SIZE
        self.completed = False
        self.failed = False
        self.time = 0.0
        self.shake = 0.0

    @property
    def solid_platforms(self):
        return [p for p in self.platforms if p.active] + [o for o in self.objects if o.kind == "door" and not o.open]

    def update(self, dt, keys, particles):
        self.time += dt
        self.shake = max(0, self.shake - dt)
        for p in self.platforms:
            p.update(dt)
        for o in self.objects:
            o.update(dt)
        self.player.update(dt, keys, self, particles)
        for enemy in self.enemies:
            enemy.update(dt, self, self.player)
            if self.player.rect.colliderect(enemy.rect):
                self.player.hurt(1, particles)
                direction = -1 if enemy.rect.centerx > self.player.rect.centerx else 1
                self.player.vel.x = direction * 9
                self.player.vel.y = -8
                self.shake = 0.18
        for spike in self.spikes:
            if self.player.rect.colliderect(spike):
                self.player.hurt(1, particles)
                self.player.vel.y = -10
                self.shake = 0.2
        for crystal in self.crystals[:]:
            if self.player.rect.colliderect(crystal):
                self.crystals.remove(crystal)
                self.player.crystals += 1
                particles.emit(crystal.center, CYAN, 20, 5, 0.7)
        if all(o.active for o in self.objects if o.kind == "button"):
            for door in [o for o in self.objects if o.kind == "door"]:
                door.open = True
        for obj in self.objects:
            if obj.kind == "portal" and self.player.rect.colliderect(obj.rect):
                self.completed = True
        if self.player.health <= 0:
            self.failed = True

    def apply_wave(self, wave):
        for obj in self.objects:
            uid = ("obj", id(obj))
            if uid not in wave.hit_ids and wave.touches_rect(obj.rect):
                wave.hit_ids.add(uid)
                obj.activate()
        for platform in self.platforms:
            uid = ("platform", id(platform))
            if uid not in wave.hit_ids and platform.kind == "hidden" and wave.touches_rect(platform.rect):
                wave.hit_ids.add(uid)
                platform.reveal()
        for enemy in self.enemies:
            uid = ("enemy", id(enemy))
            if uid not in wave.hit_ids and wave.touches_rect(enemy.rect):
                wave.hit_ids.add(uid)
                enemy.stun(wave.center)

    def draw(self, surface, camera, t):
        for p in self.platforms:
            p.draw(surface, camera)
        for spike in self.spikes:
            TileMap.draw_spike(surface, spike, camera)
        for crystal in self.crystals:
            TileMap.draw_crystal(surface, crystal, camera, t)
        for obj in self.objects:
            obj.draw(surface, camera)
        for enemy in self.enemies:
            enemy.draw(surface, camera)
        self.player.draw(surface, camera)

    def camera_target(self):
        target = pygame.Vector2(self.player.rect.centerx - WIDTH / 2, self.player.rect.centery - HEIGHT / 2)
        target.x = max(0, min(target.x, max(0, self.pixel_width - WIDTH)))
        target.y = max(0, min(target.y, max(0, self.pixel_height - HEIGHT)))
        return target
