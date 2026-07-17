import pygame, config

ALLOWED_CHARACTERS = (
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789"
)

MAX_LENGTH = 40

class TextInput:
    def __init__(self, prompt: str, initial_text: str = ""):
        self.prompt = prompt
        self.text = initial_text
        self.done = False
        self.cancelled = False
    

    def handle_event(self, event) -> None:

        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_RETURN:
            self.done = True
        elif event.key == pygame.K_ESCAPE:
            self.done = True
            self.cancelled = True
        elif event.key == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
        else:
            char = event.unicode
            if char in ALLOWED_CHARACTERS and len(self.text) < MAX_LENGTH:
                self.text += char

    def draw(self, screen, font) -> None:
        bar_height = 36
        bar_rect = pygame.Rect(
            0,
            screen.get_height() - bar_height,
            screen.get_width(),
            bar_height
        )

        pygame.draw.rect(screen, config.COLOR_INPUT_BG, bar_rect)
        pygame.draw.line(
            screen, config.COLOR_SHEET_BORDER,
            (0, bar_rect.top),
            (screen.get_width(), bar_rect.top), 1
        )

        display_text = f"{self.prompt}: {self.text}_"
        text_surface = font.render(display_text, True, config.COLOR_INPUT_TEXT)
        text_y = bar_rect.top + (bar_height - text_surface.get_height()) // 2
        screen.blit(text_surface, (10, text_y))