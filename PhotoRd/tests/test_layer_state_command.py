import unittest

from model.drawing_model import DrawingModel
from commands.layer_state_command import LayerStateCommand


class TestLayerStateCommand(unittest.TestCase):

    def setUp(self):
        self.model = DrawingModel(width=40, height=40)

    def get_pixel(self, x=20, y=20):
        return self.model.get_composited_image().getpixel((x, y))[:3]

    def test_undo_restores_before_state(self):
        """LayerStateCommand.undo() повинен відновлювати попередній стан шарів"""
        before_state = self.model._copy_layers_state()

        self.model.begin_action()
        self.model.draw.rectangle([5, 5, 35, 35], fill="red")
        self.model.end_action()

        after_state = self.model._copy_layers_state()

        command = LayerStateCommand(self.model, before_state, after_state)

        command.undo()
        self.assertEqual(self.get_pixel(), (255, 255, 255))

    def test_execute_restores_after_state(self):
        """LayerStateCommand.execute() повинен відновлювати стан після дії"""
        before_state = self.model._copy_layers_state()

        self.model.begin_action()
        self.model.draw.rectangle([5, 5, 35, 35], fill="blue")
        self.model.end_action()

        after_state = self.model._copy_layers_state()

        command = LayerStateCommand(self.model, before_state, after_state)

        command.undo()
        command.execute()

        self.assertEqual(self.get_pixel(), (0, 0, 255))


if __name__ == "__main__":
    unittest.main(verbosity=2)