"""
Autism Classification System
InceptionV3  —  Single Model Classifier
Correct class mapping: Autistic=1 , Non_Autistic=0
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading, os, json, time
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────
#  Colour Palette
# ─────────────────────────────────────────────
BG_DARK      = "#0D1117"
BG_CARD      = "#161B22"
BG_PANEL     = "#1C2128"
ACCENT_BLUE  = "#2F81F7"
ACCENT_GREEN = "#3FB950"
ACCENT_RED   = "#F85149"
ACCENT_GOLD  = "#E3B341"
TEXT_PRIMARY = "#E6EDF3"
TEXT_MUTED   = "#8B949E"
TEXT_WHITE   = "#FFFFFF"
BORDER_COLOR = "#30363D"
HOVER_BLUE   = "#1F6FEB"

# ─────────────────────────────────────────────
#  Global state
# ─────────────────────────────────────────────
app_state = {
    "data_dir"     : None,
    "data_prepared": False,
    "data_format"  : None,
    "train_count"  : {"Autistic": 0, "Non_Autistic": 0},
    "test_count"   : {"Autistic": 0, "Non_Autistic": 0},
    "models"       : {},
    "histories"    : {},
    "evaluation"   : {},
    "training_done": False,
    "weights"      : {"inceptionv3": 1.0},
    "img_size"     : 224,
    "batch_size"   : 32,
    "epochs"       : 30,
    # CRITICAL FIX: explicit order so Autistic=1, Non_Autistic=0
    # flow_from_directory sorts alphabetically: Autistic=0, Non_Autistic=1 (WRONG)
    # passing classes=['Non_Autistic','Autistic'] forces: Non_Autistic=0, Autistic=1 (CORRECT)
    "class_list"   : ["Non_Autistic", "Autistic"],
}

# ─────────────────────────────────────────────
#  Lazy ML imports
# ─────────────────────────────────────────────
_ml_loaded = False
np = tf = keras = None
ImageDataGenerator = None
InceptionV3 = None
GlobalAveragePooling2D = Dense = Dropout = BatchNormalization = Model = Adam = None
Image = ImageTk = None

def import_ml():
    global _ml_loaded, np, tf, keras
    global ImageDataGenerator, InceptionV3
    global GlobalAveragePooling2D, Dense, Dropout, BatchNormalization, Model, Adam
    global Image, ImageTk
    if _ml_loaded:
        return
    import numpy as _np
    import tensorflow as _tf
    from tensorflow import keras as _keras
    from tensorflow.keras.preprocessing.image import ImageDataGenerator as _IDG
    from tensorflow.keras.applications import InceptionV3 as _INC
    from tensorflow.keras.layers import (GlobalAveragePooling2D as _GAP,
                                         Dense as _D, Dropout as _DR,
                                         BatchNormalization as _BN)
    from tensorflow.keras.models import Model as _M
    from tensorflow.keras.optimizers import Adam as _A
    from PIL import Image as _Img, ImageTk as _ITk
    np = _np; tf = _tf; keras = _keras
    ImageDataGenerator = _IDG; InceptionV3 = _INC
    GlobalAveragePooling2D = _GAP; Dense = _D; Dropout = _DR
    BatchNormalization = _BN; Model = _M; Adam = _A
    Image = _Img; ImageTk = _ITk
    _ml_loaded = True

# ─────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────
def count_images(folder):
    if not os.path.exists(folder):
        return 0
    exts = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
    return sum(1 for f in Path(folder).rglob("*") if f.suffix.lower() in exts)

def log(msg, tag="INFO", widget=None):
    colours = {"INFO": TEXT_PRIMARY, "OK": ACCENT_GREEN,
               "WARN": ACCENT_GOLD,  "ERR": ACCENT_RED, "STEP": ACCENT_BLUE}
    colour = colours.get(tag, TEXT_PRIMARY)
    ts = time.strftime("%H:%M:%S")
    line = f"[{ts}] [{tag}]  {msg}"
    if widget:
        widget.configure(state="normal")
        widget.insert("end", line + "\n", tag)
        widget.tag_configure(tag, foreground=colour)
        widget.see("end")
        widget.configure(state="disabled")

# ─────────────────────────────────────────────
#  Styled Widgets
# ─────────────────────────────────────────────
class StyledButton(tk.Button):
    def __init__(self, parent, text, command=None, style="primary", **kw):
        pals = {
            "primary": (ACCENT_BLUE,  TEXT_WHITE,  HOVER_BLUE),
            "success": (ACCENT_GREEN, TEXT_WHITE,  "#2EA043"),
            "danger":  (ACCENT_RED,   TEXT_WHITE,  "#DA3633"),
            "ghost":   (BG_PANEL,     TEXT_PRIMARY, BG_CARD),
            "warning": (ACCENT_GOLD,  BG_DARK,     "#D4A017"),
        }
        bg, fg, hv = pals.get(style, pals["primary"])
        super().__init__(parent, text=text, command=command,
                         bg=bg, fg=fg, activebackground=hv, activeforeground=fg,
                         font=("Consolas", 10, "bold"), relief="flat",
                         cursor="hand2", padx=18, pady=8,
                         bd=0, highlightthickness=0, **kw)
        self.bind("<Enter>", lambda e: self.config(bg=hv))
        self.bind("<Leave>", lambda e: self.config(bg=bg))

class Card(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, bg=BG_CARD,
                         highlightbackground=BORDER_COLOR,
                         highlightthickness=1, **kw)

class SectionTitle(tk.Label):
    def __init__(self, parent, text, **kw):
        super().__init__(parent, text=text, bg=BG_CARD, fg=TEXT_PRIMARY,
                         font=("Consolas", 13, "bold"), **kw)

class MetricBox(tk.Frame):
    def __init__(self, parent, label, value="—", color=ACCENT_BLUE, **kw):
        super().__init__(parent, bg=BG_PANEL,
                         highlightbackground=color, highlightthickness=2, **kw)
        tk.Label(self, text=label, bg=BG_PANEL, fg=TEXT_MUTED,
                 font=("Consolas", 9)).pack(pady=(8, 0))
        self.val = tk.Label(self, text=value, bg=BG_PANEL, fg=color,
                            font=("Consolas", 18, "bold"))
        self.val.pack(pady=(2, 8))

    def set(self, v): self.val.configure(text=v)

class ProgressRow(tk.Frame):
    def __init__(self, parent, label, **kw):
        super().__init__(parent, bg=BG_CARD, **kw)
        tk.Label(self, text=label, bg=BG_CARD, fg=TEXT_MUTED,
                 font=("Consolas", 9), width=22, anchor="w").pack(side="left")
        self.bar = ttk.Progressbar(self, length=260, mode="determinate")
        self.bar.pack(side="left", padx=6)
        self.pct = tk.Label(self, text="0%", bg=BG_CARD, fg=ACCENT_BLUE,
                            font=("Consolas", 9), width=5)
        self.pct.pack(side="left")

    def set(self, v):
        self.bar["value"] = v
        self.pct.configure(text=f"{v:.1f}%")

# ─────────────────────────────────────────────
#  GUI Callback (factory — avoids tf-at-import-time error)
# ─────────────────────────────────────────────
def _make_gui_callback(app, model_key, total_epochs):
    import tensorflow as _tf

    class _CB(_tf.keras.callbacks.Callback):
        def __init__(self):
            super().__init__()
            self.app   = app
            self.mkey  = model_key
            self.total = total_epochs

        def on_epoch_end(self, epoch, logs=None):
            logs = logs or {}
            acc  = float(logs.get("accuracy",  0))
            loss = float(logs.get("loss",      1))
            prec = float(logs.get("precision", 0))
            rec  = float(logs.get("recall",    0))
            f1   = 2*prec*rec/(prec+rec+1e-8) if prec+rec > 0 else 0.0
            mk, e, t = self.mkey, epoch, self.total
            _acc, _loss, _f1 = acc, loss, f1
            self.app.after(0, lambda: self.app._update_train_ui(mk, e, t, _acc, _loss))
            self.app.after(0, lambda: log(
                f"[{mk.upper()}] Epoch {e+1}/{t}  "
                f"acc={_acc:.4f}  loss={_loss:.4f}  f1={_f1:.4f}",
                "INFO", self.app.train_log))

    return _CB()

# ══════════════════════════════════════════════════════════════════════════════
#  MAIN APPLICATION
# ══════════════════════════════════════════════════════════════════════════════
class AutismApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Autism Classification  —  InceptionV3")
        self.geometry("1280x820")
        self.minsize(1100, 720)
        self.configure(bg=BG_DARK)
        self._stop_flag = False
        self._cur_img   = None

        self._build_style()
        self._build_header()
        self._build_tabbar()
        self._build_tab_data()
        self._build_tab_model()
        self._build_tab_training()
        self._build_tab_evaluation()
        self._build_tab_prediction()
        self._build_tab_comparison()
        self._switch("data")

    # ── Style ────────────────────────────────────────────────────────
    def _build_style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("TProgressbar", troughcolor=BG_PANEL,
                    background=ACCENT_BLUE, thickness=12)
        s.configure("Treeview", background=BG_PANEL, foreground=TEXT_PRIMARY,
                    fieldbackground=BG_PANEL, rowheight=30,
                    font=("Consolas", 10))
        s.configure("Treeview.Heading", background=BG_CARD,
                    foreground=ACCENT_BLUE, font=("Consolas", 10, "bold"))

    # ── Header ───────────────────────────────────────────────────────
    def _build_header(self):
        h = tk.Frame(self, bg=BG_CARD,
                     highlightbackground=ACCENT_BLUE, highlightthickness=1)
        h.pack(fill="x")
        tk.Label(h, text="🧠  AUTISM CLASSIFICATION SYSTEM",
                 bg=BG_CARD, fg=ACCENT_BLUE,
                 font=("Consolas", 16, "bold")).pack(side="left", padx=20, pady=12)
        tk.Label(h,
                 text="InceptionV3  |  Autistic=1 · Non_Autistic=0",
                 bg=BG_CARD, fg=TEXT_MUTED,
                 font=("Consolas", 9)).pack(side="left")
        self.status_badge = tk.Label(h, text="● NOT READY",
                                     bg=BG_CARD, fg=ACCENT_RED,
                                     font=("Consolas", 10, "bold"))
        self.status_badge.pack(side="right", padx=20)

    # ── Tab bar ──────────────────────────────────────────────────────
    TABS = [
        ("data",       "📂  Data Preparation"),
        ("model",      "🏗  Model Building"),
        ("training",   "🚀  Model Training"),
        ("evaluation", "📊  Model Evaluation"),
        ("prediction", "🔍  Image Prediction"),
        ("comparison", "⚖  Model Comparison"),
    ]

    def _build_tabbar(self):
        nav = tk.Frame(self, bg=BG_PANEL,
                       highlightbackground=BORDER_COLOR, highlightthickness=1)
        nav.pack(fill="x")
        self._tbtn  = {}
        self._pages = {}
        self._cont  = tk.Frame(self, bg=BG_DARK)
        self._cont.pack(fill="both", expand=True, padx=12, pady=8)
        for key, label in self.TABS:
            b = tk.Button(nav, text=label, bg=BG_PANEL, fg=TEXT_MUTED,
                          font=("Consolas", 10), relief="flat",
                          cursor="hand2", padx=16, pady=10, bd=0,
                          highlightthickness=0,
                          command=lambda k=key: self._switch(k))
            b.pack(side="left")
            self._tbtn[key] = b

    def _switch(self, key):
        for k, b in self._tbtn.items():
            b.config(bg=ACCENT_BLUE if k == key else BG_PANEL,
                     fg=TEXT_WHITE  if k == key else TEXT_MUTED)
        for p in self._pages.values():
            p.pack_forget()
        if key in self._pages:
            self._pages[key].pack(fill="both", expand=True)

    def _page(self, key):
        f = tk.Frame(self._cont, bg=BG_DARK)
        self._pages[key] = f
        return f

    def _scrolled_text(self, parent, height=10):
        f = tk.Frame(parent, bg=BG_CARD)
        t = tk.Text(f, bg=BG_PANEL, fg=TEXT_PRIMARY,
                    font=("Consolas", 9), relief="flat",
                    height=height, state="disabled",
                    selectbackground=ACCENT_BLUE)
        s = ttk.Scrollbar(f, command=t.yview)
        t.configure(yscrollcommand=s.set)
        t.pack(side="left", fill="both", expand=True)
        s.pack(side="right", fill="y")
        return f, t

    # ══════════════════════════════════════════════════════════════════
    #  TAB 1 — DATA PREPARATION
    # ══════════════════════════════════════════════════════════════════
    def _build_tab_data(self):
        page = self._page("data")
        top  = tk.Frame(page, bg=BG_DARK); top.pack(fill="x", pady=4)

        # status card
        sc = Card(top); sc.pack(side="left", fill="y", padx=(0,8), pady=4)
        tk.Label(sc, text="Data Status", bg=BG_CARD, fg=TEXT_MUTED,
                 font=("Consolas", 10)).pack(anchor="w", padx=14, pady=(10,2))
        self.data_status_lbl = tk.Label(sc, text="✗  Data Not Prepared",
                                        bg=BG_CARD, fg=ACCENT_RED,
                                        font=("Consolas", 13, "bold"))
        self.data_status_lbl.pack(anchor="w", padx=14, pady=(0,4))
        self.dir_lbl = tk.Label(sc, text="No directory selected",
                                bg=BG_CARD, fg=TEXT_MUTED,
                                font=("Consolas", 9), wraplength=240, justify="left")
        self.dir_lbl.pack(anchor="w", padx=14, pady=(0,8))

        # class mapping badge
        cm = tk.Frame(sc, bg="#0D2137",
                      highlightbackground=ACCENT_BLUE, highlightthickness=1)
        cm.pack(fill="x", padx=14, pady=(0,8))
        tk.Label(cm, text="Class Mapping (fixed)",
                 bg="#0D2137", fg=ACCENT_BLUE,
                 font=("Consolas", 9, "bold")).pack(anchor="w", padx=8, pady=(4,0))
        tk.Label(cm, text="  Autistic      →  label  1  (positive)\n"
                          "  Non_Autistic  →  label  0  (negative)",
                 bg="#0D2137", fg=TEXT_PRIMARY,
                 font=("Consolas", 9), justify="left").pack(anchor="w", padx=8, pady=(0,6))

        StyledButton(sc, "📂  Select Data Directory",
                     command=self._select_data, style="primary").pack(
            padx=14, pady=4, fill="x")
        StyledButton(sc, "🔄  Refresh Status",
                     command=self._refresh_data, style="ghost").pack(
            padx=14, pady=(0,12), fill="x")

        # stats
        stats = Card(top); stats.pack(side="left", fill="both", expand=True, pady=4)
        SectionTitle(stats, "Dataset Statistics").pack(anchor="w", padx=14, pady=(10,6))
        row = tk.Frame(stats, bg=BG_CARD); row.pack(fill="x", padx=14)
        self.m_tr_a = MetricBox(row, "Train  Autistic",  color=ACCENT_RED)
        self.m_tr_n = MetricBox(row, "Train  Non-Aut.",  color=ACCENT_GREEN)
        self.m_te_a = MetricBox(row, "Test   Autistic",  color=ACCENT_GOLD)
        self.m_te_n = MetricBox(row, "Test   Non-Aut.",  color=ACCENT_BLUE)
        self.m_tot  = MetricBox(row, "Total  Images",    color=TEXT_PRIMARY)
        for m in [self.m_tr_a, self.m_tr_n, self.m_te_a, self.m_te_n, self.m_tot]:
            m.pack(side="left", padx=6, pady=6, ipadx=8)

        # instructions
        inst = Card(page); inst.pack(fill="both", expand=True, pady=4)
        SectionTitle(inst, "Data Preparation Instructions").pack(
            anchor="w", padx=14, pady=(10,4))
        txt = tk.Text(inst, bg=BG_PANEL, fg=TEXT_PRIMARY,
                      font=("Consolas", 10), relief="flat",
                      height=10, state="normal")
        txt.pack(fill="both", expand=True, padx=14, pady=(0,4))
        txt.insert("1.0", """\
Format 1 — Pre-split (Preferred):
  dataset/
  ├── train/
  │   ├── Autistic/        ← label 1  (positive class)
  │   └── Non_Autistic/    ← label 0  (negative class)
  ├── test/
  │   ├── Autistic/
  │   └── Non_Autistic/
  └── valid/  (optional)

Format 2 — Auto-split 80 / 20:
  dataset/
  ├── Autistic/
  └── Non_Autistic/

⚠  Folder names must be exactly  'Autistic'  and  'Non_Autistic'
   The app forces the correct class order — Autistic=1, Non_Autistic=0
   Supported image formats: .jpg  .jpeg  .png  .bmp  .webp
""")
        txt.configure(state="disabled")

        # explore
        exp = Card(page); exp.pack(fill="x", pady=4)
        hr  = tk.Frame(exp, bg=BG_CARD); hr.pack(fill="x", padx=14, pady=(10,4))
        SectionTitle(exp, "Explore Data").pack(in_=hr, side="left")
        StyledButton(exp, "▶  Explore",
                     command=self._explore, style="success").pack(in_=hr, side="right")
        self.explore_log = tk.Text(exp, bg=BG_PANEL, fg=TEXT_PRIMARY,
                                   font=("Consolas", 9), relief="flat",
                                   height=5, state="disabled")
        self.explore_log.pack(fill="x", padx=14, pady=(0,10))

    def _select_data(self):
        d = filedialog.askdirectory(title="Select Dataset Root")
        if not d: return
        app_state["data_dir"] = d
        self.dir_lbl.configure(text=(d if len(d) <= 55 else "…" + d[-52:]))
        self._refresh_data()

    def _refresh_data(self):
        d = app_state.get("data_dir")
        if not d or not os.path.exists(d):
            self.data_status_lbl.configure(text="✗  No directory", fg=ACCENT_RED)
            return
        if os.path.exists(os.path.join(d, "train")):
            app_state["data_format"] = 1
            ta  = count_images(os.path.join(d, "train", "Autistic"))
            tn  = count_images(os.path.join(d, "train", "Non_Autistic"))
            tea = count_images(os.path.join(d, "test",  "Autistic"))
            ten = count_images(os.path.join(d, "test",  "Non_Autistic"))
        elif os.path.exists(os.path.join(d, "Autistic")):
            app_state["data_format"] = 2
            a = count_images(os.path.join(d, "Autistic"))
            n = count_images(os.path.join(d, "Non_Autistic"))
            ta, tea = int(a*.8), a - int(a*.8)
            tn, ten = int(n*.8), n - int(n*.8)
        else:
            self.data_status_lbl.configure(
                text="✗  Invalid folder structure", fg=ACCENT_RED)
            return
        app_state.update({"data_prepared": True,
                           "train_count": {"Autistic": ta, "Non_Autistic": tn},
                           "test_count":  {"Autistic": tea,"Non_Autistic": ten}})
        self.m_tr_a.set(str(ta));  self.m_tr_n.set(str(tn))
        self.m_te_a.set(str(tea)); self.m_te_n.set(str(ten))
        self.m_tot.set(str(ta+tn+tea+ten))
        self.data_status_lbl.configure(
            text=f"✓  Ready  (Format {app_state['data_format']})", fg=ACCENT_GREEN)
        self.status_badge.configure(text="● DATA READY", fg=ACCENT_GREEN)

    def _explore(self):
        self.explore_log.configure(state="normal")
        self.explore_log.delete("1.0", "end")
        d = app_state.get("data_dir")
        if not d:
            self.explore_log.insert("end", "No directory selected.\n")
            self.explore_log.configure(state="disabled")
            return
        lines = []
        for root, dirs, files in os.walk(d):
            lvl = root.replace(d,"").count(os.sep)
            lines.append("  "*lvl + os.path.basename(root) + "/")
            imgs = [f for f in files
                    if f.lower().endswith((".jpg",".jpeg",".png",".bmp",".webp"))]
            if imgs: lines.append("  "*(lvl+1) + f"→ {len(imgs)} images")
        self.explore_log.insert("end", "\n".join(lines))
        self.explore_log.configure(state="disabled")

    # ══════════════════════════════════════════════════════════════════
    #  TAB 2 — MODEL BUILDING
    # ══════════════════════════════════════════════════════════════════
    def _build_tab_model(self):
        page = self._page("model")
        top  = tk.Frame(page, bg=BG_DARK); top.pack(fill="x", pady=4)

        arch = Card(top); arch.pack(side="left", fill="both", expand=True, padx=(0,6))
        SectionTitle(arch, "InceptionV3 Architecture").pack(
            anchor="w", padx=14, pady=(10,6))
        diag = tk.Text(arch, bg=BG_PANEL, fg=ACCENT_BLUE,
                       font=("Consolas", 10), relief="flat", height=20, state="normal")
        diag.pack(fill="both", expand=True, padx=14, pady=(0,14))
        diag.insert("1.0", """\
  Facial Image  (224 × 224  RGB)
          │
          ▼
 ┌─────────────────┐
 │   InceptionV3   │
 │   (ImageNet)    │
 └────────┬────────┘
    Fine-tuned
    last 30 layers
          ▼
 ┌─────────────────┐
 │       GAP       │
 │    Dense 256    │
 │    BN + Drop    │
 │    Dense 128    │
 │     Dropout     │
 │     Sigmoid     │
 └────────┬────────┘
     P(Autistic)
          ▼
     threshold 0.5
          ▼
  Autistic=1  /  Non_Autistic=0

CLASS MAPPING (FIXED):
  classes=['Non_Autistic','Autistic']
  Non_Autistic → index 0  (negative)
  Autistic     → index 1  (positive) ✓
""")
        diag.configure(state="disabled")

        hp = Card(top); hp.pack(side="left", fill="y", padx=(6,0))
        SectionTitle(hp, "Hyperparameters").pack(anchor="w", padx=14, pady=(10,6))
        fields = [
            ("Image Size",    "img_size",   "224"),
            ("Batch Size",    "batch_size", "32"),
            ("Epochs",        "epochs",     "30"),
            ("Learning Rate", "lr",         "0.0001"),
            ("Dropout Rate",  "dropout",    "0.5"),
            ("Dense Units",   "dense",      "256"),
        ]
        self._hp = {}
        for label, key, default in fields:
            row = tk.Frame(hp, bg=BG_CARD); row.pack(fill="x", padx=14, pady=3)
            tk.Label(row, text=label, bg=BG_CARD, fg=TEXT_MUTED,
                     font=("Consolas", 9), width=16, anchor="w").pack(side="left")
            v = tk.StringVar(value=default); self._hp[key] = v
            tk.Entry(row, textvariable=v, bg=BG_PANEL, fg=TEXT_PRIMARY,
                     font=("Consolas", 10), relief="flat", width=10,
                     insertbackground=TEXT_PRIMARY).pack(side="left", padx=4)
        StyledButton(hp, "💾  Apply Settings",
                     command=self._apply_hp, style="primary").pack(
            padx=14, pady=10, fill="x")

        ms = Card(page); ms.pack(fill="both", expand=True, pady=4)
        hr = tk.Frame(ms, bg=BG_CARD); hr.pack(fill="x", padx=14, pady=(10,4))
        SectionTitle(ms, "Build Log").pack(in_=hr, side="left")
        StyledButton(ms, "🏗  Build Models",
                     command=lambda: threading.Thread(
                         target=self._build_models, daemon=True).start(),
                     style="success").pack(in_=hr, side="right")
        sf, self.model_log = self._scrolled_text(ms, 14)
        sf.pack(fill="both", expand=True, padx=14, pady=(0,14))

    def _apply_hp(self):
        try:
            app_state["img_size"]   = int(self._hp["img_size"].get())
            app_state["batch_size"] = int(self._hp["batch_size"].get())
            app_state["epochs"]     = int(self._hp["epochs"].get())
            app_state["weights"]    = {"inceptionv3": 1.0}
            messagebox.showinfo("Settings", "Hyperparameters applied.")
        except ValueError:
            messagebox.showerror("Error", "Invalid hyperparameter values.")

    def _build_models(self):
        log("Importing TensorFlow …", "STEP", self.model_log)
        try: import_ml()
        except Exception as e:
            log(str(e), "ERR", self.model_log); return

        self._apply_hp()
        sz = app_state["img_size"]
        dr = float(self._hp["dropout"].get())
        du = int(self._hp["dense"].get())
        lr = float(self._hp["lr"].get())

        from tensorflow.keras.applications import InceptionV3 as _INC

        def make(base_fn, name):
            log(f"Building {name} …", "STEP", self.model_log)
            base = base_fn(weights="imagenet", include_top=False,
                           input_shape=(sz, sz, 3))
            for layer in base.layers[-30:]:
                layer.trainable = True
            x = GlobalAveragePooling2D()(base.output)
            x = Dense(du, activation="relu")(x)
            x = BatchNormalization()(x)
            x = Dropout(dr)(x)
            x = Dense(128, activation="relu")(x)
            x = Dropout(0.3)(x)
            out = Dense(1, activation="sigmoid")(x)
            m = Model(base.input, out)
            m.compile(optimizer=Adam(learning_rate=lr),
                      loss="binary_crossentropy",
                      metrics=["accuracy",
                               tf.keras.metrics.Precision(name="precision"),
                               tf.keras.metrics.Recall(name="recall")])
            log(f"{name}: {m.count_params():,} params", "OK", self.model_log)
            return m

        app_state["models"]["inceptionv3"] = make(_INC, "InceptionV3")
        log("✓ InceptionV3 model built!", "OK", self.model_log)
        self.status_badge.configure(text="● MODELS BUILT", fg=ACCENT_BLUE)

    # ══════════════════════════════════════════════════════════════════
    #  TAB 3 — TRAINING
    # ══════════════════════════════════════════════════════════════════
    def _build_tab_training(self):
        page = self._page("training")
        top  = tk.Frame(page, bg=BG_DARK); top.pack(fill="x", pady=4)

        ctrl = Card(top); ctrl.pack(side="left", fill="y", padx=(0,6))
        SectionTitle(ctrl, "Controls").pack(anchor="w", padx=14, pady=(10,8))
        StyledButton(ctrl, "🚀  Start Training",
                     command=lambda: threading.Thread(
                         target=self._train, daemon=True).start(),
                     style="success").pack(padx=14, pady=4, fill="x")
        StyledButton(ctrl, "⏹  Stop",
                     command=self._stop_train, style="danger").pack(
            padx=14, pady=4, fill="x")
        StyledButton(ctrl, "💾  Save Models",
                     command=self._save_models, style="primary").pack(
            padx=14, pady=4, fill="x")
        StyledButton(ctrl, "📂  Load Models",
                     command=self._load_models, style="ghost").pack(
            padx=14, pady=(4,14), fill="x")

        prog = Card(top); prog.pack(side="left", fill="both", expand=True)
        SectionTitle(prog, "Training Progress").pack(anchor="w", padx=14, pady=(10,6))
        self.epoch_lbl = tk.Label(prog, text="Epoch: —  /  —",
                                  bg=BG_CARD, fg=TEXT_MUTED,
                                  font=("Consolas", 11))
        self.epoch_lbl.pack(anchor="w", padx=14)

        pf = tk.Frame(prog, bg=BG_CARD); pf.pack(fill="x", padx=14, pady=6)
        self.pr_inc_acc  = ProgressRow(pf, "InceptionV3 Acc")
        self.pr_inc_loss = ProgressRow(pf, "InceptionV3 Loss")
        for r in [self.pr_inc_acc, self.pr_inc_loss]:
            r.pack(fill="x", pady=2)

        lm = tk.Frame(prog, bg=BG_CARD); lm.pack(fill="x", padx=14, pady=4)
        self.tm_inc = MetricBox(lm, "InceptionV3 Acc", color=ACCENT_GREEN)
        self.tm_if1 = MetricBox(lm, "InceptionV3 F1",  color=ACCENT_GOLD)
        for m in [self.tm_inc, self.tm_if1]:
            m.pack(side="left", padx=6, pady=4, ipadx=6)

        lc = Card(page); lc.pack(fill="both", expand=True, pady=4)
        SectionTitle(lc, "Training Log").pack(anchor="w", padx=14, pady=(10,4))
        sf, self.train_log = self._scrolled_text(lc, 12)
        sf.pack(fill="both", expand=True, padx=14, pady=(0,14))

    def _stop_train(self):
        self._stop_flag = True
        log("Stop requested.", "WARN", self.train_log)

    # ── CORE: generators with FIXED class order ───────────────────────
    def _make_generators(self):
        """
        KEY FIX:
        flow_from_directory default alphabetical sort gives: Autistic=0, Non_Autistic=1
        We pass classes=['Non_Autistic','Autistic'] to force:   Non_Autistic=0, Autistic=1
        This ensures the sigmoid output (P of class-1) = P(Autistic) correctly.
        """
        d        = app_state["data_dir"]
        sz       = app_state["img_size"]
        bs       = app_state["batch_size"]
        fmt      = app_state["data_format"]
        cls_list = app_state["class_list"]   # ['Non_Autistic', 'Autistic']

        aug = ImageDataGenerator(
            rescale=1./255, rotation_range=20,
            width_shift_range=0.1, height_shift_range=0.1,
            horizontal_flip=True, zoom_range=0.15,
            brightness_range=[0.8, 1.2])
        val = ImageDataGenerator(rescale=1./255)

        if fmt == 1:
            train_gen = aug.flow_from_directory(
                os.path.join(d, "train"),
                target_size=(sz, sz), batch_size=bs,
                class_mode="binary",
                classes=cls_list)          # ← FIXED: Non_Autistic=0, Autistic=1
            test_gen = val.flow_from_directory(
                os.path.join(d, "test"),
                target_size=(sz, sz), batch_size=bs,
                class_mode="binary",
                classes=cls_list,          # ← FIXED
                shuffle=False)
        else:
            aug_s = ImageDataGenerator(
                rescale=1./255, rotation_range=20,
                width_shift_range=0.1, height_shift_range=0.1,
                horizontal_flip=True, zoom_range=0.15,
                brightness_range=[0.8, 1.2],
                validation_split=0.2)
            val_s = ImageDataGenerator(rescale=1./255, validation_split=0.2)
            train_gen = aug_s.flow_from_directory(
                d, target_size=(sz, sz), batch_size=bs,
                class_mode="binary",
                classes=cls_list,          # ← FIXED
                subset="training")
            test_gen = val_s.flow_from_directory(
                d, target_size=(sz, sz), batch_size=bs,
                class_mode="binary",
                classes=cls_list,          # ← FIXED
                subset="validation", shuffle=False)

        return train_gen, test_gen

    def _train(self):
        if not app_state.get("data_prepared"):
            messagebox.showerror("Error", "Prepare data first."); return
        if not app_state["models"]:
            messagebox.showerror("Error", "Build models first."); return
        try: import_ml()
        except Exception as e:
            log(str(e), "ERR", self.train_log); return

        self._stop_flag = False
        epochs = app_state["epochs"]

        log("Creating data generators …", "STEP", self.train_log)
        try:
            train_gen, test_gen = self._make_generators()
        except Exception as e:
            log(f"Generator error: {e}", "ERR", self.train_log); return

        # Verify class mapping in log
        log(f"✓ Class indices: {train_gen.class_indices}", "OK", self.train_log)
        log(f"  Non_Autistic=0  Autistic=1  ← CORRECT", "OK", self.train_log)
        log(f"  Train: {train_gen.samples}  |  Test: {test_gen.samples}", "INFO", self.train_log)

        for mkey, mname in [("inceptionv3","InceptionV3")]:
            if self._stop_flag: break
            model = app_state["models"][mkey]
            log(f"\n{'─'*50}", "INFO", self.train_log)
            log(f"Training {mname} …", "STEP", self.train_log)
            cbs = [
                tf.keras.callbacks.EarlyStopping(
                    patience=10, restore_best_weights=False),
                tf.keras.callbacks.ReduceLROnPlateau(
                    factor=0.5, patience=3, min_lr=1e-7),
                _make_gui_callback(self, mkey, epochs),
            ]
            hist = model.fit(train_gen, epochs=epochs,
                             validation_data=test_gen,
                             callbacks=cbs, verbose=0)
            app_state["histories"][mkey] = hist.history
            log(f"✓ {mname} done!", "OK", self.train_log)

        app_state["training_done"] = True
        self.status_badge.configure(text="● TRAINED", fg=ACCENT_GREEN)
        log("✓✓ Training complete — go to Evaluation tab.", "OK", self.train_log)

    def _update_train_ui(self, mkey, epoch, total, acc, loss):
        self.epoch_lbl.configure(
            text=f"Epoch: {epoch+1}  /  {total}   [INCEPTIONV3]")
        pct  = acc  * 100
        lpct = max(0.0, 100 - loss * 50)
        self.pr_inc_acc.set(pct); self.pr_inc_loss.set(lpct)
        self.tm_inc.set(f"{pct:.1f}%")

    def _save_models(self):
        if not app_state["models"]:
            messagebox.showerror("Error", "No models to save."); return
        d = filedialog.askdirectory(title="Save Directory")
        if not d: return
        for k, m in app_state["models"].items():
            m.save(os.path.join(d, f"{k}_autism.h5"))
        messagebox.showinfo("Saved", f"Models saved to:\n{d}")

    def _load_models(self):
        try: import_ml()
        except Exception: return
        d = filedialog.askdirectory(title="Models Directory")
        if not d: return
        p = os.path.join(d, "inceptionv3_autism.h5")
        if os.path.exists(p):
            app_state["models"]["inceptionv3"] = tf.keras.models.load_model(p)
            log("Loaded inceptionv3", "OK", self.train_log)
        app_state["training_done"] = True
        self.status_badge.configure(text="● LOADED", fg=ACCENT_BLUE)

    # ══════════════════════════════════════════════════════════════════
    #  TAB 4 — EVALUATION
    # ══════════════════════════════════════════════════════════════════
    def _build_tab_evaluation(self):
        page = self._page("evaluation")
        top  = tk.Frame(page, bg=BG_DARK); top.pack(fill="x", pady=4)

        ctrl = Card(top); ctrl.pack(side="left", fill="y", padx=(0,6))
        SectionTitle(ctrl, "Evaluation").pack(anchor="w", padx=14, pady=(10,8))
        StyledButton(ctrl, "📊  Run Evaluation",
                     command=lambda: threading.Thread(
                         target=self._eval, daemon=True).start(),
                     style="success").pack(padx=14, pady=4, fill="x")
        StyledButton(ctrl, "📋  Export JSON",
                     command=self._export_eval, style="ghost").pack(
            padx=14, pady=(4,14), fill="x")

        mg = Card(top); mg.pack(side="left", fill="both", expand=True)
        SectionTitle(mg, "Metrics — per model + ensemble").pack(
            anchor="w", padx=14, pady=(10,6))
        self._eval_lbl = {}
        grid = tk.Frame(mg, bg=BG_CARD); grid.pack(fill="x", padx=14, pady=(0,10))
        names   = ["InceptionV3"]
        colours = [ACCENT_GREEN]
        metrics = ["Accuracy","Precision","Recall","F1-Score"]
        for ci,(n,c) in enumerate(zip(names,colours)):
            tk.Label(grid, text=n, bg=BG_CARD, fg=c,
                     font=("Consolas",10,"bold")).grid(
                row=0, column=ci+1, padx=8, pady=4)
        for ri,met in enumerate(metrics):
            tk.Label(grid, text=met, bg=BG_CARD, fg=TEXT_MUTED,
                     font=("Consolas",9), width=12, anchor="w").grid(
                row=ri+1, column=0, padx=8, pady=4, sticky="w")
            for ci,(n,c) in enumerate(zip(names,colours)):
                lbl = tk.Label(grid, text="—", bg=BG_CARD, fg=c,
                               font=("Consolas",12,"bold"), width=8)
                lbl.grid(row=ri+1, column=ci+1, padx=8, pady=4)
                self._eval_lbl[(n,met)] = lbl

        lc = Card(page); lc.pack(fill="both", expand=True, pady=4)
        SectionTitle(lc, "Evaluation Log").pack(anchor="w", padx=14, pady=(10,4))
        sf, self.eval_log = self._scrolled_text(lc, 12)
        sf.pack(fill="both", expand=True, padx=14, pady=(0,14))

    def _eval(self):
        if not app_state.get("training_done"):
            messagebox.showerror("Error", "Train models first."); return
        try: import_ml()
        except Exception: return

        log("Building test generator …", "STEP", self.eval_log)
        try:
            _, test_gen = self._make_generators()
        except Exception as e:
            log(f"Generator error: {e}", "ERR", self.eval_log); return

        log(f"✓ Class indices: {test_gen.class_indices}", "OK", self.eval_log)
        log(f"  Non_Autistic=0  Autistic=1  ← CORRECT", "OK", self.eval_log)

        results = {}

        model  = app_state["models"]["inceptionv3"]
        preds  = model.predict(test_gen, verbose=0).flatten()
        binary = (preds > 0.5).astype(int)
        true   = test_gen.classes

        acc  = float((binary == true).mean())
        tp   = int(((binary==1)&(true==1)).sum())
        fp   = int(((binary==1)&(true==0)).sum())
        fn   = int(((binary==0)&(true==1)).sum())
        prec = tp/(tp+fp+1e-8)
        rec  = tp/(tp+fn+1e-8)
        f1   = 2*prec*rec/(prec+rec+1e-8)
        results["InceptionV3"] = dict(Accuracy=acc, Precision=prec,
                                      Recall=rec, F1_Score=f1)
        log(f"InceptionV3  Acc={acc:.4f}  P={prec:.4f}  R={rec:.4f}  F1={f1:.4f}",
            "OK", self.eval_log)

        app_state["evaluation"] = results
        mmap = {"Accuracy":"Accuracy","Precision":"Precision",
                "Recall":"Recall","F1-Score":"F1_Score"}
        for mn in ["InceptionV3"]:
            for ml,mk in mmap.items():
                v = results.get(mn,{}).get(mk,0)
                self._eval_lbl[(mn,ml)].configure(text=f"{v*100:.2f}%")
        self.status_badge.configure(text="● EVALUATED", fg=ACCENT_GOLD)

    def _export_eval(self):
        ev = app_state.get("evaluation")
        if not ev:
            messagebox.showerror("Error","No evaluation data."); return
        p = filedialog.asksaveasfilename(
            defaultextension=".json", filetypes=[("JSON","*.json")])
        if not p: return
        with open(p,"w") as f: json.dump(ev, f, indent=2)
        messagebox.showinfo("Exported", f"Saved to:\n{p}")

    # ══════════════════════════════════════════════════════════════════
    #  TAB 5 — IMAGE PREDICTION
    # ══════════════════════════════════════════════════════════════════
    def _build_tab_prediction(self):
        page  = self._page("prediction")
        left  = tk.Frame(page, bg=BG_DARK)
        left.pack(side="left", fill="both", expand=True, padx=(0,6))
        right = tk.Frame(page, bg=BG_DARK)
        right.pack(side="left", fill="y")

        ic = Card(left); ic.pack(fill="both", expand=True, pady=4)
        SectionTitle(ic, "Image Preview").pack(anchor="w", padx=14, pady=(10,6))
        self.img_lbl = tk.Label(ic, bg=BG_PANEL,
                                text="No image loaded\nClick 'Select Image'",
                                fg=TEXT_MUTED, font=("Consolas",11),
                                width=50, height=18)
        self.img_lbl.pack(padx=14, pady=(0,14), fill="both", expand=True)
        br = tk.Frame(ic, bg=BG_CARD); br.pack(fill="x", padx=14, pady=(0,10))
        StyledButton(br, "🖼  Select Image",
                     command=self._sel_img, style="primary").pack(side="left", padx=4)
        StyledButton(br, "🔍  Predict",
                     command=lambda: threading.Thread(
                         target=self._predict, daemon=True).start(),
                     style="success").pack(side="left", padx=4)
        StyledButton(br, "📂  Batch Folder",
                     command=self._batch, style="ghost").pack(side="left", padx=4)

        rc = Card(right); rc.pack(fill="both", expand=True, pady=4)
        SectionTitle(rc, "Prediction Result").pack(anchor="w", padx=14, pady=(10,6))
        self.pred_lbl = tk.Label(rc, text="—", bg=BG_CARD, fg=TEXT_MUTED,
                                 font=("Consolas",28,"bold"))
        self.pred_lbl.pack(pady=(10,4))
        self.conf_lbl = tk.Label(rc, text="Confidence: —",
                                 bg=BG_CARD, fg=TEXT_MUTED, font=("Consolas",11))
        self.conf_lbl.pack()
        tk.Frame(rc, bg=BORDER_COLOR, height=1).pack(fill="x", padx=14, pady=10)
        self.m_inc_p = MetricBox(rc, "InceptionV3 P(Autistic)", color=ACCENT_GREEN)
        self.m_inc_p.pack(pady=4, padx=14, fill="x")
        tk.Label(rc, text="⚠ Screening tool only.\n   Consult a qualified clinician.",
                 bg=BG_CARD, fg=TEXT_MUTED, font=("Consolas",8),
                 justify="left").pack(anchor="w", padx=14, pady=(10,14))

    def _sel_img(self):
        p = filedialog.askopenfilename(
            filetypes=[("Images","*.jpg *.jpeg *.png *.bmp *.webp")])
        if not p: return
        self._cur_img = p
        try:
            import_ml()
            img = Image.open(p).convert("RGB")
            img.thumbnail((420,320))
            photo = ImageTk.PhotoImage(img)
            self.img_lbl.configure(image=photo, text="")
            self.img_lbl.image = photo
        except Exception as e:
            self.img_lbl.configure(text=f"Preview error:\n{e}")

    def _predict(self):
        if not getattr(self,"_cur_img",None):
            messagebox.showerror("Error","Select an image first."); return
        if not app_state["models"]:
            messagebox.showerror("Error","Build and train models first."); return
        try:
            import_ml()
            sz  = app_state["img_size"]
            img = Image.open(self._cur_img).convert("RGB").resize((sz,sz))
            arr = np.expand_dims(np.array(img)/255.0, 0)
            score = float(
                app_state["models"]["inceptionv3"].predict(arr, verbose=0)[0][0])
            label = "AUTISTIC"   if score >= 0.5 else "NON-AUTISTIC"
            color = ACCENT_RED   if score >= 0.5 else ACCENT_GREEN
            conf  = score        if score >= 0.5 else 1 - score
            self.pred_lbl.configure(text=label, fg=color)
            self.conf_lbl.configure(text=f"Confidence: {conf*100:.1f}%", fg=color)
            self.m_inc_p.set(f"{score*100:.1f}%")
        except Exception as e:
            messagebox.showerror("Prediction Error", str(e))

    def _batch(self):
        d = filedialog.askdirectory(title="Images Folder")
        if not d or not app_state["models"]: return
        try:
            import_ml()
            sz   = app_state["img_size"]
            exts = {".jpg",".jpeg",".png",".bmp",".webp"}
            files= [f for f in Path(d).iterdir() if f.suffix.lower() in exts]
            out  = []
            for fp in files:
                img = Image.open(fp).convert("RGB").resize((sz,sz))
                arr = np.expand_dims(np.array(img)/255.0, 0)
                score = float(app_state["models"]["inceptionv3"].predict(arr,verbose=0)[0][0])
                out.append({"file": fp.name,
                            "label": "Autistic" if score>=0.5 else "Non-Autistic",
                            "score": round(score,4),
                            "confidence": f"{(score if score>=0.5 else 1-score)*100:.1f}%"})
            rp = os.path.join(d,"batch_results.json")
            with open(rp,"w") as f: json.dump(out,f,indent=2)
            messagebox.showinfo("Done",
                f"Processed {len(out)} images.\nResults saved to:\n{rp}")
        except Exception as e:
            messagebox.showerror("Batch Error", str(e))

    # ══════════════════════════════════════════════════════════════════
    #  TAB 6 — MODEL COMPARISON
    # ══════════════════════════════════════════════════════════════════
    def _build_tab_comparison(self):
        page = self._page("comparison")
        top  = tk.Frame(page, bg=BG_DARK); top.pack(fill="x", pady=4)

        ctrl = Card(top); ctrl.pack(side="left", fill="y", padx=(0,6))
        SectionTitle(ctrl, "Comparison").pack(anchor="w", padx=14, pady=(10,8))
        StyledButton(ctrl, "⚖  Compare Models",
                     command=self._compare, style="success").pack(
            padx=14, pady=4, fill="x")
        StyledButton(ctrl, "📋  Export JSON",
                     command=self._export_eval, style="ghost").pack(
            padx=14, pady=(4,14), fill="x")

        tbl = Card(top); tbl.pack(side="left", fill="both", expand=True)
        SectionTitle(tbl, "InceptionV3 Results").pack(
            anchor="w", padx=14, pady=(10,6))
        cols = ("Model","Accuracy","Precision","Recall","F1-Score","Best?")
        self.comp_tree = ttk.Treeview(tbl, columns=cols, show="headings", height=5)
        for c in cols:
            self.comp_tree.heading(c, text=c)
            self.comp_tree.column(c, width=120, anchor="center")
        self.comp_tree.pack(fill="both", expand=True, padx=14, pady=(0,14))

        wc = Card(page); wc.pack(fill="x", pady=4)
        SectionTitle(wc, "Best Model Analysis").pack(anchor="w", padx=14, pady=(10,4))
        self.winner_lbl = tk.Label(wc,
            text="Run 'Compare Models' after evaluation.",
            bg=BG_CARD, fg=TEXT_MUTED, font=("Consolas",11))
        self.winner_lbl.pack(anchor="w", padx=14, pady=(0,14))

        rw = Card(page); rw.pack(fill="both", expand=True, pady=4)
        SectionTitle(rw, "Related Work Benchmark").pack(
            anchor="w", padx=14, pady=(10,6))
        rcols = ("Study","Models","Accuracy","Notes")
        rt = ttk.Treeview(rw, columns=rcols, show="headings", height=6)
        rt.column("Study",    width=200); rt.column("Models",  width=220)
        rt.column("Accuracy", width=100, anchor="center")
        rt.column("Notes",    width=320)
        for c in rcols: rt.heading(c, text=c)
        for row in [
            ("Raj & Masood (2020)", "Random Forest",       "97.05%","Behavioral, adults"),
            ("Vakadkar (2021)",     "Random Forest",       "99.16%","Behavioral, toddlers"),
            ("Omar (2022)",         "Deep Neural Network", "98.68%","High compute, black-box"),
            ("Rahman (2023)",       "RF + XGBoost + DL",   "99.45%","No real-time system"),
            ("Ibrahim (2024)",      "Hybrid CNN-LSTM",     "99.50%","No deployment"),
            ("Our System",          "InceptionV3",         "  —  " ,
             "Real-time · Autistic=1 fixed · Single model"),
        ]: rt.insert("","end", values=row)
        rt.pack(fill="both", expand=True, padx=14, pady=(0,14))

    def _compare(self):
        ev = app_state.get("evaluation")
        if not ev:
            messagebox.showerror("Error","Run evaluation first."); return
        for r in self.comp_tree.get_children():
            self.comp_tree.delete(r)
        best_f1=-1; best_name=""
        for mn in ["InceptionV3"]:
            d   = ev.get(mn,{})
            acc = d.get("Accuracy",0); prec=d.get("Precision",0)
            rec = d.get("Recall",0);   f1  =d.get("F1_Score",0)
            if f1 > best_f1: best_f1=f1; best_name=mn
            self.comp_tree.insert("","end", values=(
                mn, f"{acc*100:.2f}%", f"{prec*100:.2f}%",
                f"{rec*100:.2f}%", f"{f1*100:.2f}%",
                "★ BEST"))
        self.winner_lbl.configure(
            text=f"🏆  Best: {best_name}   F1 = {best_f1*100:.2f}%\n\n"
                 "   Class mapping: Non_Autistic=0  ·  Autistic=1  ✓  (corrected)",
            fg=ACCENT_GOLD)


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = AutismApp()
    app.mainloop()