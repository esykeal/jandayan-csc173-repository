"""Draw the OpenCV game screens and define clickable buttons."""

from dataclasses import dataclass
from math import ceil

import cv2
import numpy as np

WINDOW_NAME = "Air Pictionary"
WIDTH, HEIGHT = 1280, 720

CANVAS_X, CANVAS_Y = 28, 124
CANVAS_WIDTH, CANVAS_HEIGHT = 896, 504

# OpenCV colors use blue, green, red order.
BACKGROUND = (245, 243, 238)
WHITE = (255, 255, 255)
INK = (46, 36, 30)
MUTED = (115, 100, 85)
ACCENT = (192, 76, 58)
ACCENT_HOVER = (166, 60, 44)
BORDER = (227, 221, 213)
PANEL_HOVER = (243, 233, 220)
SUCCESS = (107, 141, 36)
FONT = cv2.FONT_HERSHEY_SIMPLEX

CURSOR_COLORS = {
    "DRAW": (103, 230, 188),
    "MOVE": (244, 203, 89),
    "IDLE": (225, 225, 225),
}


@dataclass(frozen=True)
class Button:
    action: str
    label: str
    bounds: tuple[int, int, int, int]
    primary: bool = False

    def contains(self, point):
        x, y, width, height = self.bounds
        px, py = point
        return x <= px < x + width and y <= py < y + height


def buttons_for(screen, status, fullscreen):
    if screen == "HOME":
        return (
            Button("play", "Play", (58, 388, 330, 64), True),
            Button("settings", "Settings", (58, 468, 156, 54)),
            Button("exit", "Exit", (232, 468, 156, 54)),
        )

    if screen == "SETTINGS":
        mode = "Fullscreen" if fullscreen else "Windowed"
        return (
            Button("fullscreen", mode, (58, 314, 330, 64), True),
            Button("back", "Back", (58, 408, 156, 54)),
        )

    if status == "PLAYING":
        return (Button("clear", "Clear canvas", (956, 555, 268, 48)),)

    return (
        Button("play", "Play again", (956, 555, 268, 48), True),
        Button("back", "Main menu", (956, 610, 268, 48)),
    )


def panel(image, x, y, width, height, color=WHITE):
    cv2.rectangle(
        image, (x, y), (x + width - 1, y + height - 1), color, -1
    )


def text(image, value, x, y, scale=0.65, color=INK, weight=1):
    cv2.putText(
        image, value, (x, y), FONT, scale, color, weight, cv2.LINE_AA
    )


def draw_button(image, button, pointer):
    x, y, width, height = button.bounds
    hovered = button.contains(pointer)

    if button.primary:
        color = ACCENT_HOVER if hovered else ACCENT
        label_color = WHITE
    else:
        color = PANEL_HOVER if hovered else WHITE
        label_color = INK

    panel(image, x, y, width, height, color)

    if not button.primary:
        cv2.rectangle(
            image, (x, y), (x + width - 1, y + height - 1), BORDER, 1
        )

    size, _ = cv2.getTextSize(button.label, FONT, 0.72, 2)
    text(
        image,
        button.label,
        x + (width - size[0]) // 2,
        y + (height + size[1]) // 2,
        0.72,
        label_color,
        2,
    )


def draw_menu(image, frame, screen):
    panel(image, 488, 28, 764, 664, INK)
    preview = cv2.resize(frame, (708, 398), interpolation=cv2.INTER_LINEAR)
    image[108:506, 516:1224] = preview

    text(image, "Camera preview", 516, 76, 0.66, WHITE, 2)
    text(image, "Index finger to draw", 516, 556, 0.84, WHITE, 2)
    text(image, "Raise your middle finger to move the pen.", 516, 595, 0.63, WHITE)

    if screen == "HOME":
        text(image, "Air", 52, 164, 2.8, INK, 5)
        text(image, "Pictionary", 52, 259, 2.06, ACCENT, 4)
        text(image, "Sketch a prompt in the air.", 58, 316, 0.7, INK, 2)
        text(image, "Give the AI 30 seconds to guess.", 58, 350, 0.62, MUTED)
        text(image, "N  Play     F  Fullscreen     Q  Exit", 58, 648, 0.53, MUTED)
    else:
        height, width = frame.shape[:2]
        text(image, "Settings", 55, 172, 1.95, INK, 4)
        text(image, "Display mode", 58, 293, 0.78, INK, 2)
        text(image, f"Camera input   {width} x {height}", 58, 541, 0.64, MUTED)
        text(
            image,
            f"Drawing canvas   {CANVAS_WIDTH} x {CANVAS_HEIGHT}",
            58,
            580,
            0.64,
            MUTED,
        )


def draw_game(image, frame, drawing, game, predictions, pen_position, mode):
    panel(image, 28, 28, 1224, 76)
    text(image, f"Draw  {game.target or '-'}", 52, 77, 1.12, INK, 3)
    text(image, f"Round  {game.round_number}", 760, 75, 0.72, MUTED, 2)
    text(image, f"Score  {game.score}", 925, 75, 0.72, MUTED, 2)

    seconds = ceil(game.remaining_time)
    timer_color = ACCENT if seconds > 5 else (56, 61, 194)
    text(image, f"{seconds:2d}s", 1135, 78, 1.13, timer_color, 3)

    camera = cv2.resize(frame, (CANVAS_WIDTH, CANVAS_HEIGHT))
    camera = cv2.convertScaleAbs(camera, alpha=0.72)
    camera[drawing.canvas > 0] = WHITE

    if pen_position is not None:
        cv2.circle(camera, pen_position, 11, INK, -1, cv2.LINE_AA)
        cv2.circle(camera, pen_position, 8, CURSOR_COLORS[mode], -1, cv2.LINE_AA)

    image[
        CANVAS_Y:CANVAS_Y + CANVAS_HEIGHT,
        CANVAS_X:CANVAS_X + CANVAS_WIDTH,
    ] = camera

    panel(image, 944, 124, 308, 556)
    text(image, "AI guesses", 960, 171, 0.98, INK, 2)

    if predictions:
        for index, (label, confidence) in enumerate(predictions):
            y = 224 + index * 62
            text(image, f"{index + 1}. {label}", 960, y, 0.67, INK, 2)

            value = f"{confidence:.0%}"
            size, _ = cv2.getTextSize(value, FONT, 0.56, 1)
            text(image, value, 1220 - size[0], y, 0.56, MUTED)

            panel(image, 960, y + 12, 260, 5, BORDER)
            bar_width = round(260 * confidence)
            if bar_width:
                panel(image, 960, y + 12, bar_width, 5, ACCENT)
    else:
        text(image, "Waiting for your sketch", 960, 224, 0.57, MUTED)

    if game.status == "WON":
        text(image, "Correct! +100", 960, 497, 0.93, SUCCESS, 2)
    elif game.status == "LOST":
        text(image, "Time's up!", 960, 497, 0.93, INK, 2)
    else:
        text(
            image,
            f"Correct guesses  {game.match_count}/{game.required_matches}",
            960,
            496,
            0.63,
            MUTED,
        )

    text(image, f"Pen  {mode}", 28, 665, 0.65, INK, 2)
    text(
        image,
        "C  Clear     N  Next round     F  Fullscreen     Q  Exit",
        390,
        665,
        0.58,
        MUTED,
    )


def render(frame, screen, drawing, game, predictions, position, mode, buttons, pointer):
    image = np.full((HEIGHT, WIDTH, 3), BACKGROUND, dtype=np.uint8)

    if screen == "GAME":
        draw_game(image, frame, drawing, game, predictions, position, mode)
    else:
        draw_menu(image, frame, screen)

    for button in buttons:
        draw_button(image, button, pointer)

    return image