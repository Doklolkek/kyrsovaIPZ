from abc import ABC, abstractmethod
from PIL import ImageDraw


class BaseTool(ABC):
    """Абстрактний базовий клас для всіх інструментів (Strategy Pattern)"""

    def __init__(self, model):
        self.model = model
        self.color = "#000000"
        self.brush_size = 5

    @abstractmethod
    def on_mouse_down(self, x: int, y: int):
        """Коли натиснули кнопку миші"""
        pass

    @abstractmethod
    def on_mouse_drag(self, x: int, y: int):
        """Коли тягнемо мишу з натиснутою кнопкою"""
        pass

    @abstractmethod
    def on_mouse_up(self, x: int, y: int):
        """Коли відпустили кнопку миші"""
        pass

    def set_color(self, color: str):
        self.color = color

    def set_brush_size(self, size: int):
        self.brush_size = max(1, size)