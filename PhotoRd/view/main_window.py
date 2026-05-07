import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, simpledialog
import customtkinter as ctk

from controller.editor_controller import EditorController
from utils.filter_presets import FilterPresetManager
from utils.constants import (
    APP_TITLE,
    APP_GEOMETRY,
    DEFAULT_CANVAS_WIDTH,
    DEFAULT_CANVAS_HEIGHT,
    DEFAULT_BRUSH_SIZE,
    UI_BACKGROUND_COLOR,
    TOOLBAR_COLOR,
    TOOL_BUTTON_COLOR,
    TOOL_BUTTON_HOVER_COLOR,
    SIZE_PANEL_COLOR,
    FILTERS_PANEL_COLOR,
    FILTER_BUTTON_COLOR,
    FILTER_BUTTON_HOVER_COLOR,
    CANVAS_FRAME_COLOR,
    TOOLS,
    FILTERS,
    SAVE_FILE_TYPES,
    OPEN_FILE_TYPES,
    TEXT_FONT_OPTIONS,
    DEFAULT_TEXT_FONT,
    DEFAULT_TEXT_SIZE,
)


class PhotoRD:
    """Головне вікно редактора. View у MVC."""

    def __init__(self):
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.root = ctk.CTk()
        self.root.title(APP_TITLE)
        self.root.geometry(APP_GEOMETRY)
        self.root.configure(fg_color=UI_BACKGROUND_COLOR)

        self.controller = EditorController()
        self.filter_preset_manager = FilterPresetManager()
        self.selected_filter_preset = None

        self.brush_size = DEFAULT_BRUSH_SIZE
        self.text_font_family = DEFAULT_TEXT_FONT
        self.text_font_size = DEFAULT_TEXT_SIZE
        self.text_bold_var = tk.BooleanVar(value=False)
        self.text_italic_var = tk.BooleanVar(value=False)

        self.size_var = None
        self.size_slider = None
        self.size_label = None

        self.text_font_menu = None
        self.text_size_slider = None
        self.text_size_label = None

        self.filter_preset_menu = None

        self.canvas = None
        self.tk_image = None
        self.canvas_image = None

        self.layer_menu = None
        self.selection_rectangle_id = None

        self.setup_ui()
        self.setup_hotkeys()
        self.refresh_layers_ui()

    def run(self):
        self.root.mainloop()

    def setup_hotkeys(self):
        self.root.bind_all("<Control-z>", self.undo)
        self.root.bind_all("<Control-Z>", self.undo)
        self.root.bind_all("<Control-y>", self.redo)
        self.root.bind_all("<Control-Y>", self.redo)
        self.root.bind_all("<Control-Shift-Z>", self.redo)

    def setup_ui(self):
        toolbar = ctk.CTkFrame(
            self.root,
            height=58,
            corner_radius=0,
            fg_color=TOOLBAR_COLOR
        )
        toolbar.pack(side="top", fill="x")
        toolbar.pack_propagate(False)

        for text, cmd in TOOLS:
            btn = ctk.CTkButton(
                toolbar,
                text=text,
                width=105,
                height=34,
                corner_radius=10,
                fg_color=TOOL_BUTTON_COLOR,
                hover_color=TOOL_BUTTON_HOVER_COLOR,
                text_color="white",
                command=lambda c=cmd: self.set_tool(c)
            )
            btn.pack(side="left", padx=4, pady=12)

        ctk.CTkButton(
            toolbar,
            text="Колір",
            width=85,
            height=34,
            corner_radius=10,
            fg_color="#f97316",
            hover_color="#ea580c",
            text_color="white",
            command=self.choose_color
        ).pack(side="left", padx=10, pady=12)

        ctk.CTkButton(
            toolbar,
            text="↩ Undo",
            width=90,
            height=34,
            corner_radius=10,
            fg_color="#ef4444",
            hover_color="#dc2626",
            text_color="white",
            command=self.undo
        ).pack(side="left", padx=5, pady=12)

        ctk.CTkButton(
            toolbar,
            text="↪ Redo",
            width=90,
            height=34,
            corner_radius=10,
            fg_color="#22c55e",
            hover_color="#16a34a",
            text_color="white",
            command=self.redo
        ).pack(side="left", padx=5, pady=12)

        ctk.CTkButton(
            toolbar,
            text="Очистити",
            width=95,
            height=34,
            corner_radius=10,
            fg_color="#6b7280",
            hover_color="#4b5563",
            text_color="white",
            command=self.clear_canvas
        ).pack(side="right", padx=5, pady=12)

        ctk.CTkButton(
            toolbar,
            text="Зберегти",
            width=95,
            height=34,
            corner_radius=10,
            fg_color="#10b981",
            hover_color="#059669",
            text_color="white",
            command=self.save_image
        ).pack(side="right", padx=5, pady=12)

        ctk.CTkButton(
            toolbar,
            text="Відкрити",
            width=95,
            height=34,
            corner_radius=10,
            fg_color="#3b82f6",
            hover_color="#2563eb",
            text_color="white",
            command=self.open_image
        ).pack(side="right", padx=5, pady=12)

        size_frame = ctk.CTkFrame(
            self.root,
            height=58,
            corner_radius=0,
            fg_color=SIZE_PANEL_COLOR
        )
        size_frame.pack(side="top", fill="x")
        size_frame.pack_propagate(False)

        ctk.CTkLabel(
            size_frame,
            text="Товщина:",
            font=("Arial", 14, "bold"),
            text_color="#111827"
        ).pack(side="left", padx=(16, 10), pady=12)

        self.size_var = tk.IntVar(value=self.brush_size)

        self.size_slider = ctk.CTkSlider(
            size_frame,
            from_=1,
            to=60,
            width=360,
            variable=self.size_var,
            command=self.update_brush_size
        )
        self.size_slider.pack(side="left", padx=5, pady=12)
        self.size_slider.set(self.brush_size)

        self.size_label = ctk.CTkLabel(
            size_frame,
            text=f"{self.brush_size}px",
            width=55,
            font=("Arial", 13),
            text_color="#111827"
        )
        self.size_label.pack(side="left", padx=8, pady=12)

        filters_frame = ctk.CTkFrame(
            self.root,
            height=58,
            corner_radius=0,
            fg_color=FILTERS_PANEL_COLOR
        )
        filters_frame.pack(side="top", fill="x")
        filters_frame.pack_propagate(False)

        ctk.CTkLabel(
            filters_frame,
            text="Фільтри:",
            font=("Arial", 14, "bold"),
            text_color="#111827"
        ).pack(side="left", padx=(16, 10), pady=12)

        for text, filter_name in FILTERS:
            ctk.CTkButton(
                filters_frame,
                text=text,
                width=90,
                height=32,
                corner_radius=10,
                fg_color=FILTER_BUTTON_COLOR,
                hover_color=FILTER_BUTTON_HOVER_COLOR,
                text_color="white",
                command=lambda f=filter_name: self.apply_filter(f)
            ).pack(side="left", padx=4, pady=12)

        workspace = ctk.CTkFrame(
            self.root,
            fg_color=UI_BACKGROUND_COLOR
        )
        workspace.pack(side="top", fill="both", expand=True, pady=20, padx=20)

        left_panel = ctk.CTkFrame(
            workspace,
            width=230,
            fg_color="#e5e7eb",
            corner_radius=16
        )
        left_panel.pack(side="left", fill="y", padx=(0, 16))
        left_panel.pack_propagate(False)

        ctk.CTkLabel(
            left_panel,
            text="Текст",
            font=("Arial", 18, "bold"),
            text_color="#111827"
        ).pack(pady=(16, 8))

        ctk.CTkLabel(
            left_panel,
            text="Шрифт:",
            font=("Arial", 13),
            text_color="#111827"
        ).pack(pady=(4, 2))

        self.text_font_menu = ctk.CTkOptionMenu(
            left_panel,
            values=TEXT_FONT_OPTIONS,
            width=190,
            command=self.change_text_font
        )
        self.text_font_menu.pack(pady=4)
        self.text_font_menu.set(self.text_font_family)

        self.text_size_label = ctk.CTkLabel(
            left_panel,
            text=f"Розмір: {self.text_font_size}px",
            font=("Arial", 13),
            text_color="#111827"
        )
        self.text_size_label.pack(pady=(8, 2))

        self.text_size_slider = ctk.CTkSlider(
            left_panel,
            from_=8,
            to=120,
            width=190,
            command=self.change_text_size
        )
        self.text_size_slider.pack(pady=4)
        self.text_size_slider.set(self.text_font_size)

        ctk.CTkCheckBox(
            left_panel,
            text="Жирний",
            variable=self.text_bold_var,
            command=self.change_text_style
        ).pack(pady=4)

        ctk.CTkCheckBox(
            left_panel,
            text="Курсив",
            variable=self.text_italic_var,
            command=self.change_text_style
        ).pack(pady=4)

        ctk.CTkLabel(
            left_panel,
            text="Пресети фільтрів",
            font=("Arial", 16, "bold"),
            text_color="#111827"
        ).pack(pady=(24, 8))

        preset_names = self.filter_preset_manager.get_preset_names()

        self.filter_preset_menu = ctk.CTkOptionMenu(
            left_panel,
            values=preset_names if preset_names else ["Немає пресетів"],
            width=190,
            command=self.change_filter_preset
        )
        self.filter_preset_menu.pack(pady=4)

        if preset_names:
            self.selected_filter_preset = preset_names[0]
            self.filter_preset_menu.set(self.selected_filter_preset)
        else:
            self.selected_filter_preset = None
            self.filter_preset_menu.set("Немає пресетів")

        ctk.CTkButton(
            left_panel,
            text="Застосувати пресет",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#475569",
            hover_color="#334155",
            text_color="white",
            command=self.apply_filter_preset
        ).pack(pady=6)

        ctk.CTkButton(
            left_panel,
            text="Створити пресет",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#0ea5e9",
            hover_color="#0284c7",
            text_color="white",
            command=self.create_filter_preset
        ).pack(pady=6)

        canvas_frame = ctk.CTkFrame(
            workspace,
            fg_color=CANVAS_FRAME_COLOR,
            corner_radius=16
        )
        canvas_frame.pack(side="left", expand=True, padx=(0, 16))

        self.canvas = tk.Canvas(
            canvas_frame,
            width=DEFAULT_CANVAS_WIDTH,
            height=DEFAULT_CANVAS_HEIGHT,
            bg="white",
            relief="flat",
            bd=0,
            highlightthickness=0
        )
        self.canvas.pack(padx=12, pady=12)

        self.tk_image = self.controller.get_tk_image()
        self.canvas_image = self.canvas.create_image(
            0,
            0,
            anchor="nw",
            image=self.tk_image
        )

        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)

        layers_panel = ctk.CTkFrame(
            workspace,
            width=230,
            fg_color="#e5e7eb",
            corner_radius=16
        )
        layers_panel.pack(side="right", fill="y")
        layers_panel.pack_propagate(False)

        ctk.CTkLabel(
            layers_panel,
            text="Шари",
            font=("Arial", 18, "bold"),
            text_color="#111827"
        ).pack(pady=(16, 8))

        self.layer_menu = ctk.CTkOptionMenu(
            layers_panel,
            values=[],
            width=190,
            command=self.on_layer_selected
        )
        self.layer_menu.pack(pady=8)

        ctk.CTkButton(
            layers_panel,
            text="+ Додати шар",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#3b82f6",
            hover_color="#2563eb",
            text_color="white",
            command=self.add_layer
        ).pack(pady=6)

        ctk.CTkButton(
            layers_panel,
            text="Видалити шар",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#ef4444",
            hover_color="#dc2626",
            text_color="white",
            command=self.delete_layer
        ).pack(pady=6)

        ctk.CTkButton(
            layers_panel,
            text="Показати / сховати",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#64748b",
            hover_color="#475569",
            text_color="white",
            command=self.toggle_layer_visibility
        ).pack(pady=6)

        ctk.CTkLabel(
            layers_panel,
            text="Виділення",
            font=("Arial", 16, "bold"),
            text_color="#111827"
        ).pack(pady=(24, 8))

        ctk.CTkButton(
            layers_panel,
            text="Видалити область",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#f97316",
            hover_color="#ea580c",
            text_color="white",
            command=self.delete_selection
        ).pack(pady=6)

        ctk.CTkButton(
            layers_panel,
            text="Копіювати",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#3b82f6",
            hover_color="#2563eb",
            text_color="white",
            command=self.copy_selection
        ).pack(pady=6)

        ctk.CTkButton(
            layers_panel,
            text="Вирізати",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#ef4444",
            hover_color="#dc2626",
            text_color="white",
            command=self.cut_selection
        ).pack(pady=6)

        ctk.CTkButton(
            layers_panel,
            text="Вставити",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#22c55e",
            hover_color="#16a34a",
            text_color="white",
            command=self.paste_clipboard
        ).pack(pady=6)

        ctk.CTkButton(
            layers_panel,
            text="Повернути 90°",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#8b5cf6",
            hover_color="#7c3aed",
            text_color="white",
            command=self.rotate_clipboard
        ).pack(pady=6)

        ctk.CTkButton(
            layers_panel,
            text="Збільшити ×1.25",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#0ea5e9",
            hover_color="#0284c7",
            text_color="white",
            command=self.resize_selection_up
        ).pack(pady=6)

        ctk.CTkButton(
            layers_panel,
            text="Зменшити ×0.75",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#14b8a6",
            hover_color="#0f766e",
            text_color="white",
            command=self.resize_selection_down
        ).pack(pady=6)

        ctk.CTkButton(
            layers_panel,
            text="Скинути виділення",
            width=190,
            height=34,
            corner_radius=10,
            fg_color="#64748b",
            hover_color="#475569",
            text_color="white",
            command=self.clear_selection
        ).pack(pady=6)

    def refresh_layers_ui(self):
        layer_names = self.controller.get_layer_names()

        if not layer_names:
            return

        self.layer_menu.configure(values=layer_names)

        active_index = self.controller.get_active_layer_index()
        self.layer_menu.set(layer_names[active_index])

    def on_layer_selected(self, selected_name: str):
        layer_names = self.controller.get_layer_names()

        if selected_name in layer_names:
            index = layer_names.index(selected_name)
            self.controller.set_active_layer(index)
            self.refresh_layers_ui()
            self.update_canvas()

    def add_layer(self):
        self.controller.add_layer()
        self.refresh_layers_ui()
        self.update_canvas()

    def delete_layer(self):
        deleted = self.controller.delete_active_layer()

        if not deleted:
            messagebox.showwarning(
                "Шари",
                "Не можна видалити останній шар."
            )

        self.refresh_layers_ui()
        self.update_canvas()

    def toggle_layer_visibility(self):
        changed = self.controller.toggle_active_layer_visibility()

        if not changed:
            messagebox.showwarning(
                "Шари",
                "Фоновий шар не можна приховати."
            )

        self.refresh_layers_ui()
        self.update_canvas()

    def delete_selection(self):
        deleted = self.controller.delete_selection()

        if not deleted:
            messagebox.showwarning(
                "Виділення",
                "Спочатку виділіть область."
            )

        self.update_canvas()

    def copy_selection(self):
        copied = self.controller.copy_selection()

        if not copied:
            messagebox.showwarning(
                "Виділення",
                "Спочатку виділіть область для копіювання."
            )

        self.update_canvas()

    def cut_selection(self):
        cut = self.controller.cut_selection()

        if not cut:
            messagebox.showwarning(
                "Виділення",
                "Спочатку виділіть область для вирізання."
            )

        self.update_canvas()

    def paste_clipboard(self):
        pasted = self.controller.paste_clipboard()

        if not pasted:
            messagebox.showwarning(
                "Буфер",
                "Буфер обміну порожній."
            )

        self.update_canvas()

    def rotate_clipboard(self):
        rotated = self.controller.rotate_clipboard()

        if not rotated:
            messagebox.showwarning(
                "Поворот",
                "Спочатку виділіть область або скопіюйте її в буфер."
            )

        self.update_canvas()

    def resize_selection_up(self):
        resized = self.controller.resize_selection_or_clipboard(1.25)

        if not resized:
            messagebox.showwarning(
                "Масштабування",
                "Спочатку виділіть область або скопіюйте її в буфер."
            )

        self.update_canvas()

    def resize_selection_down(self):
        resized = self.controller.resize_selection_or_clipboard(0.75)

        if not resized:
            messagebox.showwarning(
                "Масштабування",
                "Спочатку виділіть область або скопіюйте її в буфер."
            )

        self.update_canvas()

    def clear_selection(self):
        self.controller.clear_selection()
        self.update_canvas()

    def change_text_font(self, font_family: str):
        self.text_font_family = font_family
        self.controller.set_text_font_family(font_family)

    def change_text_size(self, value):
        self.text_font_size = int(float(value))
        self.text_size_label.configure(text=f"Розмір: {self.text_font_size}px")
        self.controller.set_text_font_size(self.text_font_size)

    def change_text_style(self):
        self.controller.set_text_bold(self.text_bold_var.get())
        self.controller.set_text_italic(self.text_italic_var.get())

    def change_filter_preset(self, preset_name: str):
        self.selected_filter_preset = preset_name

    def refresh_filter_presets_ui(self):
        preset_names = self.filter_preset_manager.get_preset_names()

        if not preset_names:
            self.filter_preset_menu.configure(values=["Немає пресетів"])
            self.filter_preset_menu.set("Немає пресетів")
            self.selected_filter_preset = None
            return

        self.filter_preset_menu.configure(values=preset_names)

        if self.selected_filter_preset not in preset_names:
            self.selected_filter_preset = preset_names[0]

        self.filter_preset_menu.set(self.selected_filter_preset)

    def apply_filter_preset(self):
        if not self.selected_filter_preset:
            messagebox.showwarning(
                "Пресети фільтрів",
                "Немає вибраного пресету."
            )
            return

        filters = self.filter_preset_manager.get_preset_filters(
            self.selected_filter_preset
        )

        if not filters:
            messagebox.showwarning(
                "Пресети фільтрів",
                "Обраний пресет не містить фільтрів."
            )
            return

        applied = self.controller.apply_filter_preset(filters)

        if not applied:
            messagebox.showwarning(
                "Пресети фільтрів",
                "Не вдалося застосувати пресет."
            )

        self.update_canvas()

    def create_filter_preset(self):
        preset_name = simpledialog.askstring(
            "Створити пресет",
            "Введіть назву пресету:"
        )

        if not preset_name:
            return

        available_filters_text = "\n".join(
            f"{display_name}: {filter_code}"
            for display_name, filter_code in FILTERS
        )

        filters_text = simpledialog.askstring(
            "Фільтри пресету",
            "Введіть коди фільтрів через кому.\n\n"
            f"Доступні фільтри:\n{available_filters_text}\n\n"
            "Приклад:\ngrayscale, contrast_up, sharpen"
        )

        if not filters_text:
            return

        filters = [
            item.strip()
            for item in filters_text.split(",")
            if item.strip()
        ]

        valid_filter_codes = [filter_code for _, filter_code in FILTERS]
        invalid_filters = [
            filter_code
            for filter_code in filters
            if filter_code not in valid_filter_codes
        ]

        if invalid_filters:
            messagebox.showerror(
                "Помилка",
                "Невідомі фільтри:\n" + ", ".join(invalid_filters)
            )
            return

        added = self.filter_preset_manager.add_preset(
            preset_name,
            filters
        )

        if not added:
            messagebox.showerror(
                "Помилка",
                "Не вдалося створити пресет."
            )
            return

        self.selected_filter_preset = preset_name
        self.refresh_filter_presets_ui()

        messagebox.showinfo(
            "Пресети фільтрів",
            "Пресет успішно створено."
        )

    def update_brush_size(self, val):
        self.brush_size = int(float(val))
        self.size_label.configure(text=f"{self.brush_size}px")
        self.controller.set_brush_size(self.brush_size)

    def set_tool(self, tool_name: str):
        self.controller.set_tool(tool_name)

    def choose_color(self):
        color = colorchooser.askcolor(title="Оберіть колір")[1]

        if color:
            self.controller.set_color(color)

    def undo(self, event=None):
        if self.controller.undo():
            self.refresh_layers_ui()
            self.update_canvas()

        return "break"

    def redo(self, event=None):
        if self.controller.redo():
            self.refresh_layers_ui()
            self.update_canvas()

        return "break"

    def save_image(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=SAVE_FILE_TYPES
        )

        if filepath:
            try:
                self.controller.save_image(filepath)
                messagebox.showinfo("Збережено", "Зображення збережено успішно!")
            except Exception as error:
                messagebox.showerror(
                    "Помилка",
                    f"Не вдалося зберегти файл:\n{error}"
                )

    def apply_filter(self, filter_name: str):
        self.controller.apply_filter(filter_name)
        self.update_canvas()

    def open_image(self):
        filepath = filedialog.askopenfilename(
            filetypes=OPEN_FILE_TYPES
        )

        if filepath:
            try:
                self.controller.open_image(filepath)
                self.refresh_layers_ui()
                self.update_canvas()
            except Exception as error:
                messagebox.showerror(
                    "Помилка",
                    f"Не вдалося відкрити файл:\n{error}"
                )

    def clear_canvas(self):
        self.controller.clear_canvas()
        self.refresh_layers_ui()
        self.update_canvas()

    def update_canvas(self):
        self.tk_image = self.controller.get_tk_image()
        self.canvas.itemconfig(self.canvas_image, image=self.tk_image)
        self.draw_selection_rectangle()

    def draw_selection_rectangle(self):
        if self.selection_rectangle_id is not None:
            self.canvas.delete(self.selection_rectangle_id)
            self.selection_rectangle_id = None

        selection_box = self.controller.get_selection_box()

        if selection_box is None:
            return

        x0, y0, x1, y1 = selection_box

        if x1 <= x0 or y1 <= y0:
            return

        self.selection_rectangle_id = self.canvas.create_rectangle(
            x0,
            y0,
            x1,
            y1,
            outline="#2563eb",
            width=2,
            dash=(6, 4)
        )

    def on_mouse_down(self, event):
        self.controller.on_mouse_down(event.x, event.y)
        self.update_canvas()

    def on_mouse_drag(self, event):
        self.controller.on_mouse_drag(event.x, event.y)
        self.update_canvas()

    def on_mouse_up(self, event):
        self.controller.on_mouse_up(event.x, event.y)
        self.update_canvas()