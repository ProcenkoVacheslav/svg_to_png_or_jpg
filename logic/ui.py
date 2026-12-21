import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import ImageTk
from logic.converter import SVGConverterEngine

SAMPLE_SVG = """<svg width="200" height="200" xmlns="http://w3.org">
  <circle cx="100" cy="100" r="80" fill="#ff5555" fill-opacity="0.8" />
  <rect x="60" y="60" width="80" height="80" fill="#50fa7b" />
</svg>"""


class SVGConvertererApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("SVG to PNG/JPG converter")
        self.geometry("1100x800")
        self.configure(bg="#1e1e1e")

        self.mode = "NORMAL"
        self.current_pil_image = None
        self.preview_tk_image = None
        self.focus_index = 0

        self.width_var = tk.StringVar(value="512")
        self.height_var = tk.StringVar(value="512")
        self.format_var = tk.StringVar(value="PNG")

        self._setup_ui()
        self._setup_vim_bindings()
        self._update_focus_visuals()

        self.svg_input.insert("1.0", SAMPLE_SVG)
        self.render_preview()

        self.focus_force()
        self.focus_set()

    def _setup_ui(self):
        self.grid_rowconfigure(0, weight=1, uniform="group1")
        self.grid_rowconfigure(1, weight=1, uniform="group1")
        self.grid_columnconfigure(0, weight=1, uniform="group2")
        self.grid_columnconfigure(1, weight=1, uniform="group2")

        self.ctrl_frame = tk.LabelFrame(
            self,
            text=" [1] Настройки ",
            bg="#252526",
            fg="#cccccc",
            font=("Consolas", 11, "bold"),
            bd=2,
        )
        self.ctrl_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        tk.Label(
            self.ctrl_frame,
            text="Ширина (px):",
            bg="#252526",
            fg="#ffffff",
            font=("Consolas", 10),
        ).pack(anchor="w", padx=15, pady=(8, 2))
        self.width_entry = tk.Entry(
            self.ctrl_frame,
            textvariable=self.width_var,
            bg="#3c3c3c",
            fg="#ffffff",
            insertbackground="white",
            font=("Consolas", 11),
            disabledbackground="#2d2d2d",
            disabledforeground="#cccccc",
        )
        self.width_entry.pack(fill="x", padx=15, pady=2)

        tk.Label(
            self.ctrl_frame,
            text="Высота (px):",
            bg="#252526",
            fg="#ffffff",
            font=("Consolas", 10),
        ).pack(anchor="w", padx=15, pady=(6, 2))
        self.height_entry = tk.Entry(
            self.ctrl_frame,
            textvariable=self.height_var,
            bg="#3c3c3c",
            fg="#ffffff",
            insertbackground="white",
            font=("Consolas", 11),
            disabledbackground="#2d2d2d",
            disabledforeground="#cccccc",
        )
        self.height_entry.pack(fill="x", padx=15, pady=2)

        tk.Label(
            self.ctrl_frame,
            text="Режим (Space/Enter для смены):",
            bg="#252526",
            fg="#ffffff",
            font=("Consolas", 10),
        ).pack(anchor="w", padx=15, pady=(8, 2))
        self.format_btn = tk.Button(
            self.ctrl_frame,
            textvariable=self.format_var,
            command=self.toggle_format,
            bg="#0e639c",
            fg="#ffffff",
            font=("Consolas", 11, "bold"),
            relief="flat",
        )
        self.format_btn.pack(fill="x", padx=15, pady=4)

        help_text = (
            "VIM УПРАВЛЕНИЕ:\n"
            "j / k  - следующий / предыдущий элемент\n"
            "i      - режим редактирования (INSERT)\n"
            "Esc    - выход в NORMAL режим\n"
            "Space  - нажать кнопку / сменить формат\n"
            "r      - обновить превью | s - сохранить"
        )
        tk.Label(
            self.ctrl_frame,
            text=help_text,
            justify="left",
            bg="#252526",
            fg="#888888",
            font=("Consolas", 9),
        ).pack(side="bottom", anchor="w", padx=15, pady=10)

        self.preview_frame = tk.LabelFrame(
            self,
            text=" [2] Предпросмотр (шахматка = прозрачность) ",
            bg="#252526",
            fg="#cccccc",
            font=("Consolas", 11, "bold"),
            bd=2,
        )
        self.preview_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        self.preview_canvas = tk.Canvas(
            self.preview_frame, bg="#1e1e1e", highlightthickness=0
        )
        self.preview_canvas.pack(fill="both", expand=True, padx=5, pady=5)
        self.preview_canvas.bind("<Configure>", lambda e: self.render_preview())

        self.input_frame = tk.LabelFrame(
            self,
            text=" [3] SVG Код ",
            bg="#252526",
            fg="#cccccc",
            font=("Consolas", 11, "bold"),
            bd=2,
        )
        self.input_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.scrollbar = tk.Scrollbar(self.input_frame)
        self.scrollbar.pack(side="right", fill="y")

        self.svg_input = tk.Text(
            self.input_frame,
            yscrollcommand=self.scrollbar.set,
            bg="#1e1e1e",
            fg="#d4d4d4",
            insertbackground="white",
            font=("Consolas", 10),
            undo=True,
            wrap="none",
        )
        self.svg_input.pack(side="left", fill="both", expand=True)
        self.scrollbar.config(command=self.svg_input.yview)

        self.export_frame = tk.LabelFrame(
            self,
            text=" [4] Экспорт ",
            bg="#252526",
            fg="#cccccc",
            font=("Consolas", 11, "bold"),
            bd=2,
        )
        self.export_frame.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)

        self.download_btn = tk.Button(
            self.export_frame,
            text="СКАЧАТЬ ИЗОБРАЖЕНИЕ\n[Нажмите Space / Enter или 's']",
            command=self.save_image,
            bg="#2ea043",
            fg="#ffffff",
            font=("Consolas", 13, "bold"),
            relief="flat",
            cursor="hand2",
        )
        self.download_btn.pack(expand=True, fill="both", padx=30, pady=40)

        self.status_bar = tk.Label(
            self,
            text="-- NORMAL --",
            bg="#007acc",
            fg="#ffffff",
            anchor="w",
            font=("Consolas", 10, "bold"),
            padx=10,
        )
        self.status_bar.grid(row=2, column=0, columnspan=2, sticky="ew")

        self.focusable_widgets = [
            self.width_entry,
            self.height_entry,
            self.format_btn,
            self.svg_input,
            self.download_btn,
        ]

    def _set_widgets_editable(self, editable: bool):
        state = "normal" if editable else "disabled"
        self.width_entry.config(state=state)
        self.height_entry.config(state=state)
        self.svg_input.config(state=state)

    def _setup_vim_bindings(self):
        self.bind_all("<Escape>", self._on_escape)
        self.bind_all("<Key>", self._on_key_press)
        self._set_widgets_editable(False)

    def _on_escape(self, event=None):
        self.mode = "NORMAL"
        self._set_widgets_editable(False)
        self.focus_set()
        self._update_status_bar()
        self._update_focus_visuals()
        self.render_preview()
        return "break"

    def _enter_insert_mode(self, target):
        self.mode = "INSERT"
        self._set_widgets_editable(True)
        target.focus_force()
        self._update_status_bar()
        self._update_focus_visuals()

    def _on_key_press(self, event):
        if self.mode == "INSERT":
            if event.widget == self.svg_input:
                self.after(150, self.render_preview)
            return

        kc = event.keycode
        key = event.keysym

        if key in ("j", "Down") or kc == 44:
            self.focus_index = (self.focus_index + 1) % len(self.focusable_widgets)
            self._update_focus_visuals()
            return "break"
        elif key in ("k", "Up") or kc == 45:
            self.focus_index = (self.focus_index - 1) % len(self.focusable_widgets)
            self._update_focus_visuals()
            return "break"
        elif key == "1":
            self.focus_index = 0
            self._update_focus_visuals()
            return "break"
        elif key == "3":
            self.focus_index = 3
            self._update_focus_visuals()
            return "break"
        elif key == "4":
            self.focus_index = 4
            self._update_focus_visuals()
            return "break"
        elif key in ("i", "a") or kc in (31, 38):
            target = self.focusable_widgets[self.focus_index]
            if isinstance(target, (tk.Entry, tk.Text)):
                self._enter_insert_mode(target)
            return "break"
        elif key in ("space", "Return") or kc in (65, 36):
            target = self.focusable_widgets[self.focus_index]
            if isinstance(target, tk.Button):
                target.invoke()
            elif isinstance(target, (tk.Entry, tk.Text)):
                self._enter_insert_mode(target)
            return "break"
        elif (key == "d" or kc == 40) and (event.state & 0x4):
            self.svg_input.yview_scroll(5, "units")
            return "break"
        elif (key == "u" or kc == 30) and (event.state & 0x4):
            self.svg_input.yview_scroll(-5, "units")
            return "break"
        elif key == "r" or kc == 27:
            self.render_preview()
            return "break"
        elif key == "s" or kc == 39:
            self.save_image()
            return "break"

    def _update_status_bar(self):
        if self.mode == "NORMAL":
            self.status_bar.config(
                text="-- NORMAL --  (j/k: навигация | i: ввод | Space: действие | r: рендер | s: сохранить)",
                bg="#007acc",
            )
        else:
            self.status_bar.config(
                text="-- INSERT --  (Esc: вернуться в NORMAL режим)", bg="#d97706"
            )

    def _update_focus_visuals(self):
        for idx, widget in enumerate(self.focusable_widgets):
            if idx == self.focus_index:
                color = "#ff9800" if self.mode == "INSERT" else "#00aaff"
                widget.config(
                    highlightthickness=3,
                    highlightbackground=color,
                    highlightcolor=color,
                )
            else:
                widget.config(highlightthickness=1, highlightbackground="#3c3c3c")

    def toggle_format(self):
        new_fmt = "JPG" if self.format_var.get() == "PNG" else "PNG"
        self.format_var.set(new_fmt)
        btn_color = "#0e639c" if new_fmt == "PNG" else "#8a4b08"
        self.format_btn.config(bg=btn_color)
        self.render_preview()

    def render_preview(self, manual=False):
        svg_code = self.svg_input.get("1.0", "end-1c").strip()
        if not svg_code:
            return

        try:
            w = int(self.width_var.get())
            h = int(self.height_var.get())
            if w <= 0 or h <= 0:
                raise ValueError
        except ValueError:
            self.status_bar.config(
                text="Ошибка: ширина и высота должны быть числами > 0", bg="#d32f2f"
            )
            return

        try:
            self.current_pil_image = SVGConverterEngine.svg_to_rgba(svg_code, w, h)

            self.preview_canvas.update_idletasks()
            canvas_w = max(self.preview_canvas.winfo_width(), 100)
            canvas_h = max(self.preview_canvas.winfo_height(), 100)
            max_size = (canvas_w - 20, canvas_h - 20)

            composite = SVGConverterEngine.make_preview(
                self.current_pil_image, max_size, self.format_var.get()
            )

            self.preview_tk_image = ImageTk.PhotoImage(composite)
            self.preview_canvas.delete("all")
            self.preview_canvas.create_image(
                canvas_w // 2,
                canvas_h // 2,
                image=self.preview_tk_image,
                anchor="center",
            )
            if manual and self.mode == "NORMAL":
                self.status_bar.config(
                    text="-- NORMAL --  (Превью обновлено)", bg="#007acc"
                )
        except Exception as e:
            self.preview_canvas.delete("all")
            canvas_w = max(self.preview_canvas.winfo_width(), 200)
            canvas_h = max(self.preview_canvas.winfo_height(), 200)
            self.preview_canvas.create_text(
                canvas_w // 2,
                canvas_h // 2,
                text=f"Ошибка SVG:\n{str(e)}",
                fill="#ff5555",
                font=("Consolas", 10),
                width=canvas_w - 30,
            )

    def save_image(self):
        if not self.current_pil_image:
            messagebox.showwarning("Внимание", "Нет изображения для сохранения.")
            return

        fmt = self.format_var.get()
        ext = ".png" if fmt == "PNG" else ".jpg"

        file_path = filedialog.asksaveasfilename(
            defaultextension=ext,
            filetypes=[(f"{fmt} files", f"{ext}"), ("All files", ".*")],
            title="Сохранить изображение",
        )

        if not file_path:
            return

        try:
            SVGConverterEngine.save(self.current_pil_image, file_path, fmt)
            self.status_bar.config(text=f"Сохранено: {file_path}", bg="#2ea043")
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", str(e))
