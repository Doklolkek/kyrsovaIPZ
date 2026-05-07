import unittest

from model.drawing_model import DrawingModel


class TestDrawingModel(unittest.TestCase):

    def setUp(self):
        self.model = DrawingModel(width=50, height=50)

    def get_pixel(self, x=25, y=25):
        return self.model.get_composited_image().getpixel((x, y))[:3]

    def test_initial_image_is_white(self):
        """Початкове зображення повинно бути білим"""
        self.assertEqual(self.get_pixel(), (255, 255, 255))

    def test_clear_makes_canvas_white(self):
        """clear() повинен повністю очистити полотно"""
        self.model.begin_action()
        self.model.draw.rectangle([0, 0, 49, 49], fill="black")
        self.model.end_action()

        self.model.clear()
        self.assertEqual(self.get_pixel(), (255, 255, 255))

    def test_add_layer_increases_layer_count(self):
        """Додавання шару збільшує кількість шарів"""
        initial_count = len(self.model.layers)
        self.model.add_layer()
        self.assertEqual(len(self.model.layers), initial_count + 1)

    def test_active_layer_changes_after_add(self):
        """Після додавання нового шару він стає активним"""
        self.model.add_layer()
        self.assertEqual(self.model.active_layer_index, len(self.model.layers) - 1)

    def test_toggle_layer_visibility(self):
        """Можна перемикати видимість шару"""
        self.model.add_layer()
        was_visible = self.model.layers[1]["visible"]

        self.model.toggle_active_layer_visibility()
        self.assertNotEqual(self.model.layers[1]["visible"], was_visible)

    def test_apply_filter_changes_image(self):
        """Фільтр повинен змінювати зображення"""
        self.model.begin_action()
        self.model.draw.rectangle([0, 0, 49, 49], fill="red")
        self.model.end_action()

        before = self.get_pixel()
        self.model.apply_filter("invert")
        after = self.get_pixel()

        self.assertNotEqual(before, after)


if __name__ == "__main__":
    unittest.main(verbosity=2)