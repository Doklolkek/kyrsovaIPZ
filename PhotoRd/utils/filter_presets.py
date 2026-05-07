import json
from pathlib import Path


PRESETS_FILE = Path("filter_presets.json")


DEFAULT_PRESETS = {
    "Старе фото": ["grayscale", "contrast_down", "brightness_up"],
    "Драматичний": ["contrast_up", "sharpen"],
    "М'яке розмиття": ["blur", "brightness_up"],
    "Комікс": ["contour", "contrast_up"],
    "Чорно-білий контраст": ["grayscale", "contrast_up"],
    "Рельєфний контур": ["emboss", "contrast_up"],
}


class FilterPresetManager:
    """Менеджер пресетів фільтрів"""

    def __init__(self, presets_file: Path = PRESETS_FILE):
        self.presets_file = presets_file
        self.presets = self.load_presets()

    def load_presets(self):
        """Завантажує пресети з JSON-файлу"""
        if not self.presets_file.exists():
            self.save_presets(DEFAULT_PRESETS)
            return DEFAULT_PRESETS.copy()

        try:
            with open(self.presets_file, "r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, dict):
                return DEFAULT_PRESETS.copy()

            return data

        except (json.JSONDecodeError, OSError):
            return DEFAULT_PRESETS.copy()

    def save_presets(self, presets=None):
        """Зберігає пресети у JSON-файл"""
        data_to_save = presets if presets is not None else self.presets

        with open(self.presets_file, "w", encoding="utf-8") as file:
            json.dump(data_to_save, file, ensure_ascii=False, indent=4)

    def get_preset_names(self):
        """Повертає список назв пресетів"""
        return list(self.presets.keys())

    def get_preset_filters(self, preset_name: str):
        """Повертає список фільтрів для пресету"""
        return self.presets.get(preset_name, [])

    def add_preset(self, preset_name: str, filters: list[str]):
        """Додає новий пресет"""
        if not preset_name or not filters:
            return False

        self.presets[preset_name] = filters
        self.save_presets()
        return True