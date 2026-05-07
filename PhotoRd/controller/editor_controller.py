from model.drawing_model import DrawingModel
from tools.pencil_tool import PencilTool
from tools.shape_tool import ShapeTool
from tools.flood_fill_tool import FloodFillTool
from tools.eraser_tool import EraserTool
from tools.text_tool import TextTool
from tools.selection_tool import SelectionTool
from utils.constants import (
    DEFAULT_CANVAS_WIDTH,
    DEFAULT_CANVAS_HEIGHT,
    DEFAULT_COLOR,
    DEFAULT_BRUSH_SIZE,
    DEFAULT_TEXT_FONT,
    DEFAULT_TEXT_SIZE,
)


class EditorController:
    """Контролер редактора. Зв'язує View, Model та інструменти."""

    def __init__(self):
        self.model = DrawingModel(
            width=DEFAULT_CANVAS_WIDTH,
            height=DEFAULT_CANVAS_HEIGHT
        )

        self.current_color = DEFAULT_COLOR
        self.brush_size = DEFAULT_BRUSH_SIZE

        self.text_font_family = DEFAULT_TEXT_FONT
        self.text_font_size = DEFAULT_TEXT_SIZE
        self.text_bold = False
        self.text_italic = False

        self.current_tool = None
        self._is_action_started = False

    def get_tk_image(self):
        return self.model.get_tk_image()

    def get_layer_names(self):
        return self.model.get_layer_names()

    def get_active_layer_index(self):
        return self.model.active_layer_index

    def get_selection_box(self):
        return self.model.get_selection_box()

    def add_layer(self):
        self.model.add_layer()

    def delete_active_layer(self):
        return self.model.delete_active_layer()

    def set_active_layer(self, index: int):
        return self.model.set_active_layer(index)

    def toggle_active_layer_visibility(self):
        return self.model.toggle_active_layer_visibility()

    def delete_selection(self):
        return self.model.delete_selection()

    def clear_selection(self):
        self.model.clear_selection()

    def copy_selection(self):
        return self.model.copy_selection()

    def cut_selection(self):
        return self.model.cut_selection()

    def paste_clipboard(self):
        return self.model.paste_clipboard()

    def rotate_clipboard(self):
        return self.model.rotate_clipboard()

    def resize_selection_or_clipboard(self, scale: float):
        return self.model.resize_selection_or_clipboard(scale)

    def set_text_font_family(self, font_family: str):
        self.text_font_family = font_family
        self._update_text_tool_options()

    def set_text_font_size(self, font_size: int):
        self.text_font_size = max(8, min(120, int(font_size)))
        self._update_text_tool_options()

    def set_text_bold(self, bold: bool):
        self.text_bold = bold
        self._update_text_tool_options()

    def set_text_italic(self, italic: bool):
        self.text_italic = italic
        self._update_text_tool_options()

    def _update_text_tool_options(self):
        if isinstance(self.current_tool, TextTool):
            self.current_tool.set_text_options(
                self.text_font_family,
                self.text_font_size,
                self.text_bold,
                self.text_italic
            )

    def set_tool(self, tool_name: str):
        if tool_name == "pencil":
            self.current_tool = PencilTool(self.model)

        elif tool_name in ["line", "rect", "ellipse"]:
            shape = "line" if tool_name == "line" else "rect" if tool_name == "rect" else "ellipse"
            self.current_tool = ShapeTool(self.model, shape)

        elif tool_name == "fill":
            self.current_tool = FloodFillTool(self.model)

        elif tool_name == "text":
            self.current_tool = TextTool(
                self.model,
                font_family=self.text_font_family,
                font_size=self.text_font_size,
                bold=self.text_bold,
                italic=self.text_italic
            )

        elif tool_name == "eraser":
            self.current_tool = EraserTool(self.model)

        elif tool_name == "selection":
            self.current_tool = SelectionTool(self.model)

        else:
            self.current_tool = None

        if self.current_tool and not isinstance(self.current_tool, (EraserTool, SelectionTool)):
            self.current_tool.set_color(self.current_color)

        self._update_text_tool_options()

        if self.current_tool:
            self.current_tool.set_brush_size(self.brush_size)

        print(f"Вибрано інструмент: {tool_name}")

    def set_color(self, color: str):
        self.current_color = color

        if self.current_tool and not isinstance(self.current_tool, (EraserTool, SelectionTool)):
            self.current_tool.set_color(color)

    def set_brush_size(self, size: int):
        self.brush_size = max(1, size)

        if self.current_tool:
            self.current_tool.set_brush_size(self.brush_size)

    def undo(self):
        self._is_action_started = False
        return self.model.undo()

    def redo(self):
        self._is_action_started = False
        return self.model.redo()

    def save_image(self, filepath: str):
        self.model.save(filepath)

    def open_image(self, filepath: str):
        self._is_action_started = False
        self.model.load_image(filepath)

    def clear_canvas(self):
        self._is_action_started = False
        self.model.clear()

    def apply_filter(self, filter_name: str):
        self._is_action_started = False
        return self.model.apply_filter(filter_name)

    def apply_filter_preset(self, filters: list[str]):
        self._is_action_started = False
        return self.model.apply_filter_preset(filters)

    def on_mouse_down(self, x: int, y: int):
        if not self.current_tool:
            return

        if isinstance(self.current_tool, SelectionTool):
            self.current_tool.on_mouse_down(x, y)
            return

        if isinstance(self.current_tool, TextTool):
            self.model.begin_action()
            self.current_tool.on_mouse_down(x, y)
            self.model.end_action()
            return

        self.model.begin_action()
        self._is_action_started = True
        self.current_tool.on_mouse_down(x, y)

    def on_mouse_drag(self, x: int, y: int):
        if not self.current_tool:
            return

        self.current_tool.on_mouse_drag(x, y)

    def on_mouse_up(self, x: int, y: int):
        if not self.current_tool:
            return

        self.current_tool.on_mouse_up(x, y)

        if self._is_action_started:
            self.model.end_action()
            self._is_action_started = False