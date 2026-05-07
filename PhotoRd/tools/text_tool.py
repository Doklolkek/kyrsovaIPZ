from tkinter import simpledialog
from PIL import ImageFont

from tools.base_tool import BaseTool


class TextTool(BaseTool):
    """Інструмент для додавання тексту"""

    def __init__(
        self,
        model,
        font_family: str = "Arial",
        font_size: int = 24,
        bold: bool = False,
        italic: bool = False
    ):
        super().__init__(model)
        self.font_family = font_family
        self.font_size = font_size
        self.bold = bold
        self.italic = italic
        self.font = self._load_font()

    def set_text_options(
        self,
        font_family: str,
        font_size: int,
        bold: bool,
        italic: bool
    ):
        self.font_family = font_family
        self.font_size = max(8, min(120, int(font_size)))
        self.bold = bold
        self.italic = italic
        self.font = self._load_font()

    def on_mouse_down(self, x: int, y: int):
        text = simpledialog.askstring(
            "Додати текст",
            "Введіть текст:",
            initialvalue=""
        )

        if not text:
            return

        self.model.draw.text(
            (x, y),
            text,
            fill=self.color,
            font=self.font
        )

    def on_mouse_drag(self, x: int, y: int):
        pass

    def on_mouse_up(self, x: int, y: int):
        pass

    def _load_font(self):
        """Підбирає файл шрифту залежно від вибраного сімейства та стилю"""
        font_candidates = self._get_font_candidates()

        for font_name in font_candidates:
            try:
                return ImageFont.truetype(font_name, self.font_size)
            except OSError:
                continue

        return ImageFont.load_default()

    def _get_font_candidates(self):
        family = self.font_family.lower()

        if "times" in family:
            if self.bold and self.italic:
                return ["timesbi.ttf", "Times New Roman Bold Italic.ttf"]
            if self.bold:
                return ["timesbd.ttf", "Times New Roman Bold.ttf"]
            if self.italic:
                return ["timesi.ttf", "Times New Roman Italic.ttf"]
            return ["times.ttf", "Times New Roman.ttf"]

        if "courier" in family:
            if self.bold and self.italic:
                return ["courbi.ttf", "Courier New Bold Italic.ttf"]
            if self.bold:
                return ["courbd.ttf", "Courier New Bold.ttf"]
            if self.italic:
                return ["couri.ttf", "Courier New Italic.ttf"]
            return ["cour.ttf", "Courier New.ttf"]

        if "calibri" in family:
            if self.bold and self.italic:
                return ["calibriz.ttf", "Calibri Bold Italic.ttf"]
            if self.bold:
                return ["calibrib.ttf", "Calibri Bold.ttf"]
            if self.italic:
                return ["calibrii.ttf", "Calibri Italic.ttf"]
            return ["calibri.ttf", "Calibri.ttf"]

        if "verdana" in family:
            if self.bold and self.italic:
                return ["verdanaz.ttf", "Verdana Bold Italic.ttf"]
            if self.bold:
                return ["verdanab.ttf", "Verdana Bold.ttf"]
            if self.italic:
                return ["verdanai.ttf", "Verdana Italic.ttf"]
            return ["verdana.ttf", "Verdana.ttf"]

        if "dejavu" in family:
            if self.bold and self.italic:
                return ["DejaVuSans-BoldOblique.ttf"]
            if self.bold:
                return ["DejaVuSans-Bold.ttf"]
            if self.italic:
                return ["DejaVuSans-Oblique.ttf"]
            return ["DejaVuSans.ttf"]

        if self.bold and self.italic:
            return ["arialbi.ttf", "Arial Bold Italic.ttf"]
        if self.bold:
            return ["arialbd.ttf", "Arial Bold.ttf"]
        if self.italic:
            return ["ariali.ttf", "Arial Italic.ttf"]

        return ["arial.ttf", "Arial.ttf", "DejaVuSans.ttf"]