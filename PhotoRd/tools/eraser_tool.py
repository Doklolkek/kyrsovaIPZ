from tools.base_tool import BaseTool
import math


class EraserTool(BaseTool):
    """Інструмент Ластик"""

    def __init__(self, model):
        super().__init__(model)
        self.brush_size = 15  # ластик за замовчуванням трохи більший
        self.last_x = None
        self.last_y = None

    def on_mouse_down(self, x: int, y: int):
        self.last_x, self.last_y = x, y
        self.erase_at(x, y)

    def on_mouse_drag(self, x: int, y: int):
        if self.last_x is not None and self.last_y is not None:
            self.erase_between(self.last_x, self.last_y, x, y)

        self.last_x, self.last_y = x, y

    def on_mouse_up(self, x: int, y: int):
        self.last_x = None
        self.last_y = None

    def set_color(self, color: str):
        pass  # ластик ігнорує вибір кольору

    def erase_between(self, x1: int, y1: int, x2: int, y2: int):
        distance = math.hypot(x2 - x1, y2 - y1)
        step = max(1, self.brush_size // 4)
        steps = max(1, int(distance / step))

        for i in range(steps + 1):
            t = i / steps
            x = int(x1 + (x2 - x1) * t)
            y = int(y1 + (y2 - y1) * t)
            self.erase_at(x, y)

    def erase_at(self, x: int, y: int):
        radius = self.brush_size // 2

        self.model.draw.ellipse(
            [
                x - radius,
                y - radius,
                x + radius,
                y + radius
            ],
            fill="white"
        )