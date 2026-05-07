from abc import ABC, abstractmethod


class Command(ABC):
    """Абстрактний базовий клас для команд (Command Pattern)"""

    @abstractmethod
    def execute(self):
        """Виконати або повторити команду"""
        pass

    @abstractmethod
    def undo(self):
        """Скасувати команду"""
        pass