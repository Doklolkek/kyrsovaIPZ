from PIL import Image, ImageDraw, ImageTk, ImageFilter, ImageOps, ImageEnhance

from commands.command_manager import CommandManager
from commands.layer_state_command import LayerStateCommand


class DrawingModel:

    def __init__(self, width: int = 800, height: int = 600):
        self.width = width
        self.height = height

        self.layers = []
        self.active_layer_index = 0
        self.selection_box = None
        self.clipboard_image = None

        self.command_manager = CommandManager()
        self._before_action_state = None

        self._create_initial_layer()
        self._sync_active_layer()

    def _create_initial_layer(self):
        """Створює початковий білий фоновий шар"""
        background = Image.new("RGBA", (self.width, self.height), "white")

        self.layers = [
            {
                "name": "Фон",
                "image": background,
                "visible": True,
            }
        ]

        self.active_layer_index = 0

    def _sync_active_layer(self):
        """Синхронізує self.image та self.draw з активним шаром"""
        self.image = self.layers[self.active_layer_index]["image"]
        self.draw = ImageDraw.Draw(self.image)

    def _copy_layers_state(self):
        """Повертає копію стану всіх шарів"""
        return {
            "active_layer_index": self.active_layer_index,
            "selection_box": self.selection_box,
            "clipboard_image": self.clipboard_image.copy() if self.clipboard_image else None,
            "layers": [
                {
                    "name": layer["name"],
                    "image": layer["image"].copy(),
                    "visible": layer["visible"],
                }
                for layer in self.layers
            ],
        }

    def restore_state(self, state):
        """Відновлює стан усіх шарів"""
        self.active_layer_index = state["active_layer_index"]
        self.selection_box = state.get("selection_box")

        clipboard_image = state.get("clipboard_image")
        self.clipboard_image = clipboard_image.copy() if clipboard_image else None

        self.layers = [
            {
                "name": layer["name"],
                "image": layer["image"].copy(),
                "visible": layer["visible"],
            }
            for layer in state["layers"]
        ]

        if self.active_layer_index >= len(self.layers):
            self.active_layer_index = max(0, len(self.layers) - 1)

        self._sync_active_layer()

    def begin_action(self):
        """Почати дію користувача та зберегти стан до зміни"""
        self._before_action_state = self._copy_layers_state()

    def end_action(self):
        """Завершити дію користувача та створити команду для Undo/Redo"""
        if self._before_action_state is None:
            return

        after_action_state = self._copy_layers_state()

        command = LayerStateCommand(
            self,
            before_state=self._before_action_state,
            after_state=after_action_state
        )

        self.command_manager.add_command(command)
        self._before_action_state = None

    def cancel_action(self):
        """Скасувати незавершену дію без додавання в історію"""
        self._before_action_state = None

    def save_state(self):

        self.begin_action()

    def undo(self):
        """Скасувати останню дію"""
        self.cancel_action()
        return self.command_manager.undo()

    def redo(self):
        """Повторити скасовану дію"""
        self.cancel_action()
        return self.command_manager.redo()

    def get_composited_image(self):
        """Повертає об'єднане зображення всіх видимих шарів"""
        result = Image.new("RGBA", (self.width, self.height), "white")

        for layer in self.layers:
            if layer["visible"]:
                result.alpha_composite(layer["image"])

        return result

    def get_tk_image(self):
        """Повертає зображення для відображення в Tkinter"""
        return ImageTk.PhotoImage(self.get_composited_image().convert("RGB"))

    def add_layer(self):
        """Додати новий прозорий шар"""
        self.begin_action()

        layer_number = len(self.layers) + 1
        new_layer = Image.new("RGBA", (self.width, self.height), (255, 255, 255, 0))

        self.layers.append(
            {
                "name": f"Шар {layer_number}",
                "image": new_layer,
                "visible": True,
            }
        )

        self.active_layer_index = len(self.layers) - 1
        self._sync_active_layer()

        self.end_action()

    def delete_active_layer(self):
        """Видалити активний шар"""
        if len(self.layers) <= 1:
            return False

        self.begin_action()

        self.layers.pop(self.active_layer_index)
        self.active_layer_index = max(0, self.active_layer_index - 1)
        self._sync_active_layer()

        self.end_action()
        return True

    def set_active_layer(self, index: int):
        """Зробити шар активним"""
        if 0 <= index < len(self.layers):
            self.active_layer_index = index
            self._sync_active_layer()
            return True

        return False

    def toggle_active_layer_visibility(self):
        """Показати або приховати активний шар"""
        if self.active_layer_index == 0:
            return False

        self.begin_action()

        layer = self.layers[self.active_layer_index]
        layer["visible"] = not layer["visible"]

        self.end_action()
        return True

    def get_layer_names(self):
        """Повертає список назв шарів для інтерфейсу"""
        names = []

        for index, layer in enumerate(self.layers):
            visibility = "👁" if layer["visible"] else "🚫"
            active = "●" if index == self.active_layer_index else "○"
            names.append(f"{active} {visibility} {layer['name']}")

        return names

    def get_selection_box(self):
        """Повертає поточну область виділення"""
        return self.selection_box

    def clear_selection(self):
        """Очищає рамку виділення"""
        self.selection_box = None

    def delete_selection(self):
        """Видаляє виділену область на активному шарі"""
        if self.selection_box is None:
            return False

        x0, y0, x1, y1 = self.selection_box

        if x1 <= x0 or y1 <= y0:
            return False

        self.begin_action()

        if self.active_layer_index == 0:
            fill_color = (255, 255, 255, 255)
        else:
            fill_color = (255, 255, 255, 0)

        self.draw.rectangle(
            [x0, y0, x1, y1],
            fill=fill_color
        )

        self.selection_box = None
        self._sync_active_layer()
        self.end_action()

        return True

    def copy_selection(self):
        """Копіює виділену область активного шару в буфер"""
        if self.selection_box is None:
            return False

        x0, y0, x1, y1 = self.selection_box

        if x1 <= x0 or y1 <= y0:
            return False

        self.clipboard_image = self.image.crop((x0, y0, x1, y1))
        return True

    def cut_selection(self):
        """Вирізає виділену область активного шару в буфер"""
        if self.selection_box is None:
            return False

        x0, y0, x1, y1 = self.selection_box

        if x1 <= x0 or y1 <= y0:
            return False

        self.begin_action()

        self.clipboard_image = self.image.crop((x0, y0, x1, y1))

        if self.active_layer_index == 0:
            fill_color = (255, 255, 255, 255)
        else:
            fill_color = (255, 255, 255, 0)

        self.draw.rectangle(
            [x0, y0, x1, y1],
            fill=fill_color
        )

        self.selection_box = None
        self._sync_active_layer()
        self.end_action()

        return True

    def paste_clipboard(self):
        """Вставляє зображення з буфера в активний шар"""
        if self.clipboard_image is None:
            return False

        self.begin_action()

        paste_x = 20
        paste_y = 20

        self.image.alpha_composite(
            self.clipboard_image,
            dest=(paste_x, paste_y)
        )

        width, height = self.clipboard_image.size

        self.selection_box = (
            paste_x,
            paste_y,
            paste_x + width,
            paste_y + height
        )

        self._sync_active_layer()
        self.end_action()

        return True

    def rotate_clipboard(self):
        """Повертає виділену область або зображення в буфері на 90 градусів"""
        if self.selection_box is not None:
            x0, y0, x1, y1 = self.selection_box

            if x1 <= x0 or y1 <= y0:
                return False

            self.begin_action()

            selected_image = self.image.crop((x0, y0, x1, y1))
            rotated_image = selected_image.rotate(90, expand=True)

            if self.active_layer_index == 0:
                fill_color = (255, 255, 255, 255)
            else:
                fill_color = (255, 255, 255, 0)

            self.draw.rectangle(
                [x0, y0, x1, y1],
                fill=fill_color
            )

            self.image.alpha_composite(
                rotated_image,
                dest=(x0, y0)
            )

            rotated_width, rotated_height = rotated_image.size

            self.selection_box = (
                x0,
                y0,
                x0 + rotated_width,
                y0 + rotated_height
            )

            self.clipboard_image = rotated_image.copy()

            self._sync_active_layer()
            self.end_action()

            return True

        if self.clipboard_image is not None:
            self.begin_action()

            self.clipboard_image = self.clipboard_image.rotate(
                90,
                expand=True
            )

            self.end_action()
            return True

        return False

    def load_image(self, filepath: str):
        """Завантаження зображення з файлу як нового фонового шару"""
        loaded_image = Image.open(filepath).convert("RGBA")
        loaded_image = loaded_image.resize(
            (self.width, self.height),
            Image.Resampling.LANCZOS
        )

        self.layers = [
            {
                "name": "Фон",
                "image": loaded_image,
                "visible": True,
            }
        ]

        self.active_layer_index = 0
        self.selection_box = None
        self.clipboard_image = None

        self._sync_active_layer()
        self.command_manager.clear()
        self.cancel_action()

    def clear(self):
        """Очищення полотна"""
        self.begin_action()

        self._create_initial_layer()
        self.selection_box = None
        self.clipboard_image = None
        self._sync_active_layer()

        self.end_action()

    def resize_selection_or_clipboard(self, scale: float):
        """Змінює розмір виділеної області або зображення в буфері"""
        if scale <= 0:
            return False

        if self.selection_box is not None:
            x0, y0, x1, y1 = self.selection_box

            if x1 <= x0 or y1 <= y0:
                return False

            self.begin_action()

            selected_image = self.image.crop((x0, y0, x1, y1))

            old_width, old_height = selected_image.size
            new_width = max(1, int(old_width * scale))
            new_height = max(1, int(old_height * scale))

            resized_image = selected_image.resize(
                (new_width, new_height),
                Image.Resampling.LANCZOS
            )

            if self.active_layer_index == 0:
                fill_color = (255, 255, 255, 255)
            else:
                fill_color = (255, 255, 255, 0)

            self.draw.rectangle(
                [x0, y0, x1, y1],
                fill=fill_color
            )

            self.image.alpha_composite(
                resized_image,
                dest=(x0, y0)
            )

            self.selection_box = (
                x0,
                y0,
                x0 + new_width,
                y0 + new_height
            )

            self.clipboard_image = resized_image.copy()

            self._sync_active_layer()
            self.end_action()

            return True

        if self.clipboard_image is not None:
            self.begin_action()

            old_width, old_height = self.clipboard_image.size
            new_width = max(1, int(old_width * scale))
            new_height = max(1, int(old_height * scale))

            self.clipboard_image = self.clipboard_image.resize(
                (new_width, new_height),
                Image.Resampling.LANCZOS
            )

            self.end_action()
            return True

        return False

    def clear(self):
        """Очищення полотна"""
        self.begin_action()

        self._create_initial_layer()
        self.selection_box = None
        self.clipboard_image = None
        self._sync_active_layer()

        self.end_action()

    def _apply_filter_without_history(self, filter_name: str):
        """Застосування одного фільтра без створення окремої Undo/Redo дії"""
        alpha_channel = self.image.getchannel("A")
        current_rgb = self.image.convert("RGB")

        if filter_name == "grayscale":
            filtered_rgb = ImageOps.grayscale(current_rgb).convert("RGB")

        elif filter_name == "invert":
            filtered_rgb = ImageOps.invert(current_rgb)

        elif filter_name == "blur":
            filtered_rgb = current_rgb.filter(ImageFilter.GaussianBlur(radius=2))

        elif filter_name == "sharpen":
            filtered_rgb = current_rgb.filter(ImageFilter.SHARPEN)

        elif filter_name == "contour":
            filtered_rgb = current_rgb.filter(ImageFilter.CONTOUR)

        elif filter_name == "emboss":
            filtered_rgb = current_rgb.filter(ImageFilter.EMBOSS)

        elif filter_name == "brightness_up":
            enhancer = ImageEnhance.Brightness(current_rgb)
            filtered_rgb = enhancer.enhance(1.25)

        elif filter_name == "brightness_down":
            enhancer = ImageEnhance.Brightness(current_rgb)
            filtered_rgb = enhancer.enhance(0.75)

        elif filter_name == "contrast_up":
            enhancer = ImageEnhance.Contrast(current_rgb)
            filtered_rgb = enhancer.enhance(1.35)

        elif filter_name == "contrast_down":
            enhancer = ImageEnhance.Contrast(current_rgb)
            filtered_rgb = enhancer.enhance(0.75)

        else:
            return False

        filtered = filtered_rgb.convert("RGBA")
        filtered.putalpha(alpha_channel)

        self.layers[self.active_layer_index]["image"] = filtered
        self._sync_active_layer()

        return True

    def apply_filter(self, filter_name: str):
        """Застосування одного фільтра до активного шару"""
        self.begin_action()

        applied = self._apply_filter_without_history(filter_name)

        if not applied:
            self.cancel_action()
            return False

        self.end_action()
        return True

    def apply_filter_preset(self, filters: list[str]):
        """Застосування набору фільтрів як однієї Undo/Redo дії"""
        if not filters:
            return False

        self.begin_action()

        applied_any = False

        for filter_name in filters:
            applied = self._apply_filter_without_history(filter_name)

            if applied:
                applied_any = True

        if not applied_any:
            self.cancel_action()
            return False

        self.end_action()
        return True

    def save(self, filepath: str):
        """Збереження об'єднаного зображення у файл у різних форматах"""
        extension = filepath.lower().split(".")[-1]

        image_to_save = self.get_composited_image().convert("RGB")

        if extension in ("jpg", "jpeg"):
            image_to_save.save(filepath, format="JPEG", quality=95)

        elif extension == "png":
            image_to_save.save(filepath, format="PNG")

        elif extension == "bmp":
            image_to_save.save(filepath, format="BMP")

        elif extension in ("tif", "tiff"):
            image_to_save.save(filepath, format="TIFF")

        elif extension == "gif":
            image_to_save.save(filepath, format="GIF")

        else:
            image_to_save.save(filepath)