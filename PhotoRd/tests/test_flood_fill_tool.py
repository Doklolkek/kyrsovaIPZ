import unittest

from model.drawing_model import DrawingModel
from tools.flood_fill_tool import FloodFillTool


class TestFloodFillTool(unittest.TestCase):

    def setUp(self):
        self.model = DrawingModel(width=30, height=30)

    def get_pixel(self, x=15, y=15):
        return self.model.get_composited_image().getpixel((x, y))[:3]

    def test_flood_fill_changes_area_color(self):
        """Заливка повинна змінювати колір області"""
        self.model.begin_action()
        self.model.draw.ellipse([5, 5, 25, 25], fill="black")
        self.model.end_action()

        self.assertEqual(self.get_pixel(), (0, 0, 0))

        tool = FloodFillTool(self.model)
        tool.set_color("#ff0000")

        tool.on_mouse_down(15, 15)

        self.assertEqual(self.get_pixel(), (255, 0, 0))

    def test_flood_fill_does_nothing_on_same_color(self):
        """Заливка не повинна нічого робити, якщо колір вже такий самий"""
        self.model.begin_action()
        self.model.draw.rectangle([0, 0, 29, 29], fill="blue")
        self.model.end_action()

        tool = FloodFillTool(self.model)
        tool.set_color("#0000ff")

        tool.on_mouse_down(15, 15)

        self.assertEqual(self.get_pixel(), (0, 0, 255))


if __name__ == "__main__":
    unittest.main(verbosity=2)