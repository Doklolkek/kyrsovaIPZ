from tools.base_tool import BaseTool
from PIL import ImageDraw


class FloodFillTool(BaseTool):
    """Заливка використовуючи вбудовану функцію Pillow"""

    def __init__(self, model):
        super().__init__(model)
        self.tolerance = 25

    def on_mouse_down(self, x: int, y: int):
        self.flood_fill(x, y)

    def on_mouse_drag(self, x: int, y: int):
        pass

    def on_mouse_up(self, x: int, y: int):
        pass

    def flood_fill(self, x: int, y: int):
        if not (0 <= x < self.model.width and 0 <= y < self.model.height):
            return

        fill_color = tuple(
            int(self.color.lstrip("#")[i:i + 2], 16)
            for i in (0, 2, 4)
        ) + (255,)

        try:
            ImageDraw.floodfill(
                self.model.image,
                xy=(x, y),
                value=fill_color,
                thresh=self.tolerance
            )

            self.model.draw = ImageDraw.Draw(self.model.image)

        except Exception as error:
            print(f"Помилка заливки: {error}")