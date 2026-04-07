import tkinter as tk
from tkinter import messagebox, ttk
import datetime
import qrcode
from PIL import Image, ImageTk


# ─────────────────────── DATA CLASSES ───────────────────────
class Expense:
    def __init__(self, amount, category, upi_id, name, date):
        self.amount   = amount
        self.category = category
        self.upi_id   = upi_id
        self.name     = name
        self.date     = date


class ExpenseTracker:
    def __init__(self):
        self.expenses = []

    def add_expense(self, amount, category, upi_id, name):
        self.expenses.append(
            Expense(amount, category, upi_id, name,
                    str(datetime.date.today())))

    def get_expenses(self):  return self.expenses
    def total_expense(self): return sum(e.amount for e in self.expenses)

    def category_totals(self):
        totals = {}
        for e in self.expenses:
            totals[e.category] = totals.get(e.category, 0) + e.amount
        return dict(sorted(totals.items(), key=lambda x: x[1], reverse=True))

    def save_to_file(self):
        with open("expenses.txt", "w") as f:
            for e in self.expenses:
                f.write(f"{e.date},{e.category},{e.amount},{e.upi_id},{e.name}\n")

    def load_from_file(self):
        try:
            with open("expenses.txt") as f:
                for line in f:
                    p = line.strip().split(",")
                    if len(p) == 5:
                        self.expenses.append(
                            Expense(float(p[2]), p[1], p[3], p[4], p[0]))
        except Exception:
            pass


# ─────────────────────── THEME ───────────────────────
BG_PAGE     = "#F2F0F8"
BG_CARD     = "#FFFFFF"
BG_INPUT    = "#F5F4FB"
GRAD_A      = "#7C3AED"
GRAD_B      = "#F472B6"
GRAD_MID    = "#A855F7"
ACCENT_TEAL = "#2DD4BF"
TEXT_DARK   = "#1E1B4B"
TEXT_MED    = "#6B7280"
TEXT_LIGHT  = "#A0AEC0"
BORDER      = "#E9E4F7"
WHITE       = "#FFFFFF"

FONT_BODY  = ("Helvetica", 11)
FONT_SMALL = ("Helvetica", 9)
FONT_BTN   = ("Helvetica", 11, "bold")
FONT_MONO  = ("Courier New", 10)

CAT_ICONS = {
    "Food":                ("🍔", "#F59E0B"),
    "Vehicle Maintenance": ("🔧", "#6366F1"),
    "Transport Charge":    ("🚌", "#0EA5E9"),
    "Mess Bill":           ("🍽️",  "#10B981"),
    "Hostel Rent":         ("🏠", "#F97316"),
    "Shopping":            ("🛍️",  "#8B5CF6"),
    "Petrol":              ("⛽", "#EF4444"),
    "Entertainment":       ("🎬", "#EC4899"),
    "Study Materials":     ("📚", "#14B8A6"),
    "College Bill":        ("🎓", "#6366F1"),
    "Other":               ("💡", "#A78BFA"),
}

BAR_COLORS = [
    "#7C3AED", "#F472B6", "#2DD4BF", "#F59E0B", "#EF4444",
    "#0EA5E9", "#10B981", "#F97316", "#8B5CF6", "#EC4899", "#14B8A6",
]


def make_gradient_image(w, h, c1, c2, vertical=False):
    img = Image.new("RGB", (w, h))
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    steps = h if vertical else w
    for i in range(steps):
        t = i / max(steps - 1, 1)
        px = (int(r1 + t*(r2-r1)), int(g1 + t*(g2-g1)), int(b1 + t*(b2-b1)))
        if vertical: img.paste(px, (0, i, w, i+1))
        else:        img.paste(px, (i, 0, i+1, h))
    return img


def screen_size(win):
    """Return (screen_w, screen_h) for the monitor the window is on."""
    return win.winfo_screenwidth(), win.winfo_screenheight()


# ─────────────────────── QR POPUP ───────────────────────
class QRPopup(tk.Toplevel):
    def __init__(self, parent, amount, category, upi, name, qr_photo,
                 on_confirm, on_cancel):
        super().__init__(parent)
        self.title("Scan & Pay")
        self.resizable(True, True)
        self.minsize(380, 520)
        self.configure(bg=BG_PAGE)
        self._qr_photo   = qr_photo
        self._on_confirm = on_confirm
        self._on_cancel  = on_cancel
        self._build(amount, category, upi, name)
        self.update_idletasks()
        sw, sh = screen_size(parent)
        w, h = min(440, sw - 40), min(600, sh - 80)
        x = parent.winfo_x() + (parent.winfo_width()  - w) // 2
        y = parent.winfo_y() + (parent.winfo_height() - h) // 2
        self.geometry(f"{w}x{h}+{max(0,x)}+{max(0,y)}")
        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.grab_set()
        self.focus_set()

    def _build(self, amount, category, upi, name):
        icon, _ = CAT_ICONS.get(category, ("💡", "#A78BFA"))
        self._banner_cv = tk.Canvas(self, height=90, highlightthickness=0, bg=BG_PAGE)
        self._banner_cv.pack(fill="x")
        self._banner_cv.bind("<Configure>", self._draw_banner)

        tk.Label(self, text="Scan QR to Pay", font=("Helvetica", 15, "bold"),
                 bg=BG_PAGE, fg=TEXT_DARK).pack(pady=(10, 0))
        tk.Label(self, text="Open any UPI app and scan the code below",
                 font=FONT_SMALL, bg=BG_PAGE, fg=TEXT_LIGHT).pack()

        qr_card = tk.Frame(self, bg=BG_CARD, highlightthickness=2, highlightbackground=BORDER)
        qr_card.pack(padx=30, pady=14)
        tk.Label(qr_card, image=self._qr_photo, bg=BG_CARD, padx=16, pady=16).pack()

        det = tk.Frame(self, bg=BG_CARD, highlightthickness=1, highlightbackground=BORDER)
        det.pack(fill="x", padx=30, pady=(0, 16))
        det.columnconfigure(1, weight=1)
        for i, (lbl, val) in enumerate([
            ("Category", f"{icon}  {category}"),
            ("Receiver", name),
            ("UPI ID",   upi),
        ]):
            bg = BG_CARD if i % 2 == 0 else BG_INPUT
            tk.Label(det, text=lbl, font=("Helvetica", 9, "bold"),
                     bg=bg, fg=TEXT_LIGHT, anchor="w", padx=14, pady=7
                     ).grid(row=i, column=0, sticky="ew")
            tk.Label(det, text=val, font=FONT_BODY,
                     bg=bg, fg=TEXT_DARK, anchor="w", padx=8, pady=7
                     ).grid(row=i, column=1, sticky="ew")
        tk.Label(det, text="Amount", font=("Helvetica", 10, "bold"),
                 bg=GRAD_A, fg=WHITE, anchor="w", padx=14, pady=8
                 ).grid(row=3, column=0, sticky="ew")
        tk.Label(det, text=f"₹ {amount:,.2f}", font=("Helvetica", 13, "bold"),
                 bg=GRAD_A, fg=WHITE, anchor="w", padx=8, pady=8
                 ).grid(row=3, column=1, sticky="ew")

        btn_row = tk.Frame(self, bg=BG_PAGE)
        btn_row.pack(fill="x", padx=30, pady=(0, 20))
        tk.Button(btn_row, text="✕  Cancel", font=FONT_BTN, bg=BG_CARD, fg=TEXT_MED,
                  activebackground=BG_INPUT, relief="flat", bd=0,
                  highlightthickness=1, highlightbackground=BORDER,
                  padx=10, pady=11, cursor="hand2",
                  command=self._cancel).pack(side="left", expand=True, fill="x", padx=(0, 8))
        cb = tk.Button(btn_row, text="✓  Payment Done", font=FONT_BTN,
                       bg=ACCENT_TEAL, fg=WHITE, activebackground="#14B8A6",
                       relief="flat", bd=0, padx=10, pady=11, cursor="hand2",
                       command=self._confirm)
        cb.pack(side="left", expand=True, fill="x", padx=(8, 0))
        cb.bind("<Enter>", lambda e: cb.config(bg="#14B8A6"))
        cb.bind("<Leave>", lambda e: cb.config(bg=ACCENT_TEAL))

    def _draw_banner(self, e=None):
        cv = self._banner_cv
        w, h = cv.winfo_width(), cv.winfo_height()
        if w < 2: return
        cv.delete("all")
        img = make_gradient_image(w, h, GRAD_A, GRAD_B)
        self._banner_img = ImageTk.PhotoImage(img)
        cv.create_image(0, 0, anchor="nw", image=self._banner_img)
        for dx in range(20, w, 30):
            for dy in range(10, h, 20):
                cv.create_oval(dx-3, dy-3, dx+3, dy+3, fill="#FFFFFF22", outline="")
        cv.create_text(w//2, h//2, text="PayTrack  ✦  UPI Payment",
                       font=("Helvetica", 12, "bold"), fill=WHITE)

    def _confirm(self):
        self.grab_release(); self.destroy(); self._on_confirm()

    def _cancel(self):
        self.grab_release(); self.destroy(); self._on_cancel()


# ─────────────────────── ANALYTICS POPUP ───────────────────────
class AnalyticsPopup(tk.Toplevel):
    """Full-screen-ish resizable analytics window."""

    def __init__(self, parent, tracker):
        super().__init__(parent)
        self.title("Expense Analytics")
        self.configure(bg=BG_PAGE)
        # Fully resizable
        self.resizable(True, True)
        self.minsize(520, 480)

        self._tracker = tracker
        totals = tracker.category_totals()
        grand  = tracker.total_expense()
        count  = len(tracker.get_expenses())

        self._build(totals, grand, count)

        # Open large — 85 % of screen, centred over parent
        self.update_idletasks()
        sw, sh = screen_size(parent)
        w = min(820, sw - 40)
        h = min(int(sh * 0.88), sh - 60)
        x = parent.winfo_x() + (parent.winfo_width()  - w) // 2
        y = parent.winfo_y() + (parent.winfo_height() - h) // 2
        self.geometry(f"{w}x{h}+{max(0,x)}+{max(20,y)}")

        self.grab_set()
        self.focus_set()

    # ── layout ──────────────────────────────────────────
    def _build(self, totals, grand, count):
        # The entire popup is one scrollable canvas so resizing works cleanly
        outer = tk.Frame(self, bg=BG_PAGE)
        outer.pack(fill="both", expand=True)

        vsb = tk.Scrollbar(outer, orient="vertical", troughcolor=BG_PAGE,
                           bg=BORDER, activebackground=GRAD_A, width=8)
        vsb.pack(side="right", fill="y")

        self._scroll_cv = tk.Canvas(outer, bg=BG_PAGE, highlightthickness=0,
                                    yscrollcommand=vsb.set)
        self._scroll_cv.pack(side="left", fill="both", expand=True)
        vsb.config(command=self._scroll_cv.yview)

        body = tk.Frame(self._scroll_cv, bg=BG_PAGE)
        self._body_win = self._scroll_cv.create_window(
            (0, 0), window=body, anchor="nw")

        body.bind("<Configure>",
                  lambda e: self._scroll_cv.configure(
                      scrollregion=self._scroll_cv.bbox("all")))
        self._scroll_cv.bind("<Configure>",
                             lambda e: self._scroll_cv.itemconfig(
                                 self._body_win, width=e.width))

        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind_all(seq, self._on_scroll)

        # ── Banner ──────────────────────────────────────
        banner = tk.Canvas(body, height=80, highlightthickness=0, bg=BG_PAGE)
        banner.pack(fill="x")
        banner.bind("<Configure>", lambda e, c=banner: self._draw_banner(c))

        # ── Summary card ────────────────────────────────
        tc = tk.Frame(body, bg=BG_CARD, highlightthickness=1, highlightbackground=BORDER)
        tc.pack(fill="x", padx=24, pady=(16, 10))
        tc.columnconfigure((0, 1, 2, 3), weight=1)

        tk.Label(tc, text="GRAND TOTAL", font=("Helvetica", 9, "bold"),
                 bg=BG_CARD, fg=TEXT_LIGHT).grid(
            row=0, column=0, columnspan=4, pady=(16, 4))
        tk.Label(tc, text=f"₹ {grand:,.2f}",
                 font=("Helvetica", 30, "bold"), bg=BG_CARD, fg=GRAD_A).grid(
            row=1, column=0, columnspan=4, pady=(0, 10))

        stats = [
            ("Transactions", str(count)),
            ("Categories",   str(len(totals))),
            ("Avg / Txn",    f"₹{grand/count:,.0f}" if count else "—"),
            ("Highest Cat",  max(totals, key=totals.get) if totals else "—"),
        ]
        for col, (lbl, val) in enumerate(stats):
            tk.Label(tc, text=lbl, font=("Helvetica", 9),
                     bg=BG_CARD, fg=TEXT_LIGHT).grid(row=2, column=col, pady=(0, 4))
            tk.Label(tc, text=val, font=("Helvetica", 12, "bold"),
                     bg=BG_CARD, fg=TEXT_DARK).grid(row=3, column=col, pady=(0, 16))

        if not totals:
            tk.Label(body, text="No expenses recorded yet.",
                     font=FONT_BODY, bg=BG_PAGE, fg=TEXT_LIGHT).pack(pady=30)
            self._close_btn(body)
            return

        # ── Bar chart ───────────────────────────────────
        self._sec(body, "CATEGORY BREAKDOWN")
        bar_h  = 34
        gap    = 12
        ptop   = 16
        chart_h = ptop + len(totals) * (bar_h + gap) + 16
        self._chart_cv = tk.Canvas(body, height=chart_h, bg=BG_CARD,
                                   highlightthickness=1, highlightbackground=BORDER)
        self._chart_cv.pack(fill="x", padx=24, pady=(0, 10))
        self._chart_cv.bind(
            "<Configure>",
            lambda e, t=totals, g=grand, bh=bar_h, gp=gap, pt=ptop:
                self._draw_bars(e.width, t, g, bh, gp, pt))

        # ── Category totals table ────────────────────────
        self._sec(body, "CATEGORY TOTALS")
        lf = tk.Frame(body, bg=BG_CARD, highlightthickness=1, highlightbackground=BORDER)
        lf.pack(fill="x", padx=24, pady=(0, 10))

        hdr = tk.Frame(lf, bg=BG_INPUT)
        hdr.pack(fill="x")
        for txt, wd in [("Category", 22), ("Total Amount", 16), ("Transactions", 14), ("% Share", 12)]:
            tk.Label(hdr, text=txt, font=("Helvetica", 9, "bold"),
                     bg=BG_INPUT, fg=TEXT_LIGHT, width=wd,
                     anchor="w", padx=10, pady=8).pack(side="left")

        for i, (cat, amt) in enumerate(totals.items()):
            icon, _  = CAT_ICONS.get(cat, ("💡", "#A78BFA"))
            pct      = (amt / grand * 100) if grand else 0
            txns     = sum(1 for e in self._tracker.get_expenses() if e.category == cat)
            bg       = BG_CARD if i % 2 == 0 else BG_INPUT
            row      = tk.Frame(lf, bg=bg)
            row.pack(fill="x")
            tk.Label(row, text=f"{icon}  {cat}", font=FONT_BODY,
                     bg=bg, fg=TEXT_DARK, anchor="w", padx=10, pady=9,
                     width=22).pack(side="left")
            tk.Label(row, text=f"₹ {amt:,.2f}", font=("Helvetica", 11, "bold"),
                     bg=bg, fg=GRAD_A, anchor="w", padx=10, width=16).pack(side="left")
            tk.Label(row, text=str(txns), font=FONT_BODY,
                     bg=bg, fg=TEXT_MED, anchor="w", padx=10, width=14).pack(side="left")

            # mini progress bar + pct
            pbar_frame = tk.Frame(row, bg=bg)
            pbar_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))
            bar_track = tk.Frame(pbar_frame, bg=BORDER, height=8)
            bar_track.pack(fill="x", pady=10)
            bar_fill  = tk.Frame(bar_track, bg=BAR_COLORS[i % len(BAR_COLORS)], height=8)
            bar_fill.place(relx=0, rely=0, relwidth=pct / 100, relheight=1)
            tk.Label(row, text=f"{pct:.1f}%", font=FONT_SMALL,
                     bg=bg, fg=TEXT_MED, anchor="w", padx=4, width=7).pack(side="left")

        # ── All transactions table ───────────────────────
        self._sec(body, "ALL TRANSACTIONS")
        tf = tk.Frame(body, bg=BG_CARD, highlightthickness=1, highlightbackground=BORDER)
        tf.pack(fill="x", padx=24, pady=(0, 16))

        thdr = tk.Frame(tf, bg=BG_INPUT)
        thdr.pack(fill="x")
        for txt, wd in [("#", 4), ("Date", 13), ("Category", 18), ("Name", 14), ("UPI ID", 18), ("Amount", 14)]:
            tk.Label(thdr, text=txt, font=("Helvetica", 9, "bold"),
                     bg=BG_INPUT, fg=TEXT_LIGHT, width=wd,
                     anchor="w", padx=8, pady=8).pack(side="left")

        all_exp = list(reversed(self._tracker.get_expenses()))
        for i, ex in enumerate(all_exp):
            icon, _ = CAT_ICONS.get(ex.category, ("💡", "#A78BFA"))
            bg       = BG_CARD if i % 2 == 0 else BG_INPUT
            row      = tk.Frame(tf, bg=bg)
            row.pack(fill="x")
            num       = len(all_exp) - i
            cat_short = ex.category[:15] if len(ex.category) > 15 else ex.category
            nm_short  = ex.name[:12]     if len(ex.name) > 12      else ex.name
            upi_short = ex.upi_id[:16]   if len(ex.upi_id) > 16    else ex.upi_id
            fg = TEXT_DARK if i % 2 == 0 else TEXT_MED
            for txt, wd in [
                (str(num),                4),
                (ex.date,                13),
                (f"{icon} {cat_short}",  18),
                (nm_short,               14),
                (upi_short,              18),
                (f"₹ {ex.amount:,.2f}",  14),
            ]:
                tk.Label(row, text=txt, font=("Courier New", 10),
                         bg=bg, fg=fg, anchor="w", padx=8, pady=7,
                         width=wd).pack(side="left")

        self._close_btn(body)

    # ── canvas scroll ───────────────────────────────────
    def _on_scroll(self, e):
        if   e.num == 4: self._scroll_cv.yview_scroll(-1, "units")
        elif e.num == 5: self._scroll_cv.yview_scroll( 1, "units")
        else:            self._scroll_cv.yview_scroll(int(-e.delta / 120), "units")

    # ── banner ──────────────────────────────────────────
    def _draw_banner(self, cv):
        w, h = cv.winfo_width(), cv.winfo_height()
        if w < 2: return
        cv.delete("all")
        img = make_gradient_image(w, h, GRAD_A, GRAD_B)
        self._bimg = ImageTk.PhotoImage(img)
        cv.create_image(0, 0, anchor="nw", image=self._bimg)
        for dx in range(20, w, 30):
            for dy in range(8, h, 18):
                cv.create_oval(dx-3, dy-3, dx+3, dy+3, fill="#FFFFFF22", outline="")
        cv.create_text(w//2, h//2, text="📊  Expense Analytics — PayTrack",
                       font=("Helvetica", 14, "bold"), fill=WHITE)

    # ── horizontal bar chart ────────────────────────────
    def _draw_bars(self, canvas_w, totals, grand, bar_h, gap, pad_top):
        cv = self._chart_cv
        cv.delete("all")
        label_w  = 160
        amt_w    = 90
        bar_area = max(10, canvas_w - label_w - amt_w - 16)
        max_val  = max(totals.values()) if totals else 1

        for i, (cat, amt) in enumerate(totals.items()):
            y      = pad_top + i * (bar_h + gap)
            color  = BAR_COLORS[i % len(BAR_COLORS)]
            icon, _ = CAT_ICONS.get(cat, ("💡", "#A78BFA"))
            short  = cat if len(cat) <= 17 else cat[:16] + "…"
            mid_y  = y + bar_h // 2

            # label
            cv.create_text(8, mid_y, text=f"{icon} {short}",
                           anchor="w", font=("Helvetica", 10), fill=TEXT_DARK)

            # bar background
            bx = label_w
            cv.create_rectangle(bx, y + 6, bx + bar_area, y + bar_h - 6,
                                 fill=BG_INPUT, outline="")
            # bar fill
            bar_px = max(4, int(bar_area * amt / max_val))
            cv.create_rectangle(bx, y + 6, bx + bar_px, y + bar_h - 6,
                                 fill=color, outline="")

            # amount
            cv.create_text(bx + bar_area + 8, mid_y,
                           text=f"₹{amt:,.0f}", anchor="w",
                           font=("Helvetica", 9, "bold"), fill=TEXT_MED)

    # ── helpers ─────────────────────────────────────────
    def _sec(self, parent, text):
        f = tk.Frame(parent, bg=BG_PAGE)
        f.pack(fill="x", padx=24, pady=(14, 6))
        tk.Frame(f, bg=GRAD_A, width=4, height=16).pack(side="left")
        tk.Label(f, text=f"  {text}", font=("Helvetica", 9, "bold"),
                 bg=BG_PAGE, fg=TEXT_MED).pack(side="left")

    def _close_btn(self, parent):
        tk.Button(parent, text="  Close  ", font=FONT_BTN,
                  bg=GRAD_A, fg=WHITE, activebackground=GRAD_MID,
                  relief="flat", bd=0, padx=32, pady=10, cursor="hand2",
                  command=self.destroy).pack(pady=(8, 24))


# ─────────────────────── MAIN APP ───────────────────────
class ExpenseApp:
    def __init__(self, root):
        self.tracker = ExpenseTracker()
        self.tracker.load_from_file()
        self.root = root
        self.root.title("PayTrack")
        self.root.minsize(400, 560)
        self.root.configure(bg=BG_PAGE)

        # Start maximised so nothing is cut off
        sw, sh = screen_size(root)
        self.root.geometry(f"{min(520, sw)}x{min(900, sh-40)}+0+0")

        self.pending_expense = None
        self.qr_photo        = None
        self._grad_img       = None
        self._build()

    # ── SHELL ──────────────────────────────────────────
    def _build(self):
        # Fixed header — always visible at top
        self._build_header()

        # Middle: scrollable body fills remaining space
        mid = tk.Frame(self.root, bg=BG_PAGE)
        mid.pack(fill="both", expand=True)

        vbar = tk.Scrollbar(mid, orient="vertical", troughcolor=BG_PAGE,
                            bg=BORDER, activebackground=GRAD_A, width=6)
        vbar.pack(side="right", fill="y")

        self._cv = tk.Canvas(mid, bg=BG_PAGE, highlightthickness=0,
                             yscrollcommand=vbar.set)
        self._cv.pack(side="left", fill="both", expand=True)
        vbar.config(command=self._cv.yview)

        self.body = tk.Frame(self._cv, bg=BG_PAGE)
        self._wid = self._cv.create_window((0, 0), window=self.body, anchor="nw")

        self.body.bind("<Configure>",
                       lambda e: self._cv.configure(
                           scrollregion=self._cv.bbox("all")))
        self._cv.bind("<Configure>",
                      lambda e: self._cv.itemconfig(self._wid, width=e.width))

        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self._cv.bind_all(seq, self._scroll)

        # Fixed bottom bar — always visible
        self._build_bottom_bar()

        self._build_body()

    def _scroll(self, e):
        if   e.num == 4: self._cv.yview_scroll(-1, "units")
        elif e.num == 5: self._cv.yview_scroll( 1, "units")
        else:            self._cv.yview_scroll(int(-e.delta / 120), "units")

    # ── HEADER ─────────────────────────────────────────
    def _build_header(self):
        outer = tk.Frame(self.root, bg=BG_PAGE)
        outer.pack(fill="x", padx=16, pady=(14, 0))
        self._hdr_cv = tk.Canvas(outer, height=150, highlightthickness=0, bg=BG_PAGE)
        self._hdr_cv.pack(fill="x")
        self._hdr_cv.bind("<Configure>", self._draw_header)

    def _draw_header(self, e=None):
        cv = self._hdr_cv

    # ✅ DEFINE WIDTH & HEIGHT (this was missing)
        w = cv.winfo_width()
        h = cv.winfo_height()

        if w < 2 or h < 2:
            return

        cv.delete("all")

    # Gradient background
        img = make_gradient_image(w, h, GRAD_A, GRAD_B)
        self._grad_img = ImageTk.PhotoImage(img)
        cv.create_image(0, 0, anchor="nw", image=self._grad_img)

        total = self.tracker.total_expense()
        count = len(self.tracker.get_expenses())

    # App Name
        cv.create_text(w//2, 20, text="Expense Calculator",
                   font=("Helvetica", 14, "bold"), fill="white")

    # Welcome text
        cv.create_text(20, 45, text="Welcome Dhanshyam 👋",
                   anchor="w", font=("Helvetica", 10), fill="#FFFFFFCC")

    # Total
        cv.create_text(w//2, 75, text="Total Expenses",
                   font=("Helvetica", 10), fill="#FFFFFFCC")

        cv.create_text(w//2, 105, text=f"₹ {total:,.2f}",
                   font=("Helvetica", 26, "bold"), fill="white")

    # Stats
        cv.create_text(w//4, 135, text=f"Transactions\n{count}",
                   font=("Helvetica", 9), fill="#FFFFFFCC", justify="center")

        cv.create_text(3*w//4, 135, text=f"Total Spent\n₹{total:,.0f}",
                   font=("Helvetica", 9), fill="#FFFFFFCC", justify="center")
    def refresh_header(self):
        self._draw_header()

    # ── FIXED BOTTOM BAR ───────────────────────────────
    def _build_bottom_bar(self):
        """Three action buttons pinned to the bottom of the window, always visible."""
        bar = tk.Frame(self.root, bg=BG_CARD,
                       highlightthickness=1, highlightbackground=BORDER)
        bar.pack(side="bottom", fill="x")
        inner = tk.Frame(bar, bg=BG_CARD)
        inner.pack(fill="x", padx=12, pady=8)

        self._ghost_btn(inner, "↻  Refresh",     GRAD_A,      self.view_expenses).pack(
            side="left", expand=True, fill="x", padx=(0, 5))
        self._ghost_btn(inner, "∑  Grand Total",  GRAD_MID,   self.show_total).pack(
            side="left", expand=True, fill="x", padx=(5, 5))
        self._ghost_btn(inner, "📊  Analytics",   ACCENT_TEAL, self.show_analytics).pack(
            side="left", expand=True, fill="x", padx=(5, 0))

    # ── BODY ───────────────────────────────────────────
    def _build_body(self):
        # ── Add Expense form ──
        self._section("ADD EXPENSE")
        form = self._card()

        self._lbl(form, "Amount (₹)")
        amt_row = tk.Frame(form, bg=BG_CARD)
        amt_row.pack(fill="x", pady=(2, 10))
        tk.Label(amt_row, text="₹", font=("Helvetica", 18, "bold"),
                 bg=BG_CARD, fg=GRAD_A).pack(side="left", padx=(4, 2))
        self.amount_var = tk.StringVar()
        tk.Entry(amt_row, textvariable=self.amount_var,
                 font=("Helvetica", 18, "bold"),
                 bg=BG_INPUT, fg=GRAD_A, relief="flat",
                 insertbackground=GRAD_A,
                 highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=GRAD_A).pack(
                     side="left", fill="x", expand=True, ipady=6, padx=2)

        self._lbl(form, "Category")
        self.cat_var = tk.StringVar(value="Food")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("G.TCombobox",
                        fieldbackground=BG_INPUT, background=BG_INPUT,
                        foreground=TEXT_DARK, bordercolor=BORDER,
                        arrowcolor=GRAD_A, selectbackground=BG_INPUT,
                        selectforeground=TEXT_DARK)
        style.map("G.TCombobox",
                  fieldbackground=[("readonly", BG_INPUT)],
                  background=[("readonly", BG_INPUT)],
                  foreground=[("readonly", TEXT_DARK)])
        cat_row = tk.Frame(form, bg=BG_CARD)
        cat_row.pack(fill="x", pady=(2, 10))
        self._cat_icon = tk.Label(cat_row, text="🍔", font=("Helvetica", 16), bg=BG_CARD)
        self._cat_icon.pack(side="left", padx=(4, 6))
        self.combo = ttk.Combobox(cat_row, textvariable=self.cat_var,
                                  values=list(CAT_ICONS.keys()),
                                  state="readonly", style="G.TCombobox",
                                  font=("Helvetica", 11))
        self.combo.pack(side="left", fill="x", expand=True, ipady=5)
        self.combo.bind("<<ComboboxSelected>>", self._on_cat)

        self._other_lbl  = self._lbl(form, "Specify Category", show=False)
        self.other_entry = self._input(form, "Type category...", show=False)

        self._lbl(form, "Receiver UPI ID")
        self.upi_entry = self._input(form, "example@upi")
        self._lbl(form, "Receiver Name")
        self.name_entry = self._input(form, "Full name")

        # action buttons
        br = tk.Frame(self.body, bg=BG_PAGE)
        br.pack(fill="x", padx=16, pady=(12, 0))
        self._grad_btn(br, "⬡  Generate QR & Pay", self.pay_now).pack(
            side="left", expand=True, fill="x", padx=(0, 6))
        self._ghost_btn(br, "✓  Confirm Payment", ACCENT_TEAL, self.confirm_payment).pack(
            side="left", expand=True, fill="x", padx=(6, 0))

        self._status_lbl = tk.Label(
            self.body,
            text="Fill the form and confirm directly, or generate QR first.",
            font=FONT_SMALL, bg=BG_PAGE, fg=TEXT_LIGHT,
            wraplength=420, justify="center")
        self._status_lbl.pack(pady=(5, 0))

        # ── Transaction list ──
        self._section("RECENT TRANSACTIONS")
        hist_card = self._card()

        hrow = tk.Frame(hist_card, bg=BG_INPUT)
        hrow.pack(fill="x")
        for txt, wd in [("#", 3), ("Category", 14), ("Name", 11), ("Date", 12), ("Amount", 12)]:
            tk.Label(hrow, text=txt, font=("Helvetica", 8, "bold"),
                     bg=BG_INPUT, fg=TEXT_LIGHT, width=wd,
                     anchor="w", padx=6, pady=6).pack(side="left")

        list_outer = tk.Frame(hist_card, bg=BG_CARD)
        list_outer.pack(fill="both", expand=True)
        sb = tk.Scrollbar(list_outer, troughcolor=BG_INPUT,
                          bg=BORDER, activebackground=GRAD_A, width=5)
        sb.pack(side="right", fill="y")
        self.listbox = tk.Listbox(
            list_outer, font=FONT_MONO,
            bg=BG_CARD, fg=TEXT_DARK,
            selectbackground=GRAD_A, selectforeground=WHITE,
            activestyle="none", relief="flat", bd=0,
            highlightthickness=0, yscrollcommand=sb.set, height=10)
        self.listbox.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        sb.config(command=self.listbox.yview)

        tk.Frame(self.body, bg=BG_PAGE, height=12).pack()
        self.view_expenses()

    # ── HELPERS ────────────────────────────────────────
    def _section(self, text):
        f = tk.Frame(self.body, bg=BG_PAGE)
        f.pack(fill="x", padx=16, pady=(16, 6))
        tk.Frame(f, bg=GRAD_A, width=4, height=16).pack(side="left")
        tk.Label(f, text=f"  {text}", font=("Helvetica", 9, "bold"),
                 bg=BG_PAGE, fg=TEXT_MED).pack(side="left")

    def _card(self):
        outer = tk.Frame(self.body, bg=BG_PAGE)
        outer.pack(fill="x", padx=16, pady=2)
        inner = tk.Frame(outer, bg=BG_CARD,
                         highlightthickness=1, highlightbackground=BORDER)
        inner.pack(fill="x")
        pf = tk.Frame(inner, bg=BG_CARD)
        pf.pack(fill="x", padx=16, pady=12)
        return pf

    def _lbl(self, parent, text, show=True):
        w = tk.Label(parent, text=text, font=("Helvetica", 9, "bold"),
                     bg=BG_CARD, fg=TEXT_MED, anchor="w")
        if show: w.pack(fill="x", pady=(4, 0))
        return w

    def _input(self, parent, placeholder="", show=True):
        e = tk.Entry(parent, font=FONT_BODY, bg=BG_INPUT, fg=TEXT_DARK,
                     insertbackground=GRAD_A, relief="flat",
                     highlightthickness=1, highlightbackground=BORDER,
                     highlightcolor=GRAD_A)
        if show: e.pack(fill="x", ipady=7, pady=(2, 6))
        if placeholder:
            e.insert(0, placeholder); e.config(fg=TEXT_LIGHT)
            def fi(ev, en=e, ph=placeholder):
                if en.get() == ph: en.delete(0, "end"); en.config(fg=TEXT_DARK)
            def fo(ev, en=e, ph=placeholder):
                if not en.get(): en.insert(0, ph); en.config(fg=TEXT_LIGHT)
            e.bind("<FocusIn>", fi); e.bind("<FocusOut>", fo)
        return e

    def _grad_btn(self, parent, text, cmd):
        b = tk.Button(parent, text=text, font=FONT_BTN, bg=GRAD_A, fg=WHITE,
                      activebackground=GRAD_B, activeforeground=WHITE,
                      relief="flat", bd=0, padx=10, pady=12,
                      cursor="hand2", command=cmd)
        b.bind("<Enter>", lambda e: b.config(bg=GRAD_B))
        b.bind("<Leave>", lambda e: b.config(bg=GRAD_A))
        return b

    def _ghost_btn(self, parent, text, color, cmd):
        return tk.Button(parent, text=text, font=FONT_BTN, bg=BG_CARD, fg=color,
                         activebackground=BG_INPUT, activeforeground=color,
                         relief="flat", bd=0,
                         highlightthickness=1, highlightbackground=BORDER,
                         padx=10, pady=10, cursor="hand2", command=cmd)

    def _on_cat(self, e=None):
        cat = self.cat_var.get()
        icon, _ = CAT_ICONS.get(cat, ("💡", "#A78BFA"))
        self._cat_icon.config(text=icon)
        if cat == "Other":
            self._other_lbl.pack(fill="x", pady=(4, 0))
            self.other_entry.pack(fill="x", ipady=7, pady=(2, 6))
        else:
            self._other_lbl.pack_forget()
            self.other_entry.pack_forget()

    def _gv(self, entry, ph):
        v = entry.get()
        return "" if v == ph else v

    def _read_form(self):
        amount = float(self.amount_var.get() or "0")
        if amount <= 0: raise ValueError
        cat  = (self._gv(self.other_entry, "Type category...")
                if self.cat_var.get() == "Other"
                else self.cat_var.get())
        upi  = self._gv(self.upi_entry,  "example@upi")
        name = self._gv(self.name_entry, "Full name") or "Unknown"
        if not cat or not upi: raise ValueError
        return amount, cat, upi, name

    def _reset_form(self):
        self.amount_var.set("")
        for e, ph in [(self.upi_entry,   "example@upi"),
                      (self.name_entry,  "Full name"),
                      (self.other_entry, "Type category...")]:
            e.delete(0, "end"); e.insert(0, ph); e.config(fg=TEXT_LIGHT)
        self.combo.set("Food"); self._cat_icon.config(text="🍔")
        self._other_lbl.pack_forget(); self.other_entry.pack_forget()

    # ── ACTIONS ────────────────────────────────────────
    def pay_now(self):
        try:
            amount, cat, upi, name = self._read_form()
            self.pending_expense = (amount, cat, upi, name)
            upi_url = f"upi://pay?pa={upi}&pn={name}&am={amount:.2f}&cu=INR"
            qr = qrcode.QRCode(version=1,
                               error_correction=qrcode.constants.ERROR_CORRECT_H,
                               box_size=7, border=2)
            qr.add_data(upi_url); qr.make(fit=True)
            img = qr.make_image(fill_color=GRAD_A, back_color="#FFFFFF")
            img.save("payment_qr.png")
            pi = Image.open("payment_qr.png").resize((200, 200), Image.LANCZOS)
            self.qr_photo = ImageTk.PhotoImage(pi)
            self._status_lbl.config(
                text="✓  QR ready — scan it, then click 'Payment Done' .", fg=GRAD_A)
            QRPopup(self.root, amount, cat, upi, name, self.qr_photo,
                    self._do_confirm, self._do_cancel)
        except Exception:
            messagebox.showerror("Invalid Input",
                                 "Please fill all fields.\nAmount must be a positive number.")

    def _do_confirm(self):
        if not self.pending_expense: return
        amount, cat, upi, name = self.pending_expense
        self._save_and_refresh(amount, cat, upi, name)
        self.pending_expense = None

    def _do_cancel(self):
        self.pending_expense = None
        self._status_lbl.config(text="Payment cancelled.", fg=TEXT_LIGHT)

    def confirm_payment(self):
        try:
            amount, cat, upi, name = self._read_form()
        except Exception:
            messagebox.showerror("Invalid Input",
                                 "Please fill all fields.\nAmount must be a positive number.")
            return
        self.pending_expense = None
        self._save_and_refresh(amount, cat, upi, name)

    def _save_and_refresh(self, amount, cat, upi, name):
        self.tracker.add_expense(amount, cat, upi, name)
        self.tracker.save_to_file()
        self._show_toast(f"₹{amount:,.2f} to {name} saved!")
        self._status_lbl.config(
            text="Fill the form and confirm directly, or generate QR first.", fg=TEXT_LIGHT)
        self._reset_form()
        self.refresh_header()
        self.view_expenses()

    # ── LIST ───────────────────────────────────────────
    def view_expenses(self):
        self.listbox.delete(0, "end")
        exps = self.tracker.get_expenses()
        if not exps:
            self.listbox.insert("end", "   No transactions yet.")
            self.listbox.itemconfig(0, fg=TEXT_LIGHT)
            return
        for idx, ex in enumerate(reversed(exps)):
            icon, _ = CAT_ICONS.get(ex.category, ("💡", "#A78BFA"))
            num       = len(exps) - idx
            cat_short = ex.category[:12] if len(ex.category) > 12 else ex.category
            nm_short  = ex.name[:9]      if len(ex.name) > 9      else ex.name
            line = (f" {num:<3} {icon} {cat_short:<12} "
                    f"{nm_short:<10} {ex.date}  ₹{ex.amount:>8,.2f}")
            self.listbox.insert("end", line)
            bg = BG_CARD if idx % 2 == 0 else BG_INPUT
            self.listbox.itemconfig(idx,
                                    fg=TEXT_DARK if idx % 2 == 0 else TEXT_MED,
                                    background=bg)

    # ── GRAND TOTAL ────────────────────────────────────
    def show_total(self):
        total = self.tracker.total_expense()
        count = len(self.tracker.get_expenses())
        cats  = len(self.tracker.category_totals())
        pop = tk.Toplevel(self.root)
        pop.title("Grand Total")
        pop.resizable(True, False)
        pop.minsize(300, 220)
        sw, sh = screen_size(self.root)
        w = min(340, sw - 40)
        pop.geometry(f"{w}x250+{self.root.winfo_x() + (self.root.winfo_width()-w)//2}"
                     f"+{self.root.winfo_y() + 120}")
        pop.configure(bg=BG_CARD)
        pop.grab_set()

        stripe = tk.Canvas(pop, height=6, highlightthickness=0, bg=BG_CARD)
        stripe.pack(fill="x")
        stripe.bind("<Configure>", lambda e, cv=stripe: (
            cv.delete("all"),
            cv.create_rectangle(0, 0, e.width, 6, fill=GRAD_A, outline="")))

        tk.Label(pop, text="GRAND TOTAL", font=("Helvetica", 9, "bold"),
                 bg=BG_CARD, fg=TEXT_LIGHT).pack(pady=(20, 4))
        tk.Label(pop, text=f"₹ {total:,.2f}", font=("Helvetica", 28, "bold"),
                 bg=BG_CARD, fg=GRAD_A).pack()
        tk.Label(pop,
                 text=f"{count} transaction{'s' if count!=1 else ''} · {cats} categories",
                 font=FONT_SMALL, bg=BG_CARD, fg=TEXT_LIGHT).pack(pady=(4, 16))
        tk.Button(pop, text="📊  View Analytics", font=FONT_BTN,
                  bg=GRAD_A, fg=WHITE, activebackground=GRAD_MID,
                  relief="flat", bd=0, padx=20, pady=9, cursor="hand2",
                  command=lambda: [pop.destroy(), self.show_analytics()]).pack()
        tk.Button(pop, text="Close", font=("Helvetica", 9), bg=BG_CARD, fg=TEXT_MED,
                  relief="flat", bd=0, cursor="hand2",
                  command=pop.destroy).pack(pady=(8, 0))

    # ── ANALYTICS ──────────────────────────────────────
    def show_analytics(self):
        AnalyticsPopup(self.root, self.tracker)

    # ── TOAST ──────────────────────────────────────────
    def _show_toast(self, msg):
        t = tk.Toplevel(self.root)
        t.overrideredirect(True)
        t.configure(bg=ACCENT_TEAL)
        x = self.root.winfo_x() + self.root.winfo_width()//2 - 210
        y = self.root.winfo_y() + self.root.winfo_height() - 70
        t.geometry(f"420x46+{x}+{y}")
        tk.Label(t, text=f"  ✓  {msg}", font=FONT_BTN, bg=ACCENT_TEAL,
                 fg=WHITE, anchor="w").pack(fill="both", expand=True, padx=12)
        t.after(2800, t.destroy)

    def on_close(self):
        self.tracker.save_to_file()
        self.root.destroy()


# ─────────────────────── ENTRY ───────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = ExpenseApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()