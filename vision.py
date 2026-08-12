import cv2
import pygame


def capture_screen(surface):
    view = pygame.surfarray.array3d(surface).transpose((1, 0, 2))
    return cv2.cvtColor(view, cv2.COLOR_RGB2BGR)


def _template_surface(width, height, color, label, font, bg=(30, 30, 60)):
    surf = pygame.Surface((width, height + 26))
    surf.fill(bg)
    pygame.draw.rect(surf, color, (0, 0, width, height), border_radius=8)
    text = font.render(label, True, (255, 255, 255))
    surf.blit(text, text.get_rect(center=(width // 2, height + 14)))
    return surf


class Vision:
    def __init__(self):
        self.icons = {}
        self.buttons = {}

    def register_icon(self, name, template):
        self.icons[name] = template

    def register_button(self, label, template):
        self.buttons[label] = template

    def locate_icon(self, screen, name, threshold=0.80):
        template = self.icons.get(name)
        if template is None:
            return None
        image = capture_screen(screen)
        if image.shape[0] < template.shape[0] or image.shape[1] < template.shape[1]:
            return None
        result = cv2.matchTemplate(image, template, cv2.TM_CCOEFF_NORMED)
        _, score, _, loc = cv2.minMaxLoc(result)
        print(f'[Vision] {name} score = {score:.3f}')
        if score < threshold:
            return None
        h, w = template.shape[:2]
        return (loc[0] + w // 2, loc[1] + h // 2)

    def locate_button(self, screen, label, threshold=0.82):
        template = self.buttons.get(label)
        if template is None:
            return None
        image = capture_screen(screen)
        result = cv2.matchTemplate(image, template, cv2.TM_CCOEFF_NORMED)
        _, score, _, loc = cv2.minMaxLoc(result)
        print(f"[Vision] button '{label}' score = {score:.3f}")
        if score < threshold:
            return None
        h, w = template.shape[:2]
        return (loc[0] + w // 2, loc[1] + h // 2)

    @staticmethod
    def icon_template_from_surface(surface, name, font, bg=(30, 30, 60)):
        return capture_screen(surface)

    @staticmethod
    def generate_icon_template(width, height, color, label, font, bg=(30, 30, 60)):
        return capture_screen(_template_surface(width, height, color, label, font, bg))

    @staticmethod
    def generate_button_template(label, width, height, color, font):
        surf = pygame.Surface((width, height))
        surf.fill((240, 240, 240))
        pygame.draw.rect(surf, color, (0, 0, width, height), border_radius=5)
        pygame.draw.rect(surf, (50, 50, 50), (0, 0, width, height), 1, border_radius=5)
        text = font.render(label, True, (20, 20, 20))
        surf.blit(text, text.get_rect(center=(width // 2, height // 2)))
        return capture_screen(surf)
