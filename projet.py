#!/usr/bin/env python3
"""
╔══════════════════════════════════════╗
║     ✅  Gestionnaire de Tâches       ║
║      Interface Tkinter + SQLite      ║
╚══════════════════════════════════════╝
"""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# ═══════════════════════════════════════════════
#  THÈME
# ═══════════════════════════════════════════════
BG0     = "#0d1117"
BG1     = "#161b22"
BG2     = "#21262d"
BG3     = "#30363d"
BORDER  = "#30363d"
TEXT1   = "#e6edf3"
TEXT2   = "#8b949e"
ACCENT  = "#58a6ff"
GREEN   = "#3fb950"
ORANGE  = "#d29922"
RED     = "#f85149"
GREEN_D = "#1a3a24"
ORANGE_D= "#3a2e10"
RED_D   = "#3a1515"

PRIORITY_COLOR = {"haute": RED, "normale": ORANGE, "basse": GREEN}
PRIORITY_BG    = {"haute": RED_D, "normale": ORANGE_D, "basse": GREEN_D}
PRIORITY_LABEL = {"haute": "▲ HAUTE", "normale": "● NORM.", "basse": "▼ BASSE"}

# ═══════════════════════════════════════════════
#  BASE DE DONNÉES
# ═══════════════════════════════════════════════
DB_FILE = "tasks.db"

def init_db():
    with sqlite3.connect(DB_FILE) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            title    TEXT NOT NULL,
            priority TEXT DEFAULT 'normale',
            status   TEXT DEFAULT 'en cours',
            created  TEXT NOT NULL
        )""")

def get_tasks(filtre=None):
    order = "CASE priority WHEN 'haute' THEN 1 WHEN 'normale' THEN 2 ELSE 3 END, id"
    with sqlite3.connect(DB_FILE) as c:
        if filtre == "en cours":
            return c.execute(f"SELECT * FROM tasks WHERE status='en cours' ORDER BY {order}").fetchall()
        if filtre == "terminée":
            return c.execute("SELECT * FROM tasks WHERE status='terminée' ORDER BY id DESC").fetchall()
        return c.execute(f"SELECT * FROM tasks ORDER BY {order}").fetchall()

def add_task(title, priority):
    with sqlite3.connect(DB_FILE) as c:
        c.execute("INSERT INTO tasks (title,priority,status,created) VALUES(?,?,'en cours',?)",
                  (title, priority, datetime.now().strftime("%d/%m/%Y %H:%M")))

def set_status(tid, status):
    with sqlite3.connect(DB_FILE) as c:
        return c.execute("UPDATE tasks SET status=? WHERE id=?", (status, tid)).rowcount > 0

def edit_task(tid, title, priority):
    with sqlite3.connect(DB_FILE) as c:
        return c.execute("UPDATE tasks SET title=?, priority=? WHERE id=?", (title, priority, tid)).rowcount > 0

def delete_task(tid):
    with sqlite3.connect(DB_FILE) as c:
        return c.execute("DELETE FROM tasks WHERE id=?", (tid,)).rowcount > 0

def get_stats():
    with sqlite3.connect(DB_FILE) as c:
        total  = c.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        done   = c.execute("SELECT COUNT(*) FROM tasks WHERE status='terminée'").fetchone()[0]
        urgent = c.execute("SELECT COUNT(*) FROM tasks WHERE priority='haute' AND status='en cours'").fetchone()[0]
    return total, done, urgent

# ═══════════════════════════════════════════════
#  WIDGET — BOUTON MODERNE
# ═══════════════════════════════════════════════
class FlatButton(tk.Label):
    def __init__(self, parent, text, command, bg=BG2, fg=TEXT1,
                 hover_bg=BG3, font_size=11, padx=16, pady=7, **kw):
        super().__init__(parent, text=text, bg=bg, fg=fg,
                         font=("Segoe UI", font_size), cursor="hand2",
                         padx=padx, pady=pady, **kw)
        self._bg = bg; self._hover = hover_bg; self._cmd = command
        self.bind("<Enter>",    lambda e: self.config(bg=hover_bg))
        self.bind("<Leave>",    lambda e: self.config(bg=bg))
        self.bind("<Button-1>", lambda e: command())

# ═══════════════════════════════════════════════
#  DIALOG — Ajouter / Modifier
# ═══════════════════════════════════════════════
class TaskDialog(tk.Toplevel):
    def __init__(self, parent, title="Ajouter une tâche",
                 init_title="", init_priority="normale"):
        super().__init__(parent)
        self.result = None
        self.title(title)
        self.configure(bg=BG1)
        self.resizable(False, False)
        self.grab_set()

        # Centrage
        self.update_idletasks()
        pw = parent.winfo_rootx() + parent.winfo_width() // 2
        ph = parent.winfo_rooty() + parent.winfo_height() // 2
        self.geometry(f"420x230+{pw-210}+{ph-115}")

        # ── Titre de la dialog
        tk.Label(self, text=title, font=("Segoe UI", 13, "bold"),
                 bg=BG1, fg=TEXT1).pack(pady=(20, 4))
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=20)

        body = tk.Frame(self, bg=BG1)
        body.pack(fill="both", expand=True, padx=24, pady=16)

        # Champ titre
        tk.Label(body, text="TITRE", font=("Segoe UI", 8, "bold"),
                 bg=BG1, fg=TEXT2).pack(anchor="w")
        self.entry = tk.Entry(body, font=("Segoe UI", 12), bg=BG2,
                              fg=TEXT1, insertbackground=TEXT1, relief="flat",
                              bd=0, highlightthickness=1,
                              highlightbackground=BORDER,
                              highlightcolor=ACCENT)
        self.entry.pack(fill="x", ipady=7, pady=(4, 12))
        self.entry.insert(0, init_title)
        self.entry.focus()

        # Priorité
        tk.Label(body, text="PRIORITÉ", font=("Segoe UI", 8, "bold"),
                 bg=BG1, fg=TEXT2).pack(anchor="w")
        self.prio_var = tk.StringVar(value=init_priority)
        pf = tk.Frame(body, bg=BG1)
        pf.pack(fill="x", pady=(4, 0))
        for val, label, color in [("haute","▲ Haute",RED),
                                   ("normale","● Normale",ORANGE),
                                   ("basse","▼ Basse",GREEN)]:
            tk.Radiobutton(pf, text=label, variable=self.prio_var, value=val,
                           font=("Segoe UI", 10), bg=BG1, fg=color,
                           activebackground=BG1, activeforeground=color,
                           selectcolor=BG2, indicatoron=1).pack(side="left", padx=(0,16))

        # Boutons
        bf = tk.Frame(self, bg=BG1)
        bf.pack(fill="x", padx=24, pady=(0, 18))
        FlatButton(bf, "Annuler", self.destroy, bg=BG2, fg=TEXT2,
                   hover_bg=BG3).pack(side="right", padx=(8,0))
        FlatButton(bf, "  Confirmer  ", self._confirm,
                   bg=ACCENT, fg=BG0, hover_bg="#79b8ff", font_size=11).pack(side="right")
        self.entry.bind("<Return>", lambda e: self._confirm())

    def _confirm(self):
        t = self.entry.get().strip()
        if not t:
            self.entry.config(highlightbackground=RED)
            return
        self.result = (t, self.prio_var.get())
        self.destroy()

# ═══════════════════════════════════════════════
#  APPLICATION PRINCIPALE
# ═══════════════════════════════════════════════
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("✅ Gestionnaire de Tâches")
        self.geometry("860x580")
        self.minsize(640, 460)
        self.configure(bg=BG0)

        init_db()
        self._filtre = None
        self._build()
        self.refresh()

    # ─── CONSTRUCTION UI ────────────────────────
    def _build(self):
        self._build_header()
        self._build_toolbar()
        self._build_tree()
        self._build_statusbar()

    def _build_header(self):
        h = tk.Frame(self, bg=BG1, pady=0)
        h.pack(fill="x")

        inner = tk.Frame(h, bg=BG1)
        inner.pack(fill="x", padx=24, pady=14)

        tk.Label(inner, text="✅  Gestionnaire de Tâches",
                 font=("Segoe UI", 16, "bold"),
                 bg=BG1, fg=TEXT1).pack(side="left")

        # Statistiques rapides
        self.stat_frame = tk.Frame(inner, bg=BG1)
        self.stat_frame.pack(side="right")

        self._stat_total  = self._stat_pill(self.stat_frame, "0 tâches",  TEXT2)
        self._stat_cours  = self._stat_pill(self.stat_frame, "0 en cours", ORANGE)
        self._stat_done   = self._stat_pill(self.stat_frame, "0 terminées", GREEN)
        self._stat_urgent = self._stat_pill(self.stat_frame, "0 urgentes",  RED)

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

    def _stat_pill(self, parent, text, color):
        lbl = tk.Label(parent, text=text, font=("Segoe UI", 9),
                       bg=BG2, fg=color, padx=10, pady=4,
                       relief="flat")
        lbl.pack(side="left", padx=3)
        return lbl

    def _build_toolbar(self):
        bar = tk.Frame(self, bg=BG0, pady=12, padx=20)
        bar.pack(fill="x")

        # Bouton Ajouter (proéminent)
        FlatButton(bar, "＋  Ajouter", self.cmd_add,
                   bg=ACCENT, fg=BG0, hover_bg="#79b8ff",
                   font_size=11).pack(side="left", padx=(0, 6))

        tk.Frame(bar, bg=BORDER, width=1).pack(side="left", fill="y", padx=8)

        FlatButton(bar, "✔  Terminée",   self.cmd_done,   bg=BG2, fg=GREEN,  hover_bg=BG3).pack(side="left", padx=2)
        FlatButton(bar, "↩  En cours",   self.cmd_pending, bg=BG2, fg=ORANGE, hover_bg=BG3).pack(side="left", padx=2)
        FlatButton(bar, "✎  Modifier",   self.cmd_edit,   bg=BG2, fg=ACCENT,  hover_bg=BG3).pack(side="left", padx=2)
        FlatButton(bar, "🗑  Supprimer", self.cmd_delete, bg=BG2, fg=RED,     hover_bg=BG3).pack(side="left", padx=2)

        tk.Frame(bar, bg=BORDER, width=1).pack(side="left", fill="y", padx=8)

        # Filtres
        tk.Label(bar, text="Afficher :", font=("Segoe UI", 9),
                 bg=BG0, fg=TEXT2).pack(side="left", padx=(0,6))

        self._fvar = tk.StringVar(value="Toutes")
        for label, val in [("Toutes", None), ("En cours", "en cours"), ("Terminées", "terminée")]:
            tk.Radiobutton(bar, text=label, variable=self._fvar, value=label,
                           font=("Segoe UI", 9), bg=BG0, fg=TEXT2,
                           activebackground=BG0, activeforeground=ACCENT,
                           selectcolor=BG0, indicatoron=0,
                           relief="flat", padx=10, pady=5, cursor="hand2",
                           command=lambda v=val, l=label: self._set_filter(v, l)
                           ).pack(side="left", padx=2)

    def _build_tree(self):
        outer = tk.Frame(self, bg=BG0, padx=20)
        outer.pack(fill="both", expand=True)

        # Style Treeview
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("T.Treeview",
                        background=BG1, foreground=TEXT1,
                        fieldbackground=BG1, rowheight=38,
                        font=("Segoe UI", 10), borderwidth=0)
        style.configure("T.Treeview.Heading",
                        background=BG2, foreground=TEXT2,
                        font=("Segoe UI", 9, "bold"), relief="flat",
                        padding=(8, 6))
        style.map("T.Treeview",
                  background=[("selected", BG3)],
                  foreground=[("selected", ACCENT)])
        style.layout("T.Treeview", [("T.Treeview.treearea", {"sticky": "nswe"})])

        cols = ("id", "title", "priority", "status", "created")
        self.tree = ttk.Treeview(outer, columns=cols, show="headings",
                                 style="T.Treeview", selectmode="browse")

        self.tree.heading("id",       text="#",         anchor="center")
        self.tree.heading("title",    text="TITRE",     anchor="w")
        self.tree.heading("priority", text="PRIORITÉ",  anchor="center")
        self.tree.heading("status",   text="STATUT",    anchor="center")
        self.tree.heading("created",  text="CRÉÉE LE",  anchor="center")

        self.tree.column("id",       width=44,  minwidth=44,  anchor="center")
        self.tree.column("title",    width=360, minwidth=200, anchor="w")
        self.tree.column("priority", width=100, minwidth=80,  anchor="center")
        self.tree.column("status",   width=120, minwidth=90,  anchor="center")
        self.tree.column("created",  width=130, minwidth=100, anchor="center")

        # Scrollbar
        sb = ttk.Scrollbar(outer, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        # Double-clic pour modifier
        self.tree.bind("<Double-1>", lambda e: self.cmd_edit())

        # Tags couleur
        self.tree.tag_configure("done",    foreground=TEXT2)
        self.tree.tag_configure("haute",   foreground=RED)
        self.tree.tag_configure("normale", foreground=TEXT1)
        self.tree.tag_configure("basse",   foreground=GREEN)

    def _build_statusbar(self):
        sb = tk.Frame(self, bg=BG2, pady=6)
        sb.pack(fill="x", side="bottom")
        tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", side="top")
        self._status_lbl = tk.Label(sb, text="", font=("Segoe UI", 9),
                                    bg=BG2, fg=TEXT2)
        self._status_lbl.pack(side="left", padx=16)

        tk.Label(sb, text="SQLite · tasks.db",
                 font=("Segoe UI", 9), bg=BG2, fg=BG3).pack(side="right", padx=16)

    # ─── REFRESH ────────────────────────────────
    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        tasks = get_tasks(self._filtre)
        for t in tasks:
            tid, title, priority, status, created = t
            p_text = PRIORITY_LABEL.get(priority, priority)
            s_text = "✔  Terminée" if status == "terminée" else "⏳ En cours"
            tag    = "done" if status == "terminée" else priority
            self.tree.insert("", "end",
                             values=(tid, title, p_text, s_text, created),
                             tags=(tag,))

        # Statistiques
        total, done, urgent = get_stats()
        en_cours = total - done
        self._stat_total.config( text=f"{total} tâche{'s' if total>1 else ''}")
        self._stat_cours.config( text=f"{en_cours} en cours")
        self._stat_done.config(  text=f"{done} terminée{'s' if done>1 else ''}")
        self._stat_urgent.config(text=f"{urgent} urgente{'s' if urgent>1 else ''}")

        shown = len(tasks)
        self._status_lbl.config(text=f"{shown} tâche{'s' if shown>1 else ''} affichée{'s' if shown>1 else ''}")

    def _set_filter(self, val, label):
        self._filtre = val
        self._fvar.set(label)
        self.refresh()

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Sélection", "Sélectionnez d'abord une tâche.", parent=self)
            return None
        return self.tree.item(sel[0])["values"][0]

    # ─── COMMANDES ──────────────────────────────
    def cmd_add(self):
        dlg = TaskDialog(self, "Ajouter une tâche")
        self.wait_window(dlg)
        if dlg.result:
            add_task(*dlg.result)
            self.refresh()
            self._status_lbl.config(text=f"✔  Tâche « {dlg.result[0]} » ajoutée.")

    def cmd_edit(self):
        tid = self._selected_id()
        if tid is None:
            return
        # Récupère les valeurs actuelles depuis le tree
        sel  = self.tree.selection()[0]
        vals = self.tree.item(sel)["values"]
        # Retrouve la priorité réelle en DB
        with sqlite3.connect(DB_FILE) as c:
            row = c.execute("SELECT title, priority FROM tasks WHERE id=?", (tid,)).fetchone()
        if not row:
            return
        dlg = TaskDialog(self, "Modifier la tâche", init_title=row[0], init_priority=row[1])
        self.wait_window(dlg)
        if dlg.result:
            edit_task(tid, *dlg.result)
            self.refresh()
            self._status_lbl.config(text=f"✔  Tâche [{tid}] mise à jour.")

    def cmd_done(self):
        tid = self._selected_id()
        if tid and set_status(tid, "terminée"):
            self.refresh()
            self._status_lbl.config(text=f"✔  Tâche [{tid}] marquée terminée.")

    def cmd_pending(self):
        tid = self._selected_id()
        if tid and set_status(tid, "en cours"):
            self.refresh()
            self._status_lbl.config(text=f"↩  Tâche [{tid}] remise en cours.")

    def cmd_delete(self):
        tid = self._selected_id()
        if tid is None:
            return
        if messagebox.askyesno("Confirmer", f"Supprimer la tâche [{tid}] ?", parent=self):
            delete_task(tid)
            self.refresh()
            self._status_lbl.config(text=f"🗑  Tâche [{tid}] supprimée.")

# ═══════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════
if __name__ == "__main__":
    app = App()
    app.mainloop()