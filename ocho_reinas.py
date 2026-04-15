"""
Visualizador del Problema de las 8 Reinas
==========================================
Resuelve el problema mediante backtracking animado.
Cada reina tiene un color único y muestra sus líneas de ataque
(horizontal, vertical, diagonal ascendente y descendente).
"""

import tkinter as tk
from tkinter import ttk

# ─── Constantes de layout ─────────────────────────────────────────────────────
BOARD_SIZE = 8
CELL_SIZE  = 74          # píxeles por casilla
MARGIN     = 44          # margen alrededor del tablero
CANVAS_W   = BOARD_SIZE * CELL_SIZE + 2 * MARGIN
CANVAS_H   = CANVAS_W

# ─── Paleta de colores (una por reina, alto contraste entre sí) ───────────────
QUEEN_COLORS = [
    "#FF4757",   # 1 - Rojo vivo
    "#2ED573",   # 2 - Verde
    "#1E90FF",   # 3 - Azul
    "#FFA502",   # 4 - Naranja
    "#A855F7",   # 5 - Violeta
    "#00D2D3",   # 6 - Cyan
    "#FF6B81",   # 7 - Rosa
    "#ECCC68",   # 8 - Amarillo dorado
]

LIGHT_CELL = "#F0D9B5"
DARK_CELL  = "#B58863"
BG_COLOR   = "#1A1A2E"
PANEL_COLOR = "#16213E"
BAR_COLOR  = "#0F3460"


# ══════════════════════════════════════════════════════════════════════════════
class EightQueensApp:
    """Aplicación principal del visualizador."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Problema de las 8 Reinas  –  Visualizador")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        # Estado interno
        self.queens: list[tuple[int, int]] = []          # reinas colocadas (fila, col)
        self.items:  dict[int, list[int]] = {}           # queen_idx → ids canvas
        self.solving  = False
        self.after_id: str | None = None

        self._build_ui()
        self._draw_board()

    # ──────────────────────────────────────────────────────────────────────────
    # Construcción de la interfaz
    # ──────────────────────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        # Encabezado
        hdr = tk.Frame(self.root, bg=PANEL_COLOR, pady=7)
        hdr.pack(fill=tk.X)
        tk.Label(
            hdr, text="♛  Problema de las 8 Reinas  ♛",
            bg=PANEL_COLOR, fg="#E94560",
            font=("Segoe UI", 15, "bold"),
        ).pack()

        # Fila de controles
        ctrl = tk.Frame(self.root, bg=BG_COLOR, pady=8)
        ctrl.pack(fill=tk.X, padx=18)

        tk.Label(ctrl, text="Casilla inicial:", bg=BG_COLOR, fg="#DDDDDD",
                 font=("Segoe UI", 11)).grid(row=0, column=0, padx=6, sticky="e")

        positions = [f"({r},{c})" for r in range(1, 9) for c in range(1, 9)]
        self.start_var = tk.StringVar(value="(1,1)")
        self.pos_combo = ttk.Combobox(
            ctrl, textvariable=self.start_var,
            values=positions, width=7,
            font=("Segoe UI", 11), state="readonly",
        )
        self.pos_combo.grid(row=0, column=1, padx=6)

        tk.Label(ctrl, text="Velocidad:", bg=BG_COLOR, fg="#DDDDDD",
                 font=("Segoe UI", 11)).grid(row=0, column=2, padx=(18, 4), sticky="e")

        self.speed_var = tk.IntVar(value=5)
        tk.Scale(
            ctrl, from_=1, to=10, orient=tk.HORIZONTAL,
            variable=self.speed_var, length=115,
            bg=BG_COLOR, fg="#DDDDDD",
            troughcolor="#0F3460", highlightthickness=0,
        ).grid(row=0, column=3, padx=4)

        self.start_btn = tk.Button(
            ctrl, text="▶  Iniciar",
            command=self._on_start,
            bg="#27AE60", fg="white",
            font=("Segoe UI", 11, "bold"),
            padx=14, pady=5, relief=tk.FLAT,
            activebackground="#2ECC71", cursor="hand2",
        )
        self.start_btn.grid(row=0, column=4, padx=14)

        self.clear_btn = tk.Button(
            ctrl, text="✕  Borrar",
            command=self._on_clear,
            bg="#C0392B", fg="white",
            font=("Segoe UI", 11, "bold"),
            padx=14, pady=5, relief=tk.FLAT,
            activebackground="#E74C3C", cursor="hand2",
        )
        self.clear_btn.grid(row=0, column=5, padx=4)

        # Barra de estado
        self.status_var = tk.StringVar(
            value="Selecciona la casilla inicial y presiona  ▶ Iniciar.")
        tk.Label(
            self.root, textvariable=self.status_var,
            bg=BAR_COLOR, fg="#E0E0E0",
            font=("Segoe UI", 10), anchor="w",
            pady=5, padx=12,
        ).pack(fill=tk.X)

        # Canvas del tablero
        cf = tk.Frame(self.root, bg="#0D0D1A", pady=8, padx=8)
        cf.pack(padx=8, pady=2)
        self.canvas = tk.Canvas(
            cf, width=CANVAS_W, height=CANVAS_H,
            bg="#0D0D1A", highlightthickness=0,
        )
        self.canvas.pack()

        # Leyenda de colores
        leg = tk.Frame(self.root, bg=BG_COLOR, pady=5)
        leg.pack(fill=tk.X, padx=16)
        tk.Label(leg, text="Colores de reinas: ",
                 bg=BG_COLOR, fg="#AAAAAA",
                 font=("Segoe UI", 9)).pack(side=tk.LEFT)
        for i, color in enumerate(QUEEN_COLORS):
            box = tk.Frame(leg, bg=color, width=16, height=16)
            box.pack(side=tk.LEFT, padx=2)
            tk.Label(leg, text=str(i + 1),
                     bg=BG_COLOR, fg=color,
                     font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(0, 5))

    # ──────────────────────────────────────────────────────────────────────────
    # Dibujo del tablero
    # ──────────────────────────────────────────────────────────────────────────

    def _cell_rect(self, row: int, col: int) -> tuple[int, int, int, int]:
        x1 = MARGIN + col * CELL_SIZE
        y1 = MARGIN + row * CELL_SIZE
        return x1, y1, x1 + CELL_SIZE, y1 + CELL_SIZE

    def _cell_center(self, row: int, col: int) -> tuple[int, int]:
        x1, y1, x2, y2 = self._cell_rect(row, col)
        return (x1 + x2) // 2, (y1 + y2) // 2

    def _draw_board(self) -> None:
        """Dibuja el tablero vacío (casillas + etiquetas + borde)."""
        self.canvas.delete("all")
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                x1, y1, x2, y2 = self._cell_rect(r, c)
                fill = LIGHT_CELL if (r + c) % 2 == 0 else DARK_CELL
                self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=fill, outline="", tags="board")

        # Borde exterior
        self.canvas.create_rectangle(
            MARGIN, MARGIN,
            MARGIN + BOARD_SIZE * CELL_SIZE,
            MARGIN + BOARD_SIZE * CELL_SIZE,
            outline="#8B6914", width=3, tags="board",
        )

        # Etiquetas de filas y columnas
        for i in range(BOARD_SIZE):
            cx = MARGIN + i * CELL_SIZE + CELL_SIZE // 2
            cy = MARGIN + i * CELL_SIZE + CELL_SIZE // 2
            lbl = str(i + 1)
            for x, y in [(cx, MARGIN // 2),
                         (cx, CANVAS_H - MARGIN // 2),
                         (MARGIN // 2, cy),
                         (CANVAS_W - MARGIN // 2, cy)]:
                self.canvas.create_text(
                    x, y, text=lbl,
                    fill="#CCCCCC", font=("Segoe UI", 11, "bold"), tags="board")

    # ──────────────────────────────────────────────────────────────────────────
    # Dibujo de líneas de ataque
    # ──────────────────────────────────────────────────────────────────────────

    def _draw_lines(self, row: int, col: int, color: str) -> list[int]:
        """
        Traza las 4 líneas de ataque de la reina en (row, col) con el color dado.
        Devuelve los ids de los ítems creados en el canvas.
        """
        ids: list[int] = []
        cx, cy = self._cell_center(row, col)
        B = BOARD_SIZE

        board_l = MARGIN
        board_r = MARGIN + B * CELL_SIZE
        board_t = MARGIN
        board_b = MARGIN + B * CELL_SIZE

        opts = dict(fill=color, width=2, dash=(9, 4))

        # Horizontal ──────────────────────────────────────────────────────────
        ids.append(self.canvas.create_line(board_l, cy, board_r, cy, **opts))

        # Vertical ────────────────────────────────────────────────────────────
        ids.append(self.canvas.create_line(cx, board_t, cx, board_b, **opts))

        # Diagonal descendente  ╲  (top-left → bottom-right) ─────────────────
        r, c = row, col
        while r > 0 and c > 0:
            r -= 1; c -= 1
        # Esquina superior-izquierda de la primera celda de la diagonal
        x1 = MARGIN + c * CELL_SIZE
        y1 = MARGIN + r * CELL_SIZE

        r, c = row, col
        while r < B - 1 and c < B - 1:
            r += 1; c += 1
        # Esquina inferior-derecha de la última celda
        x2 = MARGIN + (c + 1) * CELL_SIZE
        y2 = MARGIN + (r + 1) * CELL_SIZE
        ids.append(self.canvas.create_line(x1, y1, x2, y2, **opts))

        # Diagonal ascendente  ╱  (bottom-left → top-right) ──────────────────
        r, c = row, col
        while r < B - 1 and c > 0:
            r += 1; c -= 1
        x1 = MARGIN + c * CELL_SIZE
        y1 = MARGIN + (r + 1) * CELL_SIZE   # borde inferior de la celda

        r, c = row, col
        while r > 0 and c < B - 1:
            r -= 1; c += 1
        x2 = MARGIN + (c + 1) * CELL_SIZE
        y2 = MARGIN + r * CELL_SIZE          # borde superior de la celda
        ids.append(self.canvas.create_line(x1, y1, x2, y2, **opts))

        return ids

    # ──────────────────────────────────────────────────────────────────────────
    # Dibujo de la reina (ícono)
    # ──────────────────────────────────────────────────────────────────────────

    def _draw_queen_icon(self, row: int, col: int, queen_idx: int) -> list[int]:
        color = QUEEN_COLORS[queen_idx % len(QUEEN_COLORS)]
        cx, cy = self._cell_center(row, col)
        r = CELL_SIZE // 2 - 6
        ids: list[int] = []

        # Halo / sombra
        ids.append(self.canvas.create_oval(
            cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3,
            fill="", outline=color, width=2,
        ))
        # Círculo principal
        ids.append(self.canvas.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            fill=color, outline="white", width=2,
        ))
        # Símbolo de corona
        ids.append(self.canvas.create_text(
            cx, cy, text="♛",
            font=("Segoe UI", int(CELL_SIZE * 0.38), "bold"),
            fill="white",
        ))
        # Número de la reina (badge en la esquina superior-derecha)
        br = 10
        bx, by = cx + r - 1, cy - r + 1
        ids.append(self.canvas.create_oval(
            bx - br, by - br, bx + br, by + br,
            fill="#111111", outline="white", width=1,
        ))
        ids.append(self.canvas.create_text(
            bx, by, text=str(queen_idx + 1),
            font=("Segoe UI", 8, "bold"), fill="white",
        ))
        return ids

    # ──────────────────────────────────────────────────────────────────────────
    # Colocar / remover reina en el canvas
    # ──────────────────────────────────────────────────────────────────────────

    def _place_queen(self, row: int, col: int, queen_idx: int) -> None:
        color = QUEEN_COLORS[queen_idx % len(QUEEN_COLORS)]
        line_ids  = self._draw_lines(row, col, color)
        queen_ids = self._draw_queen_icon(row, col, queen_idx)
        self.items[queen_idx] = line_ids + queen_ids

    def _remove_queen(self, queen_idx: int) -> None:
        for item_id in self.items.pop(queen_idx, []):
            self.canvas.delete(item_id)

    # ──────────────────────────────────────────────────────────────────────────
    # Lógica de backtracking
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _is_safe(queens: list[tuple[int, int]], row: int, col: int) -> bool:
        for qr, qc in queens:
            if qr == row or qc == col or abs(qr - row) == abs(qc - col):
                return False
        return True

    def _delay(self) -> int:
        """Retardo en ms según la velocidad seleccionada (1=lento, 10=rápido)."""
        return max(80, 1280 - self.speed_var.get() * 120)

    # ──────────────────────────────────────────────────────────────────────────
    # Paso animado del algoritmo
    # ──────────────────────────────────────────────────────────────────────────

    def _step(
        self,
        queens: list[tuple[int, int]],
        row_order: list[int],
        row_idx: int,
        col_try: int,
    ) -> None:
        """
        Un 'tick' del backtracking animado.

        queens    : reinas ya colocadas (index 0 = reina fija inicial)
        row_order : orden en que se rellenan las filas restantes
        row_idx   : índice actual dentro de row_order
        col_try   : columna que se intenta en row_order[row_idx]
        """
        if not self.solving:
            return

        delay = self._delay()

        # ── Caso base: todas las filas llenadas → SOLUCIÓN ──────────────────
        if row_idx >= len(row_order):
            self.solving = False
            self.status_var.set(
                f"¡Solución encontrada!  Las {BOARD_SIZE} reinas colocadas sin conflictos  ♛")
            self.start_btn.config(state=tk.NORMAL)
            self.pos_combo.config(state="readonly")
            return

        current_row = row_order[row_idx]

        # ── Columnas agotadas → RETROCESO ────────────────────────────────────
        if col_try >= BOARD_SIZE:
            if row_idx == 0:
                # La reina fija bloqueó todas las opciones
                self.solving = False
                self.status_var.set(
                    "No existe solución con esa casilla inicial. "
                    "Prueba otra posición.")
                self.start_btn.config(state=tk.NORMAL)
                self.pos_combo.config(state="readonly")
                return

            # Retirar la última reina colocada (no la fija)
            last_idx = len(queens) - 1        # índice visual de esa reina
            last_row, last_col = queens[-1]

            self.status_var.set(
                f"↩  Retrocediendo — retirando reina {last_idx + 1} "
                f"de ({last_row + 1},{last_col + 1})")
            self._remove_queen(last_idx)
            new_queens = queens[:-1]

            self.after_id = self.root.after(
                delay,
                lambda nq=new_queens, ri=row_idx - 1, nc=last_col + 1:
                    self._step(nq, row_order, ri, nc),
            )
            return

        # ── Intentar colocar reina en (current_row, col_try) ─────────────────
        if self._is_safe(queens, current_row, col_try):
            queen_idx = len(queens)
            self._place_queen(current_row, col_try, queen_idx)
            new_queens = queens + [(current_row, col_try)]

            next_row_label = (str(row_order[row_idx + 1] + 1)
                              if row_idx + 1 < len(row_order) else "—")
            self.status_var.set(
                f"✓  Reina {queen_idx + 1} → ({current_row + 1},{col_try + 1})"
                f"   |   Siguiente fila: {next_row_label}")

            self.after_id = self.root.after(
                delay,
                lambda nq=new_queens, ri=row_idx + 1:
                    self._step(nq, row_order, ri, 0),
            )
        else:
            # Casilla bloqueada: pasar a la siguiente columna sin pausa larga
            fast = max(25, delay // 7)
            if col_try < BOARD_SIZE - 1:
                self.status_var.set(
                    f"✗  ({current_row + 1},{col_try + 1}) bloqueada "
                    f"→ probando columna {col_try + 2}...")
            else:
                self.status_var.set(
                    f"✗  Fila {current_row + 1} sin opciones → retrocediendo...")

            self.after_id = self.root.after(
                fast,
                lambda q=queens, ro=row_order, ri=row_idx, ct=col_try + 1:
                    self._step(q, ro, ri, ct),
            )

    # ──────────────────────────────────────────────────────────────────────────
    # Manejadores de botones
    # ──────────────────────────────────────────────────────────────────────────

    def _on_clear(self) -> None:
        """Limpia el tablero y reinicia el estado."""
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.solving = False
        self.queens  = []
        self.items   = {}
        self._draw_board()
        self.start_btn.config(state=tk.NORMAL)
        self.pos_combo.config(state="readonly")
        self.status_var.set(
            "Tablero limpiado.  Selecciona la casilla inicial y presiona  ▶ Iniciar.")

    def _on_start(self) -> None:
        """Inicia la resolución animada desde la casilla seleccionada."""
        self._on_clear()

        # Parsear casilla inicial (formato "(fila,col)", base-1)
        raw = self.start_var.get().strip("()").split(",")
        sr, sc = int(raw[0]) - 1, int(raw[1]) - 1   # convertir a índice 0

        self.solving = True
        self.start_btn.config(state=tk.DISABLED)
        self.pos_combo.config(state="disabled")

        # Colocar reina fija (reina 1, index 0)
        self._place_queen(sr, sc, 0)
        self.queens = [(sr, sc)]

        # Orden de filas a resolver: todas excepto la fila fija, de 0 a 7
        row_order = [r for r in range(BOARD_SIZE) if r != sr]

        self.status_var.set(
            f"Reina 1 fijada en ({sr + 1},{sc + 1}).  "
            f"Resolviendo las {BOARD_SIZE - 1} filas restantes con backtracking...")

        self.after_id = self.root.after(
            self._delay(),
            lambda: self._step(list(self.queens), row_order, 0, 0),
        )


# ══════════════════════════════════════════════════════════════════════════════
def main() -> None:
    root = tk.Tk()
    app = EightQueensApp(root)   # noqa: F841
    root.mainloop()


if __name__ == "__main__":
    main()
