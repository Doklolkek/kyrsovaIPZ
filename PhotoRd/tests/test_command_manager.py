import unittest
from PIL import Image

from model.drawing_model import DrawingModel
from commands.command_manager import CommandManager


class TestCommandManager(unittest.TestCase):

    def setUp(self):
        self.model = DrawingModel(width=100, height=100)
        self.assertEqual(self.model.get_composited_image().getpixel((50, 50))[:3], (255, 255, 255))

    def test_undo_redo_with_layers(self):
        """Тест undo/redo при роботі з шарами"""
        initial_pixel = self.model.get_composited_image().getpixel((50, 50))[:3]

        self.model.begin_action()
        self.model.draw.rectangle([20, 20, 80, 80], fill=(255, 0, 0, 255))  # червоний прямокутник
        self.model.end_action()

        self.assertEqual(self.model.get_composited_image().getpixel((50, 50))[:3], (255, 0, 0))

        self.assertTrue(self.model.undo())
        self.assertEqual(self.model.get_composited_image().getpixel((50, 50))[:3], initial_pixel)

        self.assertTrue(self.model.redo())
        self.assertEqual(self.model.get_composited_image().getpixel((50, 50))[:3], (255, 0, 0))

    def test_undo_when_no_actions(self):
        """Перевіряємо undo при порожній історії"""
        self.assertFalse(self.model.undo())

    def test_redo_when_no_actions(self):
        """Перевіряємо redo при порожній історії redo"""
        self.assertFalse(self.model.redo())

    def test_multiple_actions_undo_redo(self):
        """Кілька дій підряд + undo/redo"""
        self.model.begin_action()
        self.model.draw.rectangle([10, 10, 40, 40], fill="red")
        self.model.end_action()

        self.model.begin_action()
        self.model.draw.rectangle([60, 60, 90, 90], fill="blue")
        self.model.end_action()

        self.assertTrue(self.model.undo())
        self.assertTrue(self.model.undo())

        self.assertEqual(self.model.get_composited_image().getpixel((50, 50))[:3], (255, 255, 255))

        self.assertTrue(self.model.redo())
        self.assertTrue(self.model.redo())

        self.assertEqual(self.model.get_composited_image().getpixel((70, 70))[:3], (0, 0, 255))  # blue


if __name__ == "__main__":
    unittest.main(verbosity=2)