import math
import random
import sys
import pygame

from level import Level
from levels import LEVELS
from particles import ParticleSystem
from save_manager import SaveManager
from settings import BLACK, BLUE, CYAN, DARK, FPS, HEIGHT, KEY_WAVE, PINK, WAVE_COOLDOWN, WHITE, WIDTH, TITLE
from sound_wave import SoundWave
from ui import UI


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.ui = UI()
        self.save = SaveManager()
        self.particles = ParticleSystem()
        self.state = "menu"
        self.menu_selected = 0
        self.level_selected = min(self.save.data["unlocked_level"], len(LEVELS) - 1)
        self.level_index = self.level_selected
        self.level = None
        self.camera = pygame.Vector2()
        self.waves = []
        self.wave_cooldown = 0.0
        self.stars = self._make_stars()

    def _make_stars(self):
        rng = random.Random(7)
        return [(rng.randrange(WIDTH), rng.randrange(HEIGHT), rng.uniform(0.2, 0.75), rng.choice([BLUE, CYAN, PINK, WHITE])) for _ in range(96)]

    def run(self):
        while True:
            dt = min(self.clock.tick(FPS) / 1000, 1 / 30)
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
            self.handle_events(events)
            self.update(dt)
            self.draw()

    def start_level(self, index):
        self.level_index = index
        self.level = Level(index, LEVELS[index])
        self.camera.update(0, 0)
        self.waves.clear()
        self.wave_cooldown = 0
        self.particles = ParticleSystem()
        self.state = "playing"

    def handle_events(self, events):
        keys = pygame.key.get_pressed()
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if self.state == "menu":
                self._menu_key(event.key)
            elif self.state == "select":
                self._select_key(event.key)
            elif self.state == "playing":
                if event.key == pygame.K_ESCAPE:
                    self.state = "pause"
                elif event.key in KEY_WAVE:
                    self.emit_wave()
                else:
                    self.level.player.handle_event(event, keys, self.particles)
            elif self.state == "pause":
                if event.key == pygame.K_ESCAPE:
                    self.state = "playing"
                elif event.key == pygame.K_r:
                    self.start_level(self.level_index)
                elif event.key == pygame.K_m:
                    self.state = "menu"
            elif self.state in ("complete", "defeat"):
                if event.key == pygame.K_RETURN:
                    if self.state == "complete":
                        self.start_level(min(self.level_index + 1, len(LEVELS) - 1))
                    else:
                        self.start_level(self.level_index)
                elif event.key == pygame.K_r:
                    self.start_level(self.level_index)
                elif event.key == pygame.K_m:
                    self.state = "menu"

    def _menu_key(self, key):
        if key in (pygame.K_UP, pygame.K_w):
            self.menu_selected = (self.menu_selected - 1) % 3
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.menu_selected = (self.menu_selected + 1) % 3
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.menu_selected == 0:
                self.start_level(min(self.save.data["unlocked_level"], len(LEVELS) - 1))
            elif self.menu_selected == 1:
                self.state = "select"
            else:
                pygame.quit()
                sys.exit()

    def _select_key(self, key):
        if key == pygame.K_ESCAPE:
            self.state = "menu"
        elif key in (pygame.K_LEFT, pygame.K_a):
            self.level_selected = max(0, self.level_selected - 1)
        elif key in (pygame.K_RIGHT, pygame.K_d):
            self.level_selected = min(len(LEVELS) - 1, self.level_selected + 1)
        elif key in (pygame.K_UP, pygame.K_w):
            self.level_selected = max(0, self.level_selected - 4)
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.level_selected = min(len(LEVELS) - 1, self.level_selected + 4)
        elif key in (pygame.K_RETURN, pygame.K_SPACE) and self.save.is_unlocked(self.level_selected):
            self.start_level(self.level_selected)

    def emit_wave(self):
        if self.wave_cooldown > 0:
            return
        self.wave_cooldown = WAVE_COOLDOWN
        self.waves.append(SoundWave(self.level.player.rect.center))
        self.particles.emit(self.level.player.rect.center, CYAN, 38, 8, 0.7)
        self.level.shake = 0.08

    def update(self, dt):
        self.particles.update(dt)
        if self.state != "playing":
            return
        keys = pygame.key.get_pressed()
        self.wave_cooldown = max(0, self.wave_cooldown - dt)
        self.level.update(dt, keys, self.particles)
        for wave in self.waves[:]:
            wave.update(dt, self.level)
            if wave.dead:
                self.waves.remove(wave)
        self.camera += (self.level.camera_target() - self.camera) * min(1, 7 * dt)
        if self.level.completed:
            self.save.set_best_time(self.level_index, self.level.time)
            self.save.unlock_level(min(self.level_index + 1, len(LEVELS) - 1))
            self.state = "complete"
        elif self.level.failed:
            self.state = "defeat"

    def draw_background(self):
        self.screen.fill(BLACK)
        t = pygame.time.get_ticks() / 1000
        for y in range(0, HEIGHT, 3):
            shade = 12 + int(22 * y / HEIGHT)
            pygame.draw.line(self.screen, (5, shade, shade + 12), (0, y), (WIDTH, y))
        for x, y, depth, color in self.stars:
            px = (x - self.camera.x * depth * 0.16) % WIDTH
            py = (y - self.camera.y * depth * 0.08 + math.sin(t + x) * depth * 4) % HEIGHT
            pygame.draw.circle(self.screen, color, (int(px), int(py)), 1 if depth < 0.5 else 2)
        for i in range(7):
            x = (i * 230 - self.camera.x * 0.08) % (WIDTH + 250) - 125
            pygame.draw.line(self.screen, (10, 35, 55), (x, HEIGHT), (x + 180, 0), 2)
        pygame.draw.line(self.screen, DARK, (0, HEIGHT - 80), (WIDTH, HEIGHT - 120), 4)

    def draw(self):
        self.draw_background()
        if self.state in ("playing", "pause", "complete", "defeat") and self.level:
            shake = pygame.Vector2()
            if self.level.shake > 0:
                shake.xy = random.uniform(-4, 4), random.uniform(-4, 4)
            camera = self.camera + shake
            self.level.draw(self.screen, camera, pygame.time.get_ticks() / 1000)
            for wave in self.waves:
                wave.draw(self.screen, camera)
            self.particles.draw(self.screen, camera)
            self.ui.hud(self.screen, self.level, 1 - self.wave_cooldown / WAVE_COOLDOWN)
        if self.state == "menu":
            self.ui.main_menu(self.screen, self.menu_selected)
        elif self.state == "select":
            self.ui.level_select(self.screen, self.save, len(LEVELS), self.level_selected)
        elif self.state == "pause":
            self.ui.pause(self.screen)
        elif self.state == "complete":
            best = self.save.best_time(self.level_index)
            self.ui.end_screen(self.screen, "Level Complete", f"Time {self.level.time:.2f}s   Best {best:.2f}s")
        elif self.state == "defeat":
            self.ui.end_screen(self.screen, "Defeat", "The echo faded. Try the route again.")
        pygame.display.flip()
