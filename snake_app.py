from __future__ import annotations

import tkinter as tk

from snake_logic import (
    BOARD_SIZE,
    TICK_MS,
    GameState,
    create_initial_state,
    queue_direction,
    restart_game,
    step_game,
    toggle_pause,
)

CELL_SIZE = 26
PADDING = 2
WINDOW_BG = "#f4f1ea"
PANEL_BG = "#fffdf7"
BORDER = "#1f1f1f"
GRID = "#d8d0c4"
SNAKE = "#2f6b3a"
SNAKE_HEAD = "#1d4725"
FOOD = "#c04a34"
TEXT = "#1e1a16"
MUTED = "#6a6259"


class SnakeApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Snake")
        self.root.configure(bg=WINDOW_BG)
        self.root.resizable(False, False)

        self.state = create_initial_state()
        self.after_id: str | None = None
        self.board_px = BOARD_SIZE * CELL_SIZE

        self.score_var = tk.StringVar(value="0")
        self.status_var = tk.StringVar(value="Running")
        self.pause_var = tk.StringVar(value="Pause")

        self.build_ui()
        self.bind_events()
        self.render()
        self.schedule_tick()

    def build_ui(self) -> None:
        panel = tk.Frame(
            self.root,
            bg=PANEL_BG,
            highlightbackground=BORDER,
            highlightthickness=2,
            padx=20,
            pady=20,
        )
        panel.pack(padx=24, pady=24)

        header = tk.Frame(panel, bg=PANEL_BG)
        header.pack(fill="x")

        heading = tk.Frame(header, bg=PANEL_BG)
        heading.pack(side="left")

        tk.Label(heading, text="Classic Snake", bg=PANEL_BG, fg=MUTED, font=("Trebuchet MS", 10)).pack(anchor="w")
        tk.Label(heading, text="Snake", bg=PANEL_BG, fg=TEXT, font=("Trebuchet MS", 24, "bold")).pack(anchor="w")

        tk.Button(
            header,
            text="Restart",
            command=self.handle_restart,
            bg="#efe5d4",
            fg=TEXT,
            activebackground="#efe5d4",
            activeforeground=TEXT,
            relief="flat",
            highlightbackground=BORDER,
            highlightthickness=2,
            padx=12,
            pady=6,
        ).pack(side="right")

        stats = tk.Frame(panel, bg=PANEL_BG)
        stats.pack(fill="x", pady=(16, 12))
        tk.Label(stats, text="Score:", bg=PANEL_BG, fg=TEXT, font=("Trebuchet MS", 11)).pack(side="left")
        tk.Label(stats, textvariable=self.score_var, bg=PANEL_BG, fg=TEXT, font=("Trebuchet MS", 11, "bold")).pack(
            side="left", padx=(6, 20)
        )
        tk.Label(stats, text="Status:", bg=PANEL_BG, fg=TEXT, font=("Trebuchet MS", 11)).pack(side="left")
        tk.Label(stats, textvariable=self.status_var, bg=PANEL_BG, fg=TEXT, font=("Trebuchet MS", 11, "bold")).pack(
            side="left", padx=(6, 0)
        )

        self.canvas = tk.Canvas(
            panel,
            width=self.board_px + PADDING * 2,
            height=self.board_px + PADDING * 2,
            bg=GRID,
            highlightbackground=BORDER,
            highlightthickness=2,
        )
        self.canvas.pack()

        actions = tk.Frame(panel, bg=PANEL_BG)
        actions.pack(fill="x", pady=(16, 0))

        tk.Button(
            actions,
            textvariable=self.pause_var,
            command=self.handle_pause,
            bg="#f7f1e7",
            fg=TEXT,
            activebackground="#f7f1e7",
            activeforeground=TEXT,
            relief="flat",
            highlightbackground=BORDER,
            highlightthickness=2,
            padx=12,
            pady=6,
        ).pack(side="left")

        tk.Label(
            actions,
            text="Use arrows or WASD. Space pauses.",
            bg=PANEL_BG,
            fg=MUTED,
            font=("Trebuchet MS", 10),
        ).pack(side="right")

    def bind_events(self) -> None:
        bindings = {
            "<Up>": "up",
            "<w>": "up",
            "<W>": "up",
            "<Down>": "down",
            "<s>": "down",
            "<S>": "down",
            "<Left>": "left",
            "<a>": "left",
            "<A>": "left",
            "<Right>": "right",
            "<d>": "right",
            "<D>": "right",
        }

        for key, direction in bindings.items():
            self.root.bind(key, lambda _event, value=direction: self.handle_direction(value))

        self.root.bind("<space>", lambda _event: self.handle_pause())
        self.root.bind("<r>", lambda _event: self.handle_restart())
        self.root.bind("<R>", lambda _event: self.handle_restart())

    def handle_direction(self, direction: str) -> None:
        self.state = queue_direction(self.state, direction)

    def handle_pause(self) -> None:
        self.state = toggle_pause(self.state)
        self.render()
        self.schedule_tick()

    def handle_restart(self) -> None:
        self.state = restart_game(board_size=BOARD_SIZE)
        self.render()
        self.schedule_tick()

    def schedule_tick(self) -> None:
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        if self.state.is_paused or self.state.is_game_over:
            return

        self.after_id = self.root.after(TICK_MS, self.tick)

    def tick(self) -> None:
        self.after_id = None
        self.state = step_game(self.state)
        self.render()
        self.schedule_tick()

    def render(self) -> None:
        self.render_board(self.state)
        self.score_var.set(str(self.state.score))
        self.status_var.set("Game Over" if self.state.is_game_over else "Paused" if self.state.is_paused else "Running")
        self.pause_var.set("Resume" if self.state.is_paused else "Pause")

    def render_board(self, state: GameState) -> None:
        self.canvas.delete("all")

        for y in range(state.board_size):
            for x in range(state.board_size):
                self.draw_cell(x, y, "#f8f5ef")

        for segment in state.snake[1:]:
            self.draw_cell(segment.x, segment.y, SNAKE)

        head = state.snake[0]
        self.draw_cell(head.x, head.y, SNAKE_HEAD)

        if state.food is not None:
            self.draw_cell(state.food.x, state.food.y, FOOD)

        if state.is_game_over:
            self.canvas.create_text(
                (self.board_px + PADDING * 2) / 2,
                (self.board_px + PADDING * 2) / 2,
                text="Game Over\nPress Restart or R",
                fill=TEXT,
                font=("Trebuchet MS", 18, "bold"),
                justify="center",
            )

    def draw_cell(self, x: int, y: int, color: str) -> None:
        left = PADDING + x * CELL_SIZE
        top = PADDING + y * CELL_SIZE
        right = left + CELL_SIZE - 2
        bottom = top + CELL_SIZE - 2
        self.canvas.create_rectangle(left, top, right, bottom, fill=color, outline=color)

    def run(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    SnakeApp().run()
