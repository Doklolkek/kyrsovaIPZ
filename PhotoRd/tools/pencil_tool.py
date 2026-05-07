from tools.base_tool import BaseTool


class PencilTool(BaseTool):
    """Гладкий олівець з круглим пензлем"""

    def __init__(self, model):
        super().__init__(model)
        self.last_x = None
        self.last_y = None

    def on_mouse_down(self, x: int, y: int):
        self.last_x = x
        self.last_y = y
        self._draw_smooth_point(x, y)

    def on_mouse_drag(self, x: int, y: int):
        if self.last_x is not None:
            # Лінія між точками
            self.model.draw.line([self.last_x, self.last_y, x, y],
                                 fill=self.color,
                                 width=self.brush_size)
            # Круг в поточній точці для максимальної гладкості
            self._draw_smooth_point(x, y)

        self.last_x = x
        self.last_y = y

    def on_mouse_up(self, x: int, y: int):
        self.last_x = None
        self.last_y = None

    def _draw_smooth_point(self, x: int, y: int):
        r = self.brush_size // 2
        self.model.draw.ellipse(
            [x - r, y - r, x + r, y + r],
            fill=self.color
        )