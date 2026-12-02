# ============================================================
#  DISK SCHEDULING SIMULATOR  -  Topic 4
#  Algorithms: FCFS, SSTF, SCAN (Elevator)  +  Compare All
#  Python + Tkinter GUI   (redesigned UI)
#  - 2 switchable visual themes
#  - 2 chart views: Gantt Chart  OR  Movement Diagram
# ============================================================
import tkinter as tk
from tkinter import ttk, messagebox

# ------------------------------------------------------------
# 1) ALGORITHM LOGIC  (real computation - nothing hard-coded)
# ------------------------------------------------------------
def fcfs(head, requests):
    """Serve requests in the exact order they arrive."""
    return [head] + list(requests)

def sstf(head, requests):
    """Always jump to the closest pending request."""
    seq, pending, cur = [head], list(requests), head
    while pending:
        nearest = min(pending, key=lambda c: abs(c - cur))
        seq.append(nearest)
        pending.remove(nearest)
        cur = nearest
    return seq

def scan(head, requests, dmin, dmax, direction):
    """Elevator: move to the boundary in one direction, then reverse."""
    seq = [head]
    left  = sorted(r for r in requests if r < head)
    right = sorted(r for r in requests if r >= head)
    if direction == "up":                 # toward the maximum cylinder
        seq += right
        if not right or right[-1] != dmax:
            seq.append(dmax)              # reach boundary before reversing
        seq += list(reversed(left))
    else:                                 # "down" -> toward the minimum cylinder
        seq += list(reversed(left))
        if not left or left[0] != dmin:
            seq.append(dmin)              # reach boundary before reversing
        seq += right
    return seq

def clean(seq):
    """Drop consecutive duplicates so a step never shows 0 movement."""
    out = [seq[0]]
    for v in seq[1:]:
        if v != out[-1]:
            out.append(v)
    return out

def build_steps(seq):
    """Return [(step, from_cyl, to_cyl, movement), ...] and total head movement."""
    steps, total = [], 0
    for i in range(len(seq) - 1):
        move = abs(seq[i + 1] - seq[i])
        total += move
        steps.append((i + 1, seq[i], seq[i + 1], move))
    return steps, total

def run_algo(name, head, reqs, dmin, dmax, direction):
    if name == "FCFS": seq = fcfs(head, reqs)
    elif name == "SSTF": seq = sstf(head, reqs)
    else: seq = scan(head, reqs, dmin, dmax, direction)
    seq = clean(seq)
    steps, total = build_steps(seq)
    return seq, steps, total

# ------------------------------------------------------------
# 2) TWO VISUAL FORMATS / THEMES   (refreshed palettes)
# ------------------------------------------------------------
THEMES = {
    "1 - Midnight (Dark)": {
        "bg": "#0b1020", "bg2": "#0e1428", "card": "#141b33", "card2": "#1a2340",
        "ink": "#eaf0ff", "sub": "#8b96b8", "muted": "#5b6690",
        "accent": "#6ea8fe", "accent2": "#9b8cff",
        "line": "#6ea8fe", "node": "#9b8cff", "head": "#fbbf24",
        "boundary": "#2b3566", "dot": "#9b8cff", "good": "#36d399",
        "row_a": "#141b33", "row_b": "#192143",
        "grid": "#26304f", "field": "#0d1428", "field_bd": "#2b3566",
        "font": "Segoe UI", "mono": "Consolas",
    },
    "2 - Daylight (Light)": {
        "bg": "#eef1f8", "bg2": "#e4e9f5", "card": "#ffffff", "card2": "#f5f7fe",
        "ink": "#121a33", "sub": "#4a557a", "muted": "#8b93b0",
        "accent": "#3b6fe0", "accent2": "#7c5cff",
        "line": "#3b6fe0", "node": "#7c5cff", "head": "#e0820a",
        "boundary": "#c3cdeb", "dot": "#7c5cff", "good": "#10b981",
        "row_a": "#ffffff", "row_b": "#f3f6fe",
        "grid": "#d9e0f2", "field": "#f5f7fe", "field_bd": "#cdd6ee",
        "font": "Segoe UI", "mono": "Consolas",
    },
}

# ------------------------------------------------------------
# 3) THE APPLICATION
# ------------------------------------------------------------
class App(tk.Tk):
    SEG_COLORS = ["#60a5fa", "#34d399", "#fbbf24", "#fb7185", "#a78bfa",
                  "#22d3ee", "#f472b6", "#2dd4bf", "#f97316", "#818cf8"]

    def __init__(self):
        super().__init__()
        self.title("SeekWise")
        self.geometry("1140x760")
        self.minsize(980, 680)
        self.theme_name = list(THEMES)[0]
        self.T = THEMES[self.theme_name]
        self.last = None            # cache of last run for re-drawing
        self._resize_job = None
        self._build()
        self._apply_theme()
        self.bind("<Configure>", self._on_resize)

    # ---- small helper: a flat "card" frame with soft padding ----
    def _card(self, parent):
        outer = tk.Frame(parent, bg=self.T["field_bd"])   # 1px faux-border
        inner = tk.Frame(outer, bg=self.T["card"])
        inner.pack(fill="both", expand=True, padx=1, pady=1)
        return outer, inner

    # ---- layout ----
    def _build(self):
        # ---------- HEADER ----------
        self.topbar = tk.Frame(self)
        self.topbar.pack(fill="x", padx=22, pady=(18, 6))

        self.badge = tk.Canvas(self.topbar, width=46, height=46,
                               highlightthickness=0, bd=0)
        self.badge.pack(side="left", padx=(0, 14))

        self.htext = tk.Frame(self.topbar)
        self.htext.pack(side="left")
        self.header = tk.Label(self.htext, text="SeekWise",
                       font=("Segoe UI", 19, "bold"), anchor="w")
        self.header.pack(anchor="w")
        self.sub = tk.Label(self.htext, text="FCFS  ·  SSTF  ·  SCAN (Elevator)  ·  Compare All",
                    anchor="w")
        self.sub.pack(anchor="w")

        # theme selector on the right
        self.theme_box = tk.Frame(self.topbar)
        self.theme_box.pack(side="right")
        self.theme_lab = tk.Label(self.theme_box, text="THEME")
        self.theme_lab.pack(side="left", padx=(0, 8))
        self.theme_var = tk.StringVar(value=self.theme_name)
        self.theme_cb = ttk.Combobox(self.theme_box, textvariable=self.theme_var,
                                     values=list(THEMES), width=20, state="readonly",
                                     font=(self.T["font"], 10))
        self.theme_cb.pack(side="left", ipady=3)
        self.theme_var.trace_add("write", lambda *_: self._apply_theme())

        # ---------- MAIN GRID: left controls + right results ----------
        self.body = tk.Frame(self)
        self.body.pack(fill="both", expand=True, padx=22, pady=12)
        self.body.columnconfigure(0, minsize=320)
        self.body.columnconfigure(1, weight=1)
        self.body.rowconfigure(0, weight=1)

        # ============ LEFT : CONTROL CARD ============
        self.ctrl_outer, self.ctrl = self._card(self.body)
        self.ctrl_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        self.ctrl_pad = tk.Frame(self.ctrl)
        self.ctrl_pad.pack(fill="both", expand=True, padx=20, pady=20)

        self.algo = tk.StringVar(value="FCFS")
        self.direction = tk.StringVar(value="up")
        self.view = tk.StringVar(value="Movement Diagram")

        # --- algorithm pills ---
        self._label(self.ctrl_pad, "ALGORITHM").pack(anchor="w", pady=(0, 8))
        self.algo_wrap = tk.Frame(self.ctrl_pad)
        self.algo_wrap.pack(fill="x", pady=(0, 16))
        self.algo_btns = {}
        algo_list = [("FCFS", "FCFS"), ("SSTF", "SSTF"),
                     ("SCAN", "SCAN"), ("Compare All", "Compare All")]
        for i, (txt, val) in enumerate(algo_list):
            b = tk.Button(self.algo_wrap, text=txt, cursor="hand2",
                          font=(self.T["font"], 10, "bold"), relief="flat", bd=0,
                          command=lambda v=val: self._pick_algo(v))
            b.grid(row=i // 2, column=i % 2, sticky="ew", padx=4, pady=4, ipady=8)
            self.algo_btns[val] = b
        self.algo_wrap.columnconfigure(0, weight=1)
        self.algo_wrap.columnconfigure(1, weight=1)

        # --- SCAN direction ---
        self.dir_lab = self._label(self.ctrl_pad, "SCAN DIRECTION")
        self.dir_lab.pack(anchor="w", pady=(0, 8))
        self.dir_wrap = tk.Frame(self.ctrl_pad)
        self.dir_wrap.pack(fill="x", pady=(0, 16))
        self.dir_btns = {}
        for i, (txt, val) in enumerate([("▲  Toward Max", "up"), ("▼  Toward Min", "down")]):
            b = tk.Button(self.dir_wrap, text=txt, cursor="hand2",
                          font=(self.T["font"], 9, "bold"), relief="flat", bd=0,
                          command=lambda v=val: self._pick_dir(v))
            b.grid(row=0, column=i, sticky="ew", padx=4, ipady=7)
            self.dir_btns[val] = b
        self.dir_wrap.columnconfigure(0, weight=1)
        self.dir_wrap.columnconfigure(1, weight=1)

        # --- parameter fields ---
        self._label(self.ctrl_pad, "PARAMETERS").pack(anchor="w", pady=(2, 8))
        self.fields = {}
        self._field(self.ctrl_pad, "Initial Head Position", "head", "53")
        self._field(self.ctrl_pad, "Request Queue  (comma-separated)", "reqs",
                    "98, 183, 37, 122, 14, 124, 65, 67")
        twins = tk.Frame(self.ctrl_pad)
        twins.pack(fill="x")
        self._field(twins, "Disk Min", "dmin", "0", side="left")
        self._field(twins, "Disk Max", "dmax", "199", side="left", padx=(12, 0))

        # --- view selector ---
        self._label(self.ctrl_pad, "CHART VIEW").pack(anchor="w", pady=(8, 8))
        self.view_wrap = tk.Frame(self.ctrl_pad)
        self.view_wrap.pack(fill="x", pady=(0, 18))
        self.view_btns = {}
        for i, txt in enumerate(["Movement Diagram", "Gantt Chart"]):
            b = tk.Button(self.view_wrap, text=txt, cursor="hand2",
                          font=(self.T["font"], 9, "bold"), relief="flat", bd=0,
                          command=lambda v=txt: self._pick_view(v))
            b.grid(row=0, column=i, sticky="ew", padx=4, ipady=7)
            self.view_btns[txt] = b
        self.view_wrap.columnconfigure(0, weight=1)
        self.view_wrap.columnconfigure(1, weight=1)

        # --- action buttons ---
        self.actions = tk.Frame(self.ctrl_pad)
        self.actions.pack(fill="x", side="bottom")
        self.run_btn = tk.Button(self.actions, text="▶   Run Simulation",
                                 font=(self.T["font"], 11, "bold"), relief="flat",
                                 bd=0, cursor="hand2", command=self.run)
        self.run_btn.pack(fill="x", ipady=11)
        self.clear_btn = tk.Button(self.actions, text="Reset",
                                   font=(self.T["font"], 10, "bold"), relief="flat",
                                   bd=0, cursor="hand2", command=self.clear)
        self.clear_btn.pack(fill="x", ipady=9, pady=(10, 0))

        # ============ RIGHT : RESULTS ============
        self.right = tk.Frame(self.body)
        self.right.grid(row=0, column=1, sticky="nsew")
        self.right.columnconfigure(0, weight=1)
        self.right.rowconfigure(2, weight=1)

        # stat cards row
        self.stat_row = tk.Frame(self.right)
        self.stat_row.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        for i in range(3):
            self.stat_row.columnconfigure(i, weight=1)
        self.stat_cards = []
        self.stat_vals = []
        self.stat_keys = []
        titles = [("TOTAL HEAD MOVEMENT", "—", "cylinders"),
                  ("AVERAGE SEEK", "—", "cyl / request"),
                  ("ALGORITHM", "—", "")]
        for i, (k, v, u) in enumerate(titles):
            o, c = self._card(self.stat_row)
            o.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 8, 0))
            pad = tk.Frame(c); pad.pack(fill="both", expand=True, padx=16, pady=14)
            kl = tk.Label(pad, text=k, anchor="w"); kl.pack(anchor="w")
            vl = tk.Label(pad, text=v, anchor="w",
                          font=(self.T["mono"], 22 if i < 2 else 15, "bold"))
            vl.pack(anchor="w", pady=(4, 0))
            ul = tk.Label(pad, text=u, anchor="w"); ul.pack(anchor="w")
            self.stat_cards.append((o, c, pad, kl, ul, i))
            self.stat_vals.append(vl)
            self.stat_keys.append(kl)

        # chart card
        self.chart_outer, self.chart = self._card(self.right)
        self.chart_outer.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        self.chart_pad = tk.Frame(self.chart)
        self.chart_pad.pack(fill="both", expand=True, padx=16, pady=14)
        self.chart_title = tk.Label(self.chart_pad, anchor="w",
                                    text="Head Movement",
                                    font=(self.T["font"], 12, "bold"))
        self.chart_title.pack(anchor="w")
        self.chart_sub = tk.Label(self.chart_pad, anchor="w",
                                  text="Run a simulation to visualize the service order.")
        self.chart_sub.pack(anchor="w", pady=(1, 8))
        self.canvas = tk.Canvas(self.chart_pad, height=250, highlightthickness=0, bd=0)
        self.canvas.pack(fill="x")

        # table card
        self.table_outer, self.table_c = self._card(self.right)
        self.table_outer.grid(row=2, column=0, sticky="nsew")
        self.table_pad = tk.Frame(self.table_c)
        self.table_pad.pack(fill="both", expand=True, padx=2, pady=2)
        self.tree = ttk.Treeview(self.table_pad, show="headings", height=7)
        self.tree.pack(fill="both", expand=True, side="left")
        self.scroll = ttk.Scrollbar(self.table_pad, orient="vertical",
                                    command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scroll.set)

    # ---- tiny builders ----
    def _label(self, parent, text):
        return tk.Label(parent, text=text, anchor="w",
                        font=(self.T["font"], 8, "bold"))

    def _field(self, parent, label, key, default, side="top", padx=0):
        cell = tk.Frame(parent)
        if side == "top":
            cell.pack(fill="x", pady=(0, 12))
        else:
            cell.pack(side="left", fill="x", expand=True, padx=padx, pady=(0, 12))
        lab = tk.Label(cell, text=label.upper(), anchor="w",
                       font=(self.T["font"], 8, "bold"))
        lab.pack(anchor="w", pady=(0, 5))
        e = tk.Entry(cell, font=(self.T["mono"], 11), relief="flat", bd=0)
        e.insert(0, default)
        e.pack(fill="x", ipady=7, ipadx=8)
        e.bind("<Return>", lambda _e: self.run())
        self.fields[key] = e

    # ---- selection handlers ----
    def _pick_algo(self, val):
        self.algo.set(val)
        self._style_pills()
        self._redraw()

    def _pick_dir(self, val):
        self.direction.set(val)
        self._style_pills()
        self._redraw()

    def _pick_view(self, val):
        self.view.set(val)
        self._style_pills()
        self._redraw()

    # ---- button / pill styling ----
    def _style_pills(self):
        T = self.T
        # algorithm
        for val, b in self.algo_btns.items():
            on = (val == self.algo.get())
            b.configure(bg=T["accent"] if on else T["field"],
                        fg="#ffffff" if on else T["sub"],
                        activebackground=T["accent2"] if on else T["card2"],
                        activeforeground="#ffffff" if on else T["ink"])
        # direction (dim when algorithm is not SCAN)
        scan_on = self.algo.get() == "SCAN"
        for val, b in self.dir_btns.items():
            on = scan_on and val == self.direction.get()
            b.configure(bg=T["accent"] if on else T["field"],
                        fg="#ffffff" if on else (T["sub"] if scan_on else T["muted"]),
                        activebackground=T["accent2"] if on else T["card2"],
                        activeforeground="#ffffff",
                        state="normal" if scan_on else "disabled")
        # view (hidden idea: disabled during Compare All)
        view_on = self.algo.get() != "Compare All"
        for val, b in self.view_btns.items():
            on = view_on and val == self.view.get()
            b.configure(bg=T["accent"] if on else T["field"],
                        fg="#ffffff" if on else (T["sub"] if view_on else T["muted"]),
                        activebackground=T["accent2"] if on else T["card2"],
                        activeforeground="#ffffff",
                        state="normal" if view_on else "disabled")

    def _hover(self, widget, normal, active):
        widget.bind("<Enter>", lambda e: widget.configure(bg=active))
        widget.bind("<Leave>", lambda e: widget.configure(bg=normal))

    # ---- theming ----
    def _apply_theme(self):
        self.theme_name = self.theme_var.get()
        self.T = THEMES[self.theme_name]
        T = self.T
        self.configure(bg=T["bg"])

        for w in (self.topbar, self.htext, self.body, self.right, self.stat_row,
                  self.theme_box, self.actions):
            w.configure(bg=T["bg"])
        self.header.configure(bg=T["bg"], fg=T["ink"], font=(T["font"], 19, "bold"))
        self.sub.configure(bg=T["bg"], fg=T["sub"], font=(T["font"], 10))
        self.theme_lab.configure(bg=T["bg"], fg=T["muted"], font=(T["font"], 8, "bold"))

        # header badge (disk glyph)
        self.badge.configure(bg=T["bg"])
        self.badge.delete("all")
        self.badge.create_oval(3, 3, 43, 43, fill=T["accent"], outline="")
        self.badge.create_oval(10, 10, 36, 36, outline=T["bg"], width=2)
        self.badge.create_oval(19, 19, 27, 27, fill=T["bg"], outline="")

        # control card
        for outer in (self.ctrl_outer, self.chart_outer, self.table_outer):
            outer.configure(bg=T["field_bd"])
        self.ctrl.configure(bg=T["card"]); self.ctrl_pad.configure(bg=T["card"])
        for fr in (self.algo_wrap, self.dir_wrap, self.view_wrap):
            fr.configure(bg=T["card"])

        # paint every label / entry / frame inside the control card
        def paint(widget):
            for ch in widget.winfo_children():
                cls = ch.winfo_class()
                if cls == "Label":
                    ch.configure(bg=T["card"], fg=T["muted"])
                elif cls == "Frame":
                    ch.configure(bg=T["card"]); paint(ch)
                elif cls == "Entry":
                    ch.configure(bg=T["field"], fg=T["ink"], insertbackground=T["accent"],
                                 highlightthickness=1, highlightbackground=T["field_bd"],
                                 highlightcolor=T["accent"])
        paint(self.ctrl_pad)

        # run / reset buttons
        self.run_btn.configure(bg=T["accent"], fg="#ffffff",
                               activebackground=T["accent2"], activeforeground="#ffffff")
        self.clear_btn.configure(bg=T["field"], fg=T["sub"],
                                 activebackground=T["card2"], activeforeground=T["ink"])
        self._hover(self.run_btn, T["accent"], T["accent2"])
        self._hover(self.clear_btn, T["field"], T["card2"])
        self._style_pills()

        # stat cards
        for (o, c, pad, kl, ul, i) in self.stat_cards:
            hero = (i == 0)
            o.configure(bg=T["accent"] if hero else T["field_bd"])
            bgc = T["accent"] if hero else T["card"]
            c.configure(bg=bgc); pad.configure(bg=bgc)
            kl.configure(bg=bgc, fg="#eaf0ff" if hero else T["muted"],
                         font=(T["font"], 8, "bold"))
            ul.configure(bg=bgc, fg="#dbe4ff" if hero else T["sub"],
                         font=(T["font"], 8))
        for i, vl in enumerate(self.stat_vals):
            hero = (i == 0)
            bgc = T["accent"] if hero else T["card"]
            vl.configure(bg=bgc, fg="#ffffff" if hero else T["ink"])

        # chart card
        self.chart.configure(bg=T["card"]); self.chart_pad.configure(bg=T["card"])
        self.chart_title.configure(bg=T["card"], fg=T["ink"])
        self.chart_sub.configure(bg=T["card"], fg=T["sub"])
        self.canvas.configure(bg=T["card"])

        # table card
        self.table_c.configure(bg=T["card"]); self.table_pad.configure(bg=T["card"])

        # ttk styling (combobox + treeview + scrollbar)
        st = ttk.Style(self); st.theme_use("default")
        st.configure("TCombobox", fieldbackground=T["field"], background=T["field"],
                     foreground=T["ink"], arrowcolor=T["accent"],
                     bordercolor=T["field_bd"], relief="flat")
        st.map("TCombobox",
               fieldbackground=[("readonly", T["field"])],
               foreground=[("readonly", T["ink"])],
               selectbackground=[("readonly", T["field"])],
               selectforeground=[("readonly", T["ink"])])
        self.theme_cb.configure(font=(T["font"], 10))

        st.configure("Treeview", background=T["row_a"], fieldbackground=T["row_a"],
                     foreground=T["ink"], rowheight=26, font=(T["mono"], 10),
                     borderwidth=0)
        st.configure("Treeview.Heading", background=T["card2"],
                     foreground=T["sub"], font=(T["font"], 9, "bold"),
                     relief="flat", padding=(6, 8))
        st.map("Treeview.Heading", background=[("active", T["card2"])])
        st.map("Treeview", background=[("selected", T["accent"])],
               foreground=[("selected", "#ffffff")])

        self._redraw()

    # ---- run / redraw ----
    def run(self):
        try:
            head = int(self.fields["head"].get())
            dmin = int(self.fields["dmin"].get())
            dmax = int(self.fields["dmax"].get())
            reqs = [int(x) for x in self.fields["reqs"].get().replace(" ", "").split(",") if x != ""]
        except ValueError:
            messagebox.showerror("Input error", "Head, Min, Max and the queue must be whole numbers.")
            return
        if dmin >= dmax:
            messagebox.showerror("Input error", "Disk Min must be smaller than Disk Max."); return
        if not (dmin <= head <= dmax):
            messagebox.showerror("Input error", f"Head must be within {dmin}-{dmax}."); return
        if not reqs:
            messagebox.showerror("Input error", "Enter at least one request."); return
        bad = [r for r in reqs if not (dmin <= r <= dmax)]
        if bad:
            messagebox.showerror("Input error", f"These requests are out of range: {bad}"); return
        self.last = (head, reqs, dmin, dmax)
        self._redraw()

    def clear(self):
        """Reset the inputs to the default example and clear the results."""
        defaults = {"head": "53", "reqs": "98, 183, 37, 122, 14, 124, 65, 67",
                    "dmin": "0", "dmax": "199"}
        for key, val in defaults.items():
            self.fields[key].delete(0, "end")
            self.fields[key].insert(0, val)
        self.last = None
        self.canvas.delete("all")
        self.tree.delete(*self.tree.get_children())
        self.scroll.pack_forget()
        self.chart_title.configure(text="Head Movement")
        self.chart_sub.configure(text="Run a simulation to visualize the service order.")
        self.stat_vals[0].configure(text="—")
        self.stat_vals[1].configure(text="—")
        self.stat_vals[2].configure(text="—")
        self.stat_cards[2][4].configure(text="")

    def _on_resize(self, event):
        if event.widget is not self:
            return
        if self._resize_job:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(120, self._redraw)

    def _redraw(self):
        if self.last:
            self._render(*self.last)

    def _render(self, head, reqs, dmin, dmax):
        algo = self.algo.get(); direction = self.direction.get()
        if algo == "Compare All":
            self._render_compare(head, reqs, dmin, dmax, direction)
            return
        seq, steps, total = run_algo(algo, head, reqs, dmin, dmax, direction)
        self.chart_title.configure(text=f"{algo}  —  "
                                        f"{'Movement Diagram' if self.view.get()=='Movement Diagram' else 'Gantt Chart'}")
        if self.view.get() == "Gantt Chart":
            self.chart_sub.configure(text="Each block = one seek; width is proportional to cylinders moved.")
            self._draw_gantt(seq)
        else:
            self.chart_sub.configure(text="Vertical axis = service order (top → bottom).  Horizontal = cylinder position.")
            self._draw_movement(seq, reqs, dmin, dmax, head)
        self._fill_table(steps, total, len(reqs))

    # ============================================================
    #  VIEW 1 : MOVEMENT DIAGRAM  (cylinder axis + zig-zag path)
    # ============================================================
    def _draw_movement(self, seq, reqs, dmin, dmax, head):
        T = self.T; c = self.canvas; c.delete("all")
        self.canvas.configure(height=250)
        W = c.winfo_width() or 780
        H = 250
        mL, mR = 54, 54
        pw = W - mL - mR
        axis_y = 70
        span = (dmax - dmin) or 1
        def X(cyl): return mL + (cyl - dmin) / span * pw

        # boundary labels
        c.create_text(mL, axis_y - 40, text=str(dmin), anchor="w",
                      font=(T["mono"], 9, "bold"), fill=T["sub"])
        c.create_text(W - mR, axis_y - 40, text=str(dmax), anchor="e",
                      font=(T["mono"], 9, "bold"), fill=T["sub"])
        # main axis
        c.create_line(mL, axis_y, W - mR, axis_y, fill=T["boundary"], width=3)

        # dotted guides + request labels
        for cyl in sorted(set(reqs)):
            x = X(cyl)
            c.create_line(x, axis_y, x, H - 12, fill=T["grid"], dash=(2, 5))
            c.create_text(x, axis_y - 16, text=str(cyl),
                          font=(T["mono"], 8, "bold"), fill=T["ink"])

        # head marker
        hx = X(head)
        c.create_oval(hx - 9, axis_y - 9, hx + 9, axis_y + 9, fill=T["head"], outline="")
        c.create_text(hx, axis_y + 1, text="H", fill="#111111", font=(T["font"], 8, "bold"))

        # zig-zag path
        rows = max(len(seq) - 1, 1)
        row_h = (H - axis_y - 24) / rows
        for i in range(len(seq) - 1):
            y1 = axis_y + i * row_h
            y2 = axis_y + (i + 1) * row_h
            c.create_line(X(seq[i]), y1, X(seq[i + 1]), y2,
                          fill=T["line"], width=2, arrow=tk.LAST,
                          arrowshape=(12, 14, 5))
            c.create_oval(X(seq[i + 1]) - 4, y2 - 4, X(seq[i + 1]) + 4, y2 + 4,
                          fill=T["node"], outline="")

    # ============================================================
    #  VIEW 2 : GANTT CHART  (boxes = each move, axis = running total)
    # ============================================================
    def _draw_gantt(self, seq):
        T = self.T; c = self.canvas; c.delete("all")
        self.canvas.configure(height=250)
        W = c.winfo_width() or 780
        mL, mR = 24, 24
        pw = W - mL - mR
        total = sum(abs(seq[i + 1] - seq[i]) for i in range(len(seq) - 1)) or 1
        bar_y, bar_h = 70, 72

        c.create_text(mL, bar_y - 22, text=f"start {seq[0]}",
                      font=(T["mono"], 9, "bold"), fill=T["head"], anchor="w")

        x = float(mL); cum = 0
        for i in range(len(seq) - 1):
            move = abs(seq[i + 1] - seq[i])
            w = move / total * pw
            cx = x + w / 2
            col = self.SEG_COLORS[i % len(self.SEG_COLORS)]
            c.create_rectangle(x, bar_y, x + w, bar_y + bar_h,
                               fill=col, outline=T["card"], width=2)
            if w > 26:
                c.create_text(cx, bar_y + bar_h / 2, text=str(move),
                              fill="#ffffff", font=(T["font"], 10, "bold"))
            cum += move; x += w
            c.create_text(x, bar_y - 8, text=str(seq[i + 1]),
                          font=(T["mono"], 9, "bold"), fill=T["ink"])
            c.create_text(x, bar_y + bar_h + 16, text=str(cum),
                          font=(T["mono"], 9), fill=T["sub"])

        c.create_text(mL, bar_y + bar_h + 40, anchor="w",
                      text="top = cylinder reached    ·    inside box = cylinders moved    "
                           "·    bottom = total head movement so far",
                      font=(T["font"], 8), fill=T["sub"])

    # ---- results table : Step | From | To | Movement ----
    def _fill_table(self, steps, total, n_req):
        self.scroll.pack(fill="y", side="right")
        self.tree.configure(columns=("step", "from", "to", "move"))
        for col, txt, w in [("step", "Step", 70), ("from", "From Cylinder", 180),
                            ("to", "To Cylinder", 180),
                            ("move", "Head Movement  |to − from|", 240)]:
            self.tree.heading(col, text=txt)
            self.tree.column(col, width=w, anchor="center")
        self.tree.delete(*self.tree.get_children())
        self.tree.tag_configure("a", background=self.T["row_a"], foreground=self.T["ink"])
        self.tree.tag_configure("b", background=self.T["row_b"], foreground=self.T["ink"])
        self.tree.tag_configure("tot", background=self.T["card2"],
                                foreground=self.T["good"], font=(self.T["mono"], 10, "bold"))
        for i, (s, f, t, m) in enumerate(steps):
            self.tree.insert("", "end", values=(s, f, t, m),
                             tags=("a" if i % 2 == 0 else "b",))
        self.tree.insert("", "end", values=("", "", "TOTAL", total), tags=("tot",))
        avg = total / n_req if n_req else 0
        self.stat_vals[0].configure(text=str(total))
        self.stat_vals[1].configure(text=f"{avg:.2f}")
        self.stat_vals[2].configure(text=self.algo.get())
        self.stat_cards[2][4].configure(text="selected")

    # ---- comparison view : total head movement of all 3 algorithms ----
    def _render_compare(self, head, reqs, dmin, dmax, direction):
        results = {name: run_algo(name, head, reqs, dmin, dmax, direction)[2]
                   for name in ("FCFS", "SSTF", "SCAN")}
        best = min(results, key=results.get)
        T = self.T; c = self.canvas; c.delete("all")
        self.canvas.configure(height=250)
        self.chart_title.configure(text="Comparison  —  Total Head Movement")
        self.chart_sub.configure(text="Total cylinders traversed by each algorithm  ·  lower is better.")
        W = c.winfo_width() or 780
        H = 250
        mx = max(results.values()) or 1
        base, top = H - 44, 44
        n = len(results); gap = 48
        bw = min(170, (W - gap * (n - 1) - 80) / n)
        total_w = n * bw + (n - 1) * gap
        start = max((W - total_w) / 2, 50)
        colors = [T["accent"], T["accent2"], T["line"]]
        for i, (name, val) in enumerate(results.items()):
            x = start + i * (bw + gap)
            h = (val / mx) * (base - top)
            y = base - h
            is_best = (name == best)
            col = T["good"] if is_best else colors[i % 3]
            c.create_rectangle(x, y, x + bw, base, fill=col, outline="")
            c.create_text(x + bw / 2, y - 15, text=str(val),
                          font=(T["mono"], 14, "bold"), fill=T["ink"])
            c.create_text(x + bw / 2, base + 18, text=name,
                          font=(T["font"], 11, "bold"),
                          fill=T["good"] if is_best else T["sub"])
            if is_best:
                c.create_text(x + bw / 2, base + 34, text="★ BEST",
                              font=(T["font"], 8, "bold"), fill=T["good"])

        # table
        self.scroll.pack(fill="y", side="right")
        self.tree.configure(columns=("algo", "total", "note"))
        for col, txt, w in [("algo", "Algorithm", 200),
                            ("total", "Total Head Movement", 260),
                            ("note", "Result", 220)]:
            self.tree.heading(col, text=txt)
            self.tree.column(col, width=w, anchor="center")
        self.tree.delete(*self.tree.get_children())
        self.tree.tag_configure("a", background=self.T["row_a"], foreground=self.T["ink"])
        self.tree.tag_configure("b", background=self.T["row_b"], foreground=self.T["ink"])
        self.tree.tag_configure("best", background=self.T["card2"],
                                foreground=self.T["good"], font=(self.T["mono"], 10, "bold"))
        for i, (name, val) in enumerate(sorted(results.items(), key=lambda kv: kv[1])):
            note = "Lowest / most efficient" if name == best else ""
            tag = "best" if name == best else ("a" if i % 2 == 0 else "b")
            self.tree.insert("", "end", values=(name, f"{val} cylinders", note), tags=(tag,))

        self.stat_vals[0].configure(text=str(results[best]))
        self.stat_vals[1].configure(text=f"{results[best] / len(reqs):.2f}")
        self.stat_vals[2].configure(text=best)
        self.stat_cards[2][4].configure(text="most efficient")


if __name__ == "__main__":
    App().mainloop()