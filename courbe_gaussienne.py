import numpy as np
import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from scipy.stats import norm
import itertools

# --- Fonctions Excel et graphique ---
def charger_fichier():
    chemin = filedialog.askopenfilename(
        title="Sélectionner un fichier Excel",
        filetypes=[("Excel files", "*.xlsx *.xls")]
    )
    if chemin:
        entry_fichier.delete(0, tk.END)
        entry_fichier.insert(0, chemin)
        try:
            charger_mesures(chemin)
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de lire le fichier Excel:\n{e}")

def charger_mesures(fichier):
    global df
    df = pd.read_excel(fichier)
    for col in ["Measurement", "Desc", "Valeur"]:
        if col not in df.columns:
            raise ValueError(f"La colonne '{col}' est manquante dans le fichier Excel")
    mesures = sorted(df['Measurement'].dropna().unique())
    combo_mesures['values'] = mesures
    if mesures:
        combo_mesures.current(0)
        charger_descs()

def charger_descs(event=None):
    mesure_selectionnee = combo_mesures.get()
    df_filtre = df[df['Measurement'] == mesure_selectionnee]
    descs = sorted(df_filtre['Desc'].dropna().unique())
    listbox_descs.delete(0, tk.END)
    for desc in descs:
        listbox_descs.insert(tk.END, desc)

def generer_graphique():
    mesure_selectionnee = combo_mesures.get()
    indices = listbox_descs.curselection()
    if not indices:
        messagebox.showerror("Erreur", "Veuillez sélectionner au moins une description.")
        return
    descs_selectionnees = [listbox_descs.get(i) for i in indices]

    try:
        low_limit = float(entry_low.get())
        high_limit = float(entry_high.get())
        if low_limit >= high_limit:
            messagebox.showerror("Erreur", "La limite basse doit être inférieure à la limite haute.")
            return
    except ValueError:
        messagebox.showerror("Erreur", "Veuillez saisir des nombres valides pour les limites.")
        return

    df_filtre = df[(df['Measurement'] == mesure_selectionnee) & (df['Desc'].isin(descs_selectionnees))]
    if df_filtre.empty:
        messagebox.showerror("Erreur", "Aucune donnée pour cette sélection.")
        return

    nom_colonne = "Valeur"
    df_valeurs = df_filtre[nom_colonne].dropna().astype(float)
    subset = df_valeurs[(df_valeurs >= low_limit) & (df_valeurs <= high_limit)]
    n = len(subset)
    if n == 0:
        messagebox.showerror("Erreur", "Aucune donnée dans la plage spécifiée.")
        return

    mean = np.mean(subset)
    std = np.std(subset)
    bins = 40
    bin_width = (high_limit - low_limit) / bins
    x = np.linspace(low_limit, high_limit, 500)
    gauss = norm.pdf(x, mean, std) * n * bin_width

    fig.clf()
    ax = fig.add_subplot(111)
    ax.hist(subset, bins=bins, density=False, alpha=0.6, color='skyblue',
            edgecolor='black', label=f"Histogramme ({low_limit}-{high_limit})")
    ax.plot(x, gauss, '--', color='black', linewidth=2, label="Courbe gaussienne ajustée")

    ax.set_title(f"Distribution des temps {low_limit}-{high_limit} s — N={n}")
    ax.set_xlabel("Temps (secondes)")
    ax.set_ylabel("Nombre de valeurs")
    ax.grid(True, linestyle='--', linewidth=0.5)

    title_desc = ', '.join(descs_selectionnees)
    ax.legend(title=f"Mesure: {mesure_selectionnee}\nDesc: {title_desc}", loc='upper right')

    canvas_fig.draw()

# --- Dégradé animé ---
class GradientBackground:
    def __init__(self, canvas, colors, speed=100):
        self.canvas = canvas
        self.colors = itertools.cycle(colors)
        self.current_color = next(self.colors)
        self.next_color = next(self.colors)
        self.step = 0
        self.speed = speed
        self.animate()

    def animate(self):
        r1, g1, b1 = self.canvas.winfo_rgb(self.current_color)
        r2, g2, b2 = self.canvas.winfo_rgb(self.next_color)
        ratio = self.step / 100
        r = int(r1 + (r2 - r1) * ratio) // 256
        g = int(g1 + (g2 - g1) * ratio) // 256
        b = int(b1 + (b2 - b1) * ratio) // 256
        color = f"#{r:02x}{g:02x}{b:02x}"
        self.canvas.configure(bg=color)
        self.step += 2
        if self.step > 100:
            self.step = 0
            self.current_color = self.next_color
            self.next_color = next(self.colors)
        self.canvas.after(self.speed, self.animate)

# --- Interface Tkinter ---
root = tk.Tk()
root.title("Courbe gaussienne")
root.geometry("1000x600")

# Styles
style = ttk.Style()
style.theme_use('clam')
style.configure('TButton', font=('Helvetica', 11, 'bold'), foreground='white', background='#4a7abc')
style.map('TButton', background=[('active', '#36649f')])
style.configure('TCombobox', font=('Helvetica', 11), foreground='#333')

# PanedWindow
main_paned = tk.PanedWindow(root, orient=tk.HORIZONTAL, sashrelief=tk.RAISED)
main_paned.pack(fill=tk.BOTH, expand=True)

# Frame widgets
frame_widgets = tk.Frame(main_paned, bg="#0b1f3f", padx=15, pady=15, relief=tk.RIDGE, bd=2)
main_paned.add(frame_widgets, minsize=350)

canvas_bg = tk.Canvas(frame_widgets, width=350, height=600, highlightthickness=0)
canvas_bg.place(x=0, y=0, relwidth=1, relheight=1)
GradientBackground(canvas_bg, ["#0b1f3f", "#1a2a4a", "#0f3b5b", "#0b1f3f"], speed=80)

# Widgets
label_bg_color = "#0b1f3f"
label_fg_color = "white"
entry_bg_color = "white"
entry_fg_color = "#0b1f3f"
border_color = "#1a73e8"

tk.Label(frame_widgets, text="Fichier Excel:", font=("Helvetica", 12, "bold"),
         bg=label_bg_color, fg=label_fg_color).pack(pady=5)
entry_fichier = tk.Entry(frame_widgets, width=40, font=("Helvetica", 11),
                          bg=entry_bg_color, fg=entry_fg_color, bd=2, relief=tk.GROOVE, highlightthickness=1, highlightbackground=border_color)
entry_fichier.pack(pady=5)
ttk.Button(frame_widgets, text="Parcourir...", command=charger_fichier).pack(pady=5)

tk.Label(frame_widgets, text="Mesure:", font=("Helvetica", 12, "bold"),
         bg=label_bg_color, fg=label_fg_color).pack(pady=5)
combo_mesures = ttk.Combobox(frame_widgets, state="readonly", width=37)
combo_mesures.pack(pady=5)
combo_mesures.bind("<<ComboboxSelected>>", charger_descs)

tk.Label(frame_widgets, text="Descriptions:", font=("Helvetica", 12, "bold"),
         bg=label_bg_color, fg=label_fg_color).pack(pady=5)
listbox_descs = tk.Listbox(frame_widgets, selectmode=tk.MULTIPLE, width=40, height=10,
                           font=("Helvetica", 11), bg=entry_bg_color, fg=entry_fg_color,
                           bd=2, relief=tk.GROOVE, highlightthickness=1, highlightbackground=border_color)
listbox_descs.pack(pady=5)

frame_limits = tk.Frame(frame_widgets, bg=label_bg_color)
frame_limits.pack(pady=10)
tk.Label(frame_limits, text="Low Limit:", font=("Helvetica", 11, "bold"),
         bg=label_bg_color, fg=label_fg_color).grid(row=0, column=0, padx=5)
entry_low = tk.Entry(frame_limits, width=10, font=("Helvetica", 11),
                     bg=entry_bg_color, fg=entry_fg_color, bd=2, relief=tk.GROOVE, highlightthickness=1, highlightbackground=border_color)
entry_low.grid(row=0, column=1, padx=5)
tk.Label(frame_limits, text="High Limit:", font=("Helvetica", 11, "bold"),
         bg=label_bg_color, fg=label_fg_color).grid(row=0, column=2, padx=5)
entry_high = tk.Entry(frame_limits, width=10, font=("Helvetica", 11),
                      bg=entry_bg_color, fg=entry_fg_color, bd=2, relief=tk.GROOVE, highlightthickness=1, highlightbackground=border_color)
entry_high.grid(row=0, column=3, padx=5)

ttk.Button(frame_widgets, text="Générer graphique", command=generer_graphique).pack(pady=10)

# Frame graphique
frame_graph = tk.Frame(main_paned, bg="#f0f4f7")
main_paned.add(frame_graph, minsize=600)

fig = plt.Figure(figsize=(7,5))
canvas_fig = FigureCanvasTkAgg(fig, master=frame_graph)
canvas_fig.get_tk_widget().pack(fill=tk.BOTH, expand=True)

root.mainloop()
