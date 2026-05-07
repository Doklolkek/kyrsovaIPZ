import unittest

from model.drawing_model import DrawingModel
from tools.eraser_tool import EraserTool


class TestEraserTool(unittest.TestCase):

    def setUp(self):
        self.model = DrawingModel(width=50, height=50)

    def get_pixel(self, x=25, y=25):
        return self.model.get_composited_image().getpixel((x, y))[:3]

    def test_eraser_makes_pixel_white(self):
        """Ластик повинен стирати чорний колір до білого"""
        self.model.begin_action()
        self.model.draw.rectangle([0, 0, 49, 49], fill="black")
        self.model.end_action()

        tool = EraserTool(self.model)
        tool.set_brush_size(10)

        tool.on_mouse_down(25, 25)
        tool.on_mouse_up(25, 25)

        # Перевіряємо, що піксель став білим
        self.assertEqual(self.get_pixel(), (255, 255, 255))


if __name__ == "__main__":
    unittest.main(verbosity=2)