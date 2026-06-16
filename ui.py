import pygame

from settings import CYAN, GREEN, HEIGHT, PANEL, PINK, PURPLE, RED, WHITE, WIDTH, YELLOW


class UI:
    def __init__(self):
        pygame.font.init()
        self.title = pygame.font.Font(None, 78)
        self.large = pygame.font.Font(None, 44)
        self.font = pygame.font.Font(None, 30)
        self.small = pygame.font.Font(None, 23)

    def text(self, surface, text, pos, color=WHITE, font=None, center=False):
        image = (font or self.font).render(text, True, color)
        rect = image.get_rect()
        rect.center = pos if center else rect.center
        if not center:
            rect.topleft = pos
        surface.blit(image, rect)
        return rect

    def panel(self, surface, rect):
        pygame.draw.rect(surface, (*PANEL, 222), rect, border_radius=8)
        pygame.draw.rect(surface, CYAN, rect, 2, border_radius=8)

    def button(self, surface, rect, label, active=True, selected=False):
        fill = (24, 35, 62) if active else (31, 33, 44)
        border = YELLOW if selected else CYAN if active else (82, 88, 110)
        pygame.draw.rect(surface, fill, rect, border_radius=7)
        pygame.draw.rect(surface, border, rect, 2, border_radius=7)
        self.text(surface, label, rect.center, WHITE if active else (130, 136, 152), self.font, True)

    def main_menu(self, surface, selected):
        self.text(surface, "ECHO RUNNER", (WIDTH // 2, 135), CYAN, self.title, True)
        self.text(surface, "2D puzzle platformer powered by visible sound waves", (WIDTH // 2, 198), WHITE, self.font, True)
        options = ["Start", "Level Select", "Quit"]
        for i, option in enumerate(options):
            self.button(surface, pygame.Rect(WIDTH // 2 - 145, 290 + i * 70, 290, 48), option, True, i == selected)

    def level_select(self, surface, save, count, selected):
        self.text(surface, "Level Select", (WIDTH // 2, 90), CYAN, self.title, True)
        for i in range(count):
            x = WIDTH // 2 - 235 + (i % 4) * 155
            y = 190 + (i // 4) * 110
            unlocked = save.is_unlocked(i)
            label = f"{i + 1}"
            self.button(surface, pygame.Rect(x, y, 100, 64), label, unlocked, i == selected)
            best = save.best_time(i)
            if best is not None:
                self.text(surface, f"{best:.2f}s", (x + 50, y + 80), GREEN, self.small, True)
        self.text(surface, "Esc - back", (WIDTH // 2, HEIGHT - 72), WHITE, self.font, True)

    def hud(self, surface, level, wave_ready):
        self.text(surface, f"HP {level.player.health}", (22, 18), RED, self.font)
        self.text(surface, f"Crystals {level.player.crystals}", (22, 50), YELLOW, self.font)
        self.text(surface, f"Time {level.time:05.2f}", (22, 82), WHITE, self.font)
        pygame.draw.rect(surface, (30, 38, 58), (WIDTH - 242, 24, 210, 18), border_radius=9)
        pygame.draw.rect(surface, PURPLE, (WIDTH - 242, 24, int(210 * wave_ready), 18), border_radius=9)
        pygame.draw.rect(surface, CYAN, (WIDTH - 242, 24, 210, 18), 2, border_radius=9)
        self.text(surface, "Wave", (WIDTH - 242, 48), WHITE, self.small)

    def pause(self, surface):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))
        rect = pygame.Rect(WIDTH // 2 - 210, HEIGHT // 2 - 100, 420, 190)
        self.panel(surface, rect)
        self.text(surface, "Paused", (WIDTH // 2, HEIGHT // 2 - 48), CYAN, self.large, True)
        self.text(surface, "Esc - resume    R - restart    M - menu", (WIDTH // 2, HEIGHT // 2 + 18), WHITE, self.font, True)

    def end_screen(self, surface, title, subtitle):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        surface.blit(overlay, (0, 0))
        rect = pygame.Rect(WIDTH // 2 - 260, HEIGHT // 2 - 125, 520, 240)
        self.panel(surface, rect)
        self.text(surface, title, (WIDTH // 2, HEIGHT // 2 - 58), CYAN if title != "Defeat" else PINK, self.large, True)
        self.text(surface, subtitle, (WIDTH // 2, HEIGHT // 2), WHITE, self.font, True)
        self.text(surface, "Enter - continue    R - retry    M - menu", (WIDTH // 2, HEIGHT // 2 + 62), WHITE, self.font, True)
