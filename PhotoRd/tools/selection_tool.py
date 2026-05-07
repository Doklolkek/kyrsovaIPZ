from tools.base_tool import BaseTool


class SelectionTool(BaseTool):
    """Інструмент виділення області"""

    def __init__(self, model):
        super().__init__(model)
        self.start_x = None
        self.start_y = None

    def on_mouse_down(self, x: int, y: int):
        self.start_x = x
        self.start_y = y
        self.model.selection_box = None

    def on_mouse_drag(self, x: int, y: int):
        if self.start_x is None or self.start_y is None:
            return

        self.model.selection_box = self._normalize_box(
            self.start_x,
            self.start_y,
            x,
            y
        )

    def on_mouse_up(self, x: int, y: int):
        if self.start_x is None or self.start_y is None:
            return

        self.model.selection_box = self._normalize_box(
            self.start_x,
            self.start_y,
            x,
            y
        )

        self.start_x = None
        self.start_y = None

    @staticmethod
    def _normalize_box(x1: int, y1: int, x2: int, y2: int):
        return (
            min(x1, x2),
            min(y1, y2),
            max(x1, x2),
            max(y1, y2)
        )