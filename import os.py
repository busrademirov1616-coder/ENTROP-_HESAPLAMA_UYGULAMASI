import os
import math
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import wmi
from datetime import datetime

class CyberEntropyStation:
    def __init__(self, root):
        self.root = root
        self.root.title("NEON FORENSIC: Ultra Entropy v5.0")
        self.root.geometry("1350x850")
        
        # --- DOĞRU RENK PALETİ (Hatasız 6 Haneli Kodlar) ---
        self.bg_main = "#0F0C29"       # Çok Koyu Lacivert
        self.bg_panel = "#1B2844"      # Panel Rengi
        self.accent_neon = "#FF0000"   # Neon Pembe (Vurgu)
        self.accent_blue = "#00F2FE"   # Turkuaz Mavi
        self.text_glow = "#4ECCA3"     # Yeşilimsi Parlama

        self.root.configure(bg=self.bg_main)
        self.c = wmi.WMI()

        # --- MODERN STİL AYARLARI ---
        style = ttk.Style()
        style.theme_use("clam")
        
        style.configure("Treeview", 
                        background=self.bg_panel, 
                        foreground=self.accent_blue, 
                        fieldbackground=self.bg_panel, 
                        rowheight=35, 
                        font=("Segoe UI", 10))
        
        style.configure("Treeview.Heading", 
                        background="#24243E", 
                        foreground=self.accent_neon, 
                        font=("Segoe UI", 11, "bold"))
        
        style.map("Treeview", background=[('selected', self.accent_neon)], foreground=[('selected', 'white')])

        # --- ÜST PANEL ---
        self.top_frame = tk.Frame(root, bg=self.bg_main, pady=15)
        self.top_frame.pack(fill="x", padx=20)

        self.info_frame = tk.LabelFrame(self.top_frame, text=" 🖥️ CİHAZ BİLGİLERİ ", fg=self.accent_neon, 
                                        bg=self.bg_main, font=("Arial", 10, "bold"), padx=15, pady=10)
        self.info_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        self.device_lbl = tk.Label(self.info_frame, text="Lütfen cihaz/klasör seçin...", 
                                   fg="white", bg=self.bg_main, justify="left", font=("Consolas", 10))
        self.device_lbl.pack(fill="both")

        self.ctrl_frame = tk.LabelFrame(self.top_frame, text=" ⚙️ KONTROL MERKEZİ ", fg=self.accent_neon, 
                                        bg=self.bg_main, font=("Arial", 10, "bold"), padx=15, pady=10)
        self.ctrl_frame.pack(side="right", fill="both", padx=5)

        tk.Button(self.ctrl_frame, text="USB TARA", command=self.scan_usb, bg=self.accent_blue, 
                  fg="black", font=("Arial", 9, "bold"), width=12).grid(row=0, column=0, padx=5, pady=5)
        
        tk.Button(self.ctrl_frame, text="KLASÖR SEÇ", command=self.browse_folder, bg=self.accent_neon, 
                  fg="white", font=("Arial", 9, "bold"), width=12).grid(row=0, column=1, padx=5, pady=5)

        # --- ANALİZ BUTONU ---
        self.btn_run = tk.Button(root, text="ENTROPİ ANALİZİ BAŞLAT", command=self.start_analysis, 
                                 bg="#7117EA", fg="white", font=('Arial', 12, 'bold'), height=2, 
                                 relief="flat", activebackground="#D321EA")
        self.btn_run.pack(pady=10, fill="x", padx=25)

        self.progress = ttk.Progressbar(root, mode="determinate")
        self.progress.pack(fill="x", padx=25, pady=5)

        # --- ANA GÖVDE ---
        self.main_body = tk.Frame(root, bg=self.bg_main)
        self.main_body.pack(fill="both", expand=True, padx=20, pady=10)

        self.tree_frame = tk.Frame(self.main_body, bg=self.bg_main)
        self.tree_frame.pack(side="left", fill="both", expand=True)

        columns = ("entropy", "status", "size", "type")
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show="tree headings")
        self.tree.heading("#0", text="DOSYA ADI")
        self.tree.heading("entropy", text="ENTROPİ")
        self.tree.heading("status", text="DURUM")
        self.tree.heading("size", text="BOYUT")
        self.tree.heading("type", text="UZANTI")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # --- DÜZELTİLEN ÖN İZLEME PANELİ ---
        self.preview_frame = tk.LabelFrame(self.main_body, text=" 📄 CANLI ÖN İZLEME ", fg=self.text_glow, 
                                          bg=self.bg_panel, font=("Arial", 10, "bold"), width=400)
        self.preview_frame.pack(side="right", fill="both", padx=10)
        self.preview_frame.pack_propagate(False)

        # Burada renk kodu hatası giderildi (bg ve fg değerleri düzeltildi)
        self.preview_text = tk.Text(self.preview_frame, bg="#0A0A12", fg=self.text_glow, 
                                   font=("Consolas", 10), padx=10, pady=10, border=0, insertbackground="white")
        self.preview_text.pack(fill="both", expand=True)

        self.current_path = ""
        self.scan_usb()

    def entropi_hesaplama(self, path):
        try:
            if not os.path.isfile(path): return None
            with open(path, "rb") as f:
                data = f.read()
            if not data: return 0.0
            occ = [0] * 256
            for b in data: occ[b] += 1
            ent = 0
            for c in occ:
                if c > 0:
                    p = float(c) / len(data)
                    ent -= p * math.log(p, 2)
            return round(ent, 4)
        except: return None

    def get_status_color(self, e):
        if e is None: return " Hata"
        if e < 3.9: return " Düzenli"
        if e < 6.9: return " Metin"
        return " Şifreli/Sıkıştırılmış"

    def scan_usb(self):
        txt = "USB DURUMU:\n"
        found = False
        try:
            for disk in self.c.Win32_DiskDrive(InterfaceType="USB"):
                found = True
                txt += f"• {disk.Caption}\n"
                for part in disk.associators("Win32_DiskDriveToDiskPartition"):
                    for log in part.associators("Win32_LogicalDiskToPartition"):
                        self.current_path = log.DeviceID + "\\"
            self.device_lbl.config(text=txt if found else "Cihaz seçin.")
        except: pass

    def browse_folder(self):
        p = filedialog.askdirectory()
        if p:
            self.current_path = p
            self.device_lbl.config(text=f"📂 Klasör:\n{p}")

    def on_select(self, event):
        if not self.tree.selection(): return
        name = self.tree.item(self.tree.selection()[0], "text")
        path = os.path.join(self.current_path, name)
        self.preview_text.delete("1.0", tk.END)
        try:
            if os.path.getsize(path) < 1024*300:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    self.preview_text.insert(tk.END, f.read(3000))
        except: pass

    def start_analysis(self):
        if not self.current_path: return
        threading.Thread(target=self.run_process, daemon=True).start()

    def run_process(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        files = [os.path.join(r, f) for r, d, fls in os.walk(self.current_path) for f in fls]
        for i, f in enumerate(files):
            ent = self.entropi_hesaplama(f)
            stat = self.get_status_color(ent)
            sz = f"{os.path.getsize(f)/1024:.1f} KB"
            rel = os.path.relpath(f, self.current_path)
            self.tree.insert("", "end", text=rel, values=(ent, stat, sz, os.path.splitext(f)[1].upper()))
            self.progress['value'] = ((i+1)/len(files))*100

if __name__ == "__main__":
    root = tk.Tk()
    app = CyberEntropyStation(root)
    root.mainloop()