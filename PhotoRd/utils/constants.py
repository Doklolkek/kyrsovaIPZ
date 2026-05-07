APP_TITLE = "RasterEditor"
APP_GEOMETRY = "1250x900"

DEFAULT_CANVAS_WIDTH = 800
DEFAULT_CANVAS_HEIGHT = 600

DEFAULT_COLOR = "#000000"
DEFAULT_BRUSH_SIZE = 8

UI_BACKGROUND_COLOR = "#f4f6f8"
TOOLBAR_COLOR = "#1f2937"
TOOL_BUTTON_COLOR = "#374151"
TOOL_BUTTON_HOVER_COLOR = "#4b5563"

SIZE_PANEL_COLOR = "#e5e7eb"
FILTERS_PANEL_COLOR = "#d1d5db"
FILTER_BUTTON_COLOR = "#475569"
FILTER_BUTTON_HOVER_COLOR = "#334155"

CANVAS_FRAME_COLOR = "#1f2937"

TOOLS = [
    ("Олівець", "pencil"),
    ("Лінія", "line"),
    ("Прямокутник", "rect"),
    ("Еліпс", "ellipse"),
    ("Заливка", "fill"),
    ("Текст", "text"),
    ("Ластик", "eraser"),
    ("Виділення", "selection"),
]

FILTERS = [
    ("Ч/Б", "grayscale"),
    ("Інверсія", "invert"),
    ("Розмиття", "blur"),
    ("Різкість", "sharpen"),
    ("Контур", "contour"),
    ("Рельєф", "emboss"),
    ("Яскравіше", "brightness_up"),
    ("Темніше", "brightness_down"),
    ("Контраст +", "contrast_up"),
    ("Контраст -", "contrast_down"),
]

SAVE_FILE_TYPES = [
    ("PNG Image", "*.png"),
    ("JPEG Image", "*.jpg"),
    ("JPEG Image", "*.jpeg"),
    ("BMP Image", "*.bmp"),
    ("TIFF Image", "*.tiff"),
    ("GIF Image", "*.gif"),
    ("All Files", "*.*"),
]

OPEN_FILE_TYPES = [
    ("Images", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif *.gif"),
    ("All Files", "*.*"),
]

TEXT_FONT_OPTIONS = [
    "Arial",
    "Times New Roman",
    "Courier New",
    "Calibri",
    "Verdana",
    "DejaVu Sans",
]

DEFAULT_TEXT_FONT = "Arial"
DEFAULT_TEXT_SIZE = 24