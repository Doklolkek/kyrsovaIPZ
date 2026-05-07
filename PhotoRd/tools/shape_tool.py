from tools.base_tool import BaseTool
from PIL import ImageDraw


class ShapeTool(BaseTool):
    """Інструмент геометричних фігур"""

    def __init__(self, model, shape_type: str):
        super().__init__(model)
        self.shape_type = shape_type
        self.start_x = None
        self.start_y = None
        self.preview_image = None

    def on_mouse_down(self, x: int, y: int):
        self.start_x = x
        self.start_y = y
        self.preview_image = self.model.image.copy()

    def on_mouse_drag(self, x: int, y: int):
        if self.start_x is None or self.start_y is None or self.preview_image is None:
            return

        temp_image = self.preview_image.copy()
        draw = ImageDraw.Draw(temp_image)

        self._draw_shape(draw, x, y)

        self._set_active_layer_image(temp_image)

    def on_mouse_up(self, x: int, y: int):
        if self.start_x is None or self.start_y is None or self.preview_image is None:
            return

        final_image = self.preview_image.copy()
        draw = ImageDraw.Draw(final_image)

        self._draw_shape(draw, x, y)

        self._set_active_layer_image(final_image)

        self.start_x = None
        self.start_y = None
        self.preview_image = None

    def _draw_shape(self, draw: ImageDraw.ImageDraw, x: int, y: int):
        """Малює вибрану фігуру на переданому ImageDraw"""
        if self.shape_type == "line":
            draw.line(
                [self.start_x, self.start_y, x, y],
                fill=self.color,
                width=self.brush_size
            )

        elif self.shape_type == "rect":
            x0, y0, x1, y1 = self._normalize(x, y)
            draw.rectangle(
                [x0, y0, x1, y1],
                outline=self.color,
                width=self.brush_size
            )

        elif self.shape_type == "ellipse":
            x0, y0, x1, y1 = self._normalize(x, y)
            draw.ellipse(
                [x0, y0, x1, y1],
                outline=self.color,
                width=self.brush_size
            )

    def _normalize(self, x: int, y: int):
        """Нормалізує координати для прямокутника та еліпса"""
        return (
            min(self.start_x, x),
            min(self.start_y, y),
            max(self.start_x, x),
            max(self.start_y, y)
        )

    def _set_active_layer_image(self, image):
        """Оновлює зображення активного шару після preview або фінального малювання"""
        self.model.layers[self.model.active_layer_index]["image"] = image
        self.model.image = image
        self.model.draw = ImageDraw.Draw(self.model.image)