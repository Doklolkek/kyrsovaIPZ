import unittest

from model.drawing_model import DrawingModel
from tools.pencil_tool import PencilTool


class TestPencilTool(unittest.TestCase):

    def setUp(self):
        self.model = DrawingModel(width=50, height=50)

    def get_pixel(self, x=25, y=25):
        return self.model.get_composited_image().getpixel((x, y))[:3]

    def test_pencil_draws_black_pixel(self):
        """PencilTool повинен малювати чорним кольором"""
        tool = PencilTool(self.model)
        tool.set_color("#000000")
        tool.set_brush_size(5)

        self.model.begin_action()
        tool.on_mouse_down(25, 25)
        tool.on_mouse_drag(27, 27)
        tool.on_mouse_up(27, 27)
        self.model.end_action()

        self.assertEqual(self.get_pixel(), (0, 0, 0))

    def test_pencil_draws_custom_color(self):
        """PencilTool повинен малювати заданим кольором"""
        tool = PencilTool(self.model)
        tool.set_color("#ff0000")
        tool.set_brush_size(3)

        self.model.begin_action()
        tool.on_mouse_down(20, 20)
        tool.on_mouse_up(20, 20)
        self.model.end_action()

        self.assertEqual(self.get_pixel(20, 20), (255, 0, 0))

    def test_pencil_respects_brush_size(self):
        """Розмір пензля повинен впливати на товщину лінії"""
        tool = PencilTool(self.model)
        tool.set_color("#0000ff")
        tool.set_brush_size(8)

        self.model.begin_action()
        tool.on_mouse_down(10, 10)
        tool.on_mouse_drag(30, 10)
        tool.on_mouse_up(30, 10)
        self.model.end_action()

        self.assertEqual(self.get_pixel(20, 10), (0, 0, 255))


if __name__ == "__main__":
    unittest.main(verbosity=2)