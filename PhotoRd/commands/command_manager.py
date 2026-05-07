class CommandManager:
    """Менеджер команд для Undo/Redo"""

    def __init__(self):
        self.undo_stack = []
        self.redo_stack = []

    def add_command(self, command):
        """Додати вже виконану команду в історію"""
        self.undo_stack.append(command)
        self.redo_stack.clear()

    def undo(self):
        """Скасувати останню команду"""
        if not self.undo_stack:
            return False

        command = self.undo_stack.pop()
        command.undo()
        self.redo_stack.append(command)
        return True

    def redo(self):
        """Повторити скасовану команду"""
        if not self.redo_stack:
            return False

        command = self.redo_stack.pop()
        command.execute()
        self.undo_stack.append(command)
        return True

    def clear(self):
        """Очистити історію команд"""
        self.undo_stack.clear()
        self.redo_stack.clear()