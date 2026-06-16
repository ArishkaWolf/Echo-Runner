import math
import pygame

from settings import (
    BLUE,
    CYAN,
    GREEN,
    HEIGHT,
    ORANGE,
    PINK,
    PLAYER_ACCEL,
    PLAYER_DASH_COOLDOWN,
    PLAYER_DASH_SPEED,
    PLAYER_DASH_TIME,
    PLAYER_FRICTION,
    PLAYER_JUMP,
    PLAYER_MAX_SPEED,
    PLAYER_WALL_JUMP_X,
    PLAYER_WALL_JUMP_Y,
    PURPLE,
    RED,
    TILE_SIZE,
    WHITE,
    YELLOW,
    GRAVITY,
)


class Platform:
    def __init__(self, x, y, w=TILE_SIZE, h=TILE_SIZE, kind="solid"):
        self.rect = pygame.Rect(x, y, w, h)
        self.kind = kind
        self.visible_timer = 0.0 if kind == "hidden" else 999
        self.fade_timer = 999

    @property
    def active(self):
        if self.kind == "hidden":
            return self.visible_timer > 0
        if self.kind == "fade":
            return self.fade_timer > 0.25
        return True

    def reveal(self):
        if self.kind == "hidden":
            self.visible_timer = 3.0

    def touched(self):
        if self.kind == "fade":
            self.fade_timer = min(self.fade_timer, 0.8)

    def update(self, dt):
        if self.kind == "hidden":
            self.visible_timer = max(0, self.visible_timer - dt)
        if self.kind == "fade" and self.fade_timer < 999:
            self.fade_timer -= dt
            if self.fade_timer <= -1.0:
                self.fade_timer = 999

    def draw(self, surface, camera):
        if self.kind == "hidden" and self.visible_timer <= 0:
            return
        color = (33, 48, 75)
        edge = CYAN
        alpha = 255
        if self.kind == "hidden":
            color, edge = (31, 72, 96), (120, 255, 255)
            alpha = max(70, min(210, int(self.visible_timer / 3.0 * 210)))
        elif self.kind == "fade":
            color, edge = (64, 40, 82), PINK
            alpha = 80 if not self.active else 220
        image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        pygame.draw.rect(image, (*color, alpha), image.get_rect(), border_radius=5)
        pygame.draw.line(image, (*edge, alpha), (4, 5), (self.rect.w - 5, 5), 3)
        pygame.draw.line(image, (*edge, alpha // 2), (5, self.rect.h - 6), (self.rect.w - 6, self.rect.h - 6), 2)
        surface.blit(image, pygame.Vector2(self.rect.topleft) - camera)


class MovingPlatform(Platform):
    def __init__(self, x, y):
        super().__init__(x, y, TILE_SIZE * 2, TILE_SIZE // 2, "moving")
        self.start = pygame.Vector2(x, y)
        self.offset = pygame.Vector2()
        self.velocity = pygame.Vector2()
        self.time = 0.0

    def update(self, dt):
        old = pygame.Vector2(self.rect.topleft)
        self.time += dt
        self.offset.x = math.sin(self.time * 1.4) * TILE_SIZE * 2.2
        self.rect.topleft = self.start + self.offset
        self.velocity = (pygame.Vector2(self.rect.topleft) - old) / max(dt, 0.001)

    def draw(self, surface, camera):
        pygame.draw.rect(surface, (31, 62, 82), self.rect.move(-camera.x, -camera.y), border_radius=4)
        pygame.draw.rect(surface, GREEN, self.rect.move(-camera.x, -camera.y), 2, border_radius=4)


class PuzzleObject:
    def __init__(self, x, y, kind):
        self.rect = pygame.Rect(x + 6, y + 12, TILE_SIZE - 12, TILE_SIZE - 12)
        self.kind = kind
        self.active = False
        self.open = False
        if kind == "door":
            self.rect = pygame.Rect(x + 8, y - TILE_SIZE, TILE_SIZE - 16, TILE_SIZE * 2)
        if kind == "portal":
            self.rect = pygame.Rect(x + 5, y - TILE_SIZE, TILE_SIZE - 10, TILE_SIZE * 2)
        self.anim = 0.0

    def activate(self):
        if self.kind == "button":
            self.active = True
        if self.kind == "door":
            self.open = True

    def update(self, dt):
        self.anim += dt

    def draw(self, surface, camera):
        r = self.rect.move(-camera.x, -camera.y)
        if self.kind == "button":
            color = GREEN if self.active else ORANGE
            pygame.draw.rect(surface, color, r, border_radius=8)
            pygame.draw.circle(surface, WHITE, r.center, 5)
        elif self.kind == "door" and not self.open:
            pygame.draw.rect(surface, (28, 34, 60), r, border_radius=6)
            pygame.draw.rect(surface, PINK, r, 3, border_radius=6)
            for yy in range(r.top + 14, r.bottom, 18):
                pygame.draw.line(surface, PINK, (r.left + 6, yy), (r.right - 6, yy), 1)
        elif self.kind == "portal":
            pulse = math.sin(self.anim * 5) * 5
            pygame.draw.ellipse(surface, PURPLE, r.inflate(pulse, pulse), 4)
            pygame.draw.ellipse(surface, CYAN, r.inflate(-12 + pulse, -18 + pulse), 3)
            pygame.draw.circle(surface, (180, 255, 255), r.center, 4)


class Enemy:
    def __init__(self, x, y, enemy_type="patrol"):
        self.type = enemy_type
        self.rect = pygame.Rect(x + 8, y + 9, 32, 34)
        self.pos = pygame.Vector2(self.rect.topleft)
        self.vel = pygame.Vector2(2 if enemy_type != "reactive" else 1.3, 0)
        self.dir = 1
        self.stun_timer = 0.0
        self.base_y = y
        self.anim = 0.0

    def stun(self, source):
        self.stun_timer = 2.0 if self.type in ("patrol", "jump", "reactive") else 1.0
        push = pygame.Vector2(self.rect.center) - pygame.Vector2(source)
        if push.length_squared():
            push = push.normalize()
        self.vel += push * (10 if self.type == "reactive" else 6)

    def update(self, dt, level, player):
        self.anim += dt
        if self.stun_timer > 0:
            self.stun_timer -= dt
            self.vel.y += GRAVITY
            self._move(dt, level)
            return
        if self.type == "fly":
            self.pos.x += math.sin(self.anim * 2.0) * 45 * dt
            self.pos.y = self.base_y + math.sin(self.anim * 2.8) * 34
            self.rect.topleft = self.pos
            return
        if self.type == "reactive":
            delta = pygame.Vector2(player.rect.center) - pygame.Vector2(self.rect.center)
            if delta.length() < 280:
                self.vel.x += (1 if delta.x > 0 else -1) * 0.08
            self.vel.x = max(-3.0, min(3.0, self.vel.x))
        elif self.type == "jump" and abs(self.vel.y) < 0.1:
            self.vel.y = -10 if int(self.anim * 1.2) % 2 == 0 else self.vel.y
        else:
            self.vel.x = self.dir * 2.0
        self.vel.y += GRAVITY
        self._move(dt, level)

    def _move(self, dt, level):
        self.pos.x += self.vel.x * 60 * dt
        self.rect.x = round(self.pos.x)
        for p in level.solid_platforms:
            if self.rect.colliderect(p.rect):
                if self.vel.x > 0:
                    self.rect.right = p.rect.left
                    self.dir = -1
                elif self.vel.x < 0:
                    self.rect.left = p.rect.right
                    self.dir = 1
                self.pos.x = self.rect.x
                self.vel.x *= -0.4
        self.pos.y += self.vel.y * 60 * dt
        self.rect.y = round(self.pos.y)
        grounded = False
        for p in level.solid_platforms:
            if self.rect.colliderect(p.rect):
                if self.vel.y > 0:
                    self.rect.bottom = p.rect.top
                    self.vel.y = 0
                    grounded = True
                elif self.vel.y < 0:
                    self.rect.top = p.rect.bottom
                    self.vel.y = 0
                self.pos.y = self.rect.y
        if grounded:
            probe = self.rect.move(self.dir * 24, 4)
            if not any(probe.colliderect(p.rect) for p in level.solid_platforms):
                self.dir *= -1

    def draw(self, surface, camera):
        r = self.rect.move(-camera.x, -camera.y)
        color = RED if self.type == "patrol" else ORANGE if self.type == "jump" else PURPLE if self.type == "fly" else PINK
        if self.stun_timer > 0:
            color = (110, 150, 170)
        pygame.draw.rect(surface, color, r, border_radius=8)
        pygame.draw.circle(surface, WHITE, (r.centerx - 7, r.centery - 4), 3)
        pygame.draw.circle(surface, WHITE, (r.centerx + 7, r.centery - 4), 3)
        pygame.draw.line(surface, (15, 20, 34), (r.left + 8, r.bottom - 9), (r.right - 8, r.bottom - 9), 2)


class Player:
    def __init__(self, x, y):
        self.spawn = pygame.Vector2(x, y)
        self.rect = pygame.Rect(x + 8, y + 4, 32, 42)
        self.pos = pygame.Vector2(self.rect.topleft)
        self.vel = pygame.Vector2()
        self.health = 5
        self.crystals = 0
        self.on_ground = False
        self.wall_dir = 0
        self.double_jump_available = True
        self.dash_timer = 0.0
        self.dash_cooldown = 0.0
        self.invulnerable = 0.0
        self.facing = 1
        self.anim = 0.0

    def reset(self):
        self.rect.topleft = (self.spawn.x + 8, self.spawn.y + 4)
        self.pos = pygame.Vector2(self.rect.topleft)
        self.vel.update(0, 0)
        self.health = 5
        self.crystals = 0

    def handle_event(self, event, keys, particles):
        if event.type != pygame.KEYDOWN:
            return
        from settings import KEY_DASH, KEY_JUMP

        if event.key in KEY_JUMP:
            self.jump(particles)
        elif event.key in KEY_DASH:
            self.dash(keys, particles)

    def jump(self, particles):
        if self.on_ground:
            self.vel.y = PLAYER_JUMP
            self.double_jump_available = True
            particles.emit(self.rect.midbottom, CYAN, 12, 4, 0.4)
        elif self.wall_dir:
            self.vel.x = -self.wall_dir * PLAYER_WALL_JUMP_X
            self.vel.y = PLAYER_WALL_JUMP_Y
            self.double_jump_available = True
            particles.emit(self.rect.center, PINK, 12, 5, 0.4)
        elif self.double_jump_available:
            self.vel.y = PLAYER_JUMP * 0.86
            self.double_jump_available = False
            particles.emit(self.rect.center, PURPLE, 18, 5, 0.5)

    def dash(self, keys, particles):
        if self.dash_cooldown > 0:
            return
        direction = pygame.Vector2(self.facing, 0)
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            direction.y = -0.35
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            direction.y = 0.35
        if direction.length_squared():
            direction = direction.normalize()
        self.vel = direction * PLAYER_DASH_SPEED
        self.dash_timer = PLAYER_DASH_TIME
        self.dash_cooldown = PLAYER_DASH_COOLDOWN
        particles.burst_direction(self.rect.center, -direction, BLUE, 18)

    def update(self, dt, keys, level, particles):
        from settings import KEY_LEFT, KEY_RIGHT

        self.anim += dt
        self.invulnerable = max(0, self.invulnerable - dt)
        self.dash_cooldown = max(0, self.dash_cooldown - dt)
        move = 0
        if any(keys[k] for k in KEY_LEFT):
            move -= 1
        if any(keys[k] for k in KEY_RIGHT):
            move += 1
        if move:
            self.facing = move
            self.vel.x += move * PLAYER_ACCEL
        else:
            self.vel.x *= PLAYER_FRICTION
        self.vel.x = max(-PLAYER_MAX_SPEED, min(PLAYER_MAX_SPEED, self.vel.x))
        if self.dash_timer > 0:
            self.dash_timer -= dt
        else:
            self.vel.y += GRAVITY
        if self.wall_dir and not self.on_ground and self.vel.y > 4:
            self.vel.y = 4
        self._move_x(dt, level)
        self._move_y(dt, level)
        if self.rect.top > level.pixel_height + HEIGHT:
            self.hurt(99, particles)

    def _move_x(self, dt, level):
        self.pos.x += self.vel.x * 60 * dt
        self.rect.x = round(self.pos.x)
        self.wall_dir = 0
        for platform in level.solid_platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel.x > 0:
                    self.rect.right = platform.rect.left
                    self.wall_dir = 1
                elif self.vel.x < 0:
                    self.rect.left = platform.rect.right
                    self.wall_dir = -1
                self.pos.x = self.rect.x
                self.vel.x = 0

    def _move_y(self, dt, level):
        self.pos.y += self.vel.y * 60 * dt
        self.rect.y = round(self.pos.y)
        self.on_ground = False
        for platform in level.solid_platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel.y > 0:
                    self.rect.bottom = platform.rect.top
                    self.vel.y = 0
                    self.on_ground = True
                    self.double_jump_available = True
                    if hasattr(platform, "touched"):
                        platform.touched()
                    if isinstance(platform, MovingPlatform):
                        self.pos.x += platform.velocity.x * dt
                        self.rect.x = round(self.pos.x)
                elif self.vel.y < 0:
                    self.rect.top = platform.rect.bottom
                    self.vel.y = 0
                self.pos.y = self.rect.y

    def hurt(self, amount, particles):
        if self.invulnerable > 0:
            return
        self.health -= amount
        self.invulnerable = 1.0
        particles.emit(self.rect.center, RED, 24, 7, 0.8)

    def draw(self, surface, camera):
        r = self.rect.move(-camera.x, -camera.y)
        if self.invulnerable and int(self.invulnerable * 16) % 2 == 0:
            return
        lean = int(self.vel.x * 0.45)
        body = pygame.Rect(r.x + 3, r.y + 7, r.w - 6, r.h - 7)
        pygame.draw.rect(surface, (22, 34, 54), body.move(lean, 0), border_radius=9)
        pygame.draw.rect(surface, CYAN, body.move(lean, 0), 2, border_radius=9)
        pygame.draw.circle(surface, WHITE, (r.centerx + self.facing * 7 + lean, r.y + 18), 4)
        pygame.draw.line(surface, PINK, (r.centerx - 10 + lean, r.bottom - 8), (r.centerx + 10 + lean, r.bottom - 8), 3)
