from commands.command import Command


class LayerStateCommand(Command):
    """Команда для збереження стану всіх шарів до та після дії"""

    def __init__(self, model, before_state, after_state):
        self.model = model
        self.before_state = before_state
        self.after_state = after_state

    def execute(self):
        """Повторити дію"""
        self.model.restore_state(self.after_state)

    def undo(self):
        """Скасувати дію"""
        self.model.restore_state(self.before_state)