import tkinter as tk
import random
import math

# --- Настройки ---
WIDTH, HEIGHT = 900, 600
BG_COLOR = "#0a0f1e"
PANEL_COLOR = "#121a2e"
ACCENT = "#2a6fdb"
ACCENT_LIGHT = "#4d9aff"
TEXT_COLOR = "#c8d8f0"
TARGET_COLOR = "#1e3a6e"
TARGET_HIT = "#4d9aff"
CROSSHAIR_COLOR = "#4d9aff"

GAME_TIME = 30
TARGET_RADIUS = 28
SPAWN_INTERVAL = 650

# ==========================================
# ОКНО С ИГРОЙ
# ==========================================
class GameWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("CS2 Mini — Aim Trainer [ИГРА]")
        self.root.geometry(f"{WIDTH}x{HEIGHT}")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG_COLOR, highlightthickness=0)
        self.canvas.pack()

        self.score = 0
        self.shots = 0
        self.hits = 0
        self.time_left = GAME_TIME
        self.targets = []
        self.running = True
        self.spawn_job = None
        self.timer_job = None

        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Motion>", self.on_motion)
        self.root.bind("<r>", lambda e: self.start_game())
        self.root.bind("<Escape>", lambda e: self.return_to_menu())

        self.draw_grid()
        self.start_game()

    def draw_grid(self):
        step = 50
        for x in range(0, WIDTH, step):
            self.canvas.create_line(x, 0, x, HEIGHT, fill="#0f1628")
        for y in range(0, HEIGHT, step):
            self.canvas.create_line(0, y, WIDTH, y, fill="#0f1628")

    def start_game(self):
        self.stop_game()
        self.canvas.delete("all")
        self.draw_grid()
        self.score = 0
        self.shots = 0
        self.hits = 0
        self.time_left = GAME_TIME
        self.targets = []
        self.running = True
        self.draw_hud()
        self.spawn_target()
        self.tick_timer()

    def draw_hud(self):
        self.canvas.delete("hud")
        self.canvas.create_rectangle(0, 0, WIDTH, 60, fill=PANEL_COLOR, outline=ACCENT, width=2, tags="hud")
        self.score_text = self.canvas.create_text(20, 30, anchor="w", text="СЧЁТ: 0", fill=ACCENT_LIGHT, font=("Consolas", 16, "bold"), tags="hud")
        self.acc_text = self.canvas.create_text(WIDTH // 2, 30, text="ТОЧНОСТЬ: 100%", fill=TEXT_COLOR, font=("Consolas", 13), tags="hud")
        self.timer_text = self.canvas.create_text(WIDTH - 20, 30, anchor="e", text=f"00:{self.time_left:02d}", fill=ACCENT_LIGHT, font=("Consolas", 16, "bold"), tags="hud")

    def update_hud(self):
        acc = 100 if self.shots == 0 else round(self.hits / self.shots * 100)
        self.canvas.itemconfig(self.score_text, text=f"СЧЁТ: {self.score}")
        self.canvas.itemconfig(self.acc_text, text=f"ТОЧНОСТЬ: {acc}%")
        self.canvas.itemconfig(self.timer_text, text=f"00:{self.time_left:02d}")

    def spawn_target(self):
        if not self.running: return
        x = random.randint(TARGET_RADIUS + 20, WIDTH - TARGET_RADIUS - 20)
        y = random.randint(80 + TARGET_RADIUS, HEIGHT - TARGET_RADIUS - 20)

        outer = self.canvas.create_oval(x - TARGET_RADIUS, y - TARGET_RADIUS, x + TARGET_RADIUS, y + TARGET_RADIUS, fill=TARGET_COLOR, outline=ACCENT, width=2)
        inner = self.canvas.create_oval(x - TARGET_RADIUS // 2, y - TARGET_RADIUS // 2, x + TARGET_RADIUS // 2, y + TARGET_RADIUS // 2, fill="#0f1628", outline=ACCENT_LIGHT, width=2)
        center = self.canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=ACCENT_LIGHT, outline="")

        target = {"x": x, "y": y, "r": TARGET_RADIUS, "items": (outer, inner, center)}
        self.targets.append(target)
        self.spawn_job = self.root.after(SPAWN_INTERVAL, self.spawn_target)
        self.root.after(2200, lambda t=target: self.remove_target(t))

    def remove_target(self, target):
        if target not in self.targets: return
        for item in target["items"]:
            self.canvas.delete(item)
        self.targets.remove(target)

    def tick_timer(self):
        if not self.running: return
        if self.time_left <= 0:
            self.end_game()
            return
        self.time_left -= 1
        self.update_hud()
        self.timer_job = self.root.after(1000, self.tick_timer)

    def on_click(self, event):
        if not self.running: return
        self.shots += 1
        x, y = event.x, event.y

        hit_target = None
        for t in self.targets:
            if math.hypot(x - t["x"], y - t["y"]) <= t["r"]:
                hit_target = t
                break

        if hit_target:
            self.hits += 1
            self.canvas.itemconfig(hit_target["items"][0], fill=TARGET_HIT)
            self.canvas.create_text(hit_target["x"], hit_target["y"], text="+10", fill="#ffffff", font=("Consolas", 14, "bold"), tags="fxt")
            self.root.after(120, lambda: self.canvas.delete("fxt"))
            self.score += 10
            self.remove_target(hit_target)
        else:
            self.canvas.create_oval(x - 8, y - 8, x + 8, y + 8, outline="#3a5a9a", width=2, tags="miss")
            self.root.after(150, lambda: self.canvas.delete("miss"))

        self.update_hud()

    def on_motion(self, event):
        self.canvas.delete("crosshair")
        x, y = event.x, event.y
        size = 12
        self.canvas.create_line(x - size, y, x - 4, y, fill=CROSSHAIR_COLOR, width=2, tags="crosshair")
        self.canvas.create_line(x + 4, y, x + size, y, fill=CROSSHAIR_COLOR, width=2, tags="crosshair")
        self.canvas.create_line(x, y - size, x, y - 4, fill=CROSSHAIR_COLOR, width=2, tags="crosshair")
        self.canvas.create_line(x, y + 4, x, y + size, fill=CROSSHAIR_COLOR, width=2, tags="crosshair")
        self.canvas.create_oval(x - 2, y - 2, x + 2, y + 2, fill=CROSSHAIR_COLOR, outline="", tags="crosshair")

    def end_game(self):
        self.running = False
        if self.spawn_job: self.root.after_cancel(self.spawn_job)
        if self.timer_job: self.root.after_cancel(self.timer_job)

        self.canvas.delete("all")
        self.draw_grid()

        acc = 100 if self.shots == 0 else round(self.hits / self.shots * 100)
        rank = self.get_rank(self.score)

        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 140, text="РАУНД ОКОНЧЕН", fill=ACCENT_LIGHT, font=("Consolas", 34, "bold"))
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 70, text=f"СЧЁТ: {self.score}", fill=TEXT_COLOR, font=("Consolas", 22))
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 30, text=f"ПОПАДАНИЙ: {self.hits} / {self.shots}   •   ТОЧНОСТЬ: {acc}%", fill=TEXT_COLOR, font=("Consolas", 14))
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 30, text=f"РАНГ:  {rank}", fill=ACCENT_LIGHT, font=("Consolas", 20, "bold"))

        btn = self.canvas.create_rectangle(WIDTH // 2 - 120, HEIGHT // 2 + 90, WIDTH // 2 + 120, HEIGHT // 2 + 140, fill=PANEL_COLOR, outline=ACCENT, width=2)
        txt = self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 115, text="ЕЩЁ РАЗ (R)", fill=ACCENT_LIGHT, font=("Consolas", 14, "bold"))
        btn_menu = self.canvas.create_rectangle(WIDTH // 2 - 120, HEIGHT // 2 + 160, WIDTH // 2 + 120, HEIGHT // 2 + 210, fill=PANEL_COLOR, outline="#8a4a4a", width=2)
        txt_menu = self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 185, text="В МЕНЮ (Esc)", fill="#e08080", font=("Consolas", 14, "bold"))

        self.canvas.tag_bind(btn, "<Button-1>", lambda e: self.start_game())
        self.canvas.tag_bind(txt, "<Button-1>", lambda e: self.start_game())
        self.canvas.tag_bind(btn_menu, "<Button-1>", lambda e: self.return_to_menu())
        self.canvas.tag_bind(txt_menu, "<Button-1>", lambda e: self.return_to_menu())

    def get_rank(self, score):
        if score >= 200: return "GLOBAL ELITE"
        elif score >= 150: return "SUPREME"
        elif score >= 100: return "DMG"
        elif score >= 60: return "GOLD NOVA"
        elif score >= 30: return "SILVER"
        return "NOVICE"

    def stop_game(self):
        self.running = False
        if self.spawn_job:
            try: self.root.after_cancel(self.spawn_job)
            except: pass
        if self.timer_job:
            try: self.root.after_cancel(self.timer_job)
            except: pass

    def return_to_menu(self):
        self.stop_game()
        self.root.destroy()
        open_main_menu()


# ==========================================
# ГЛАВНОЕ МЕНЮ
# ==========================================
def open_main_menu():
    main_window = tk.Tk()
    main_window.title("CS2 Mini — Меню")
    main_window.geometry(f"{WIDTH}x{HEIGHT}")
    main_window.configure(bg=BG_COLOR)
    main_window.resizable(False, False)

    canvas = tk.Canvas(main_window, width=WIDTH, height=HEIGHT, bg=BG_COLOR, highlightthickness=0)
    canvas.pack()

    step = 50
    for x in range(0, WIDTH, step):
        canvas.create_line(x, 0, x, HEIGHT, fill="#0f1628")
    for y in range(0, HEIGHT, step):
        canvas.create_line(0, y, WIDTH, y, fill="#0f1628")

    canvas.create_text(WIDTH // 2, HEIGHT // 2 - 120, text="CS2  MINI", fill=ACCENT_LIGHT, font=("Consolas", 42, "bold"))
    canvas.create_text(WIDTH // 2, HEIGHT // 2 - 70, text="AIM  TRAINER", fill=TEXT_COLOR, font=("Consolas", 18))
    canvas.create_text(WIDTH // 2, HEIGHT // 2, text="Нажимай по мишеням как можно быстрее", fill=TEXT_COLOR, font=("Consolas", 13))
    canvas.create_text(WIDTH // 2, HEIGHT // 2 + 40, text=f"Время: {GAME_TIME} сек   •   Промах не штрафуется", fill="#6a8ac0", font=("Consolas", 11))

    btn = canvas.create_rectangle(WIDTH // 2 - 110, HEIGHT // 2 + 90, WIDTH // 2 + 110, HEIGHT // 2 + 140, fill=PANEL_COLOR, outline=ACCENT, width=2)
    txt = canvas.create_text(WIDTH // 2, HEIGHT // 2 + 115, text="НАЧАТЬ  (R)", fill=ACCENT_LIGHT, font=("Consolas", 14, "bold"))

    def start_clicked(event=None):
        # ВАЖНО: Сначала создаем НОВОЕ окно, и только потом убиваем старое
        new_game_window = tk.Tk()
        GameWindow(new_game_window)
        
        # Закрываем меню
        main_window.destroy()
        # Запускаем цикл событий для нового окна
        new_game_window.mainloop()

    # Используем lambda чтобы передать event=None
    canvas.tag_bind(btn, "<Button-1>", lambda e: start_clicked())
    canvas.tag_bind(txt, "<Button-1>", lambda e: start_clicked())
    main_window.bind("<r>", lambda e: start_clicked())

    main_window.mainloop()


if __name__ == "__main__":
    open_main_menu()