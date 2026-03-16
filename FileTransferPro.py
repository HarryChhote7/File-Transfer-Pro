import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import subprocess
import os
from datetime import datetime

# ─── Theme ───────────────────────────────────────────────────────────────────
BG       = "#0f1117"
SURFACE  = "#1a1d27"
SURFACE2 = "#22263a"
ACCENT   = "#4f8ef7"
ACCENT2  = "#6ee7b7"
TEXT     = "#e8eaf6"
MUTED    = "#6b7280"
SUCCESS  = "#22c55e"
WARNING  = "#f59e0b"
DANGER   = "#ef4444"
BORDER   = "#2d3148"

F_MAIN = ("Segoe UI", 10)
F_BOLD = ("Segoe UI", 10, "bold")
F_H2   = ("Segoe UI", 11, "bold")
F_MONO = ("Consolas", 9)
F_SML  = ("Segoe UI", 8)


class FileTransferPro(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("File Transfer Pro")
        self.geometry("860x700")
        self.minsize(700, 500)
        self.configure(bg=BG)
        self.resizable(True, True)

        self.source_path   = tk.StringVar()
        self.dest_path     = tk.StringVar()
        self.transfer_mode = tk.StringVar(value="folder")
        self.delete_source = tk.BooleanVar(value=False)
        self.restartable   = tk.BooleanVar(value=True)
        self.save_log      = tk.BooleanVar(value=True)
        self.use_threads   = tk.IntVar(value=8)
        self.retry_count   = tk.IntVar(value=3)
        self.running       = False
        self.process       = None

        self._build_ui()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Header - always visible at top
        hdr = tk.Frame(self, bg=SURFACE, pady=12)
        hdr.pack(fill="x", side="top")
        tk.Label(hdr, text="⇄  File Transfer Pro", font=("Segoe UI", 15, "bold"),
                 bg=SURFACE, fg=ACCENT).pack(side="left", padx=20)
        tk.Label(hdr, text="Powered by Robocopy — Windows only",
                 font=F_SML, bg=SURFACE, fg=MUTED).pack(side="left", padx=4)

        # Footer with START button - always visible at bottom
        foot = tk.Frame(self, bg=SURFACE, pady=14)
        foot.pack(fill="x", side="bottom")

        self.stop_btn = tk.Button(
            foot, text="⏹  Stop", font=F_BOLD,
            bg=SURFACE2, fg=DANGER, bd=0, padx=18, pady=10,
            cursor="hand2", command=self._stop_transfer, state="disabled"
        )
        self.stop_btn.pack(side="right", padx=(6, 20))

        self.start_btn = tk.Button(
            foot, text="▶   START TRANSFER", font=("Segoe UI", 11, "bold"),
            bg=ACCENT, fg="#ffffff", bd=0, padx=36, pady=12,
            cursor="hand2", command=self._start_transfer,
            activebackground="#3d7de8", activeforeground="#ffffff"
        )
        self.start_btn.pack(side="right", padx=6)

        tk.Label(foot, text="✔  Original files are NOT deleted unless you tick that option",
                 font=F_SML, bg=SURFACE, fg=MUTED).pack(side="left", padx=20)

        # Scrollable middle area
        wrapper = tk.Frame(self, bg=BG)
        wrapper.pack(fill="both", expand=True)

        canvas = tk.Canvas(wrapper, bg=BG, bd=0, highlightthickness=0)
        scrollbar = tk.Scrollbar(wrapper, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self.scroll_frame = tk.Frame(canvas, bg=BG)
        win_id = canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")

        def _on_frame_resize(e):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_resize(e):
            canvas.itemconfig(win_id, width=e.width)

        self.scroll_frame.bind("<Configure>", _on_frame_resize)
        canvas.bind("<Configure>", _on_canvas_resize)

        def _mousewheel(e):
            canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _mousewheel)

        p = self.scroll_frame
        pad = {"padx": 20}

        # Section 1: Paths
        self._section(p, "1   Select Source & Destination", **pad)
        self._path_row(p, "Source Folder",
                       "The folder you want to copy  (e.g. your 100 GB folder on C: drive)",
                       self.source_path, **pad)
        self._path_row(p, "Destination Folder",
                       "The folder on the other drive where you want to paste it into",
                       self.dest_path, **pad)

        # Section 2: Mode
        self._section(p, "2   What to transfer?", **pad)

        mf = tk.Frame(p, bg=BG)
        mf.pack(fill="x", padx=20, pady=(0, 12))
        mf.columnconfigure(0, weight=1)
        mf.columnconfigure(1, weight=1)

        self._radio_card(mf, "Entire Folder",
            "Copy the source folder with ALL sub-folders and files inside it",
            "folder", self.transfer_mode).grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        self._radio_card(mf, "Files Only (no sub-folders)",
            "Copy only the files directly inside the source — ignores sub-folders",
            "files", self.transfer_mode).grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        # Section 3: Options
        self._section(p, "3   Options", **pad)

        of = tk.Frame(p, bg=BG)
        of.pack(fill="x", padx=20, pady=(0, 12))
        of.columnconfigure(0, weight=1)
        of.columnconfigure(1, weight=1)
        of.columnconfigure(2, weight=1)

        self._check_card(of, "Resume if interrupted",
            "If PC shuts down mid-copy, re-run the app and it will continue where it stopped",
            self.restartable, ACCENT2).grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        self._check_card(of, "Save log file",
            "Saves a full transfer log text file inside the destination folder",
            self.save_log, ACCENT).grid(row=0, column=1, sticky="nsew", padx=(5, 5))

        self._check_card(of, "Delete source after copy",
            "Removes originals ONLY after successful transfer. Leave unchecked to keep originals.",
            self.delete_source, DANGER).grid(row=0, column=2, sticky="nsew", padx=(5, 0))

        # Section 4: Speed sliders
        self._section(p, "4   Speed & Reliability", **pad)

        sf = tk.Frame(p, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        sf.pack(fill="x", padx=20, pady=(0, 12))
        si = tk.Frame(sf, bg=SURFACE, padx=16, pady=14)
        si.pack(fill="x")
        si.columnconfigure(0, weight=1)
        si.columnconfigure(1, weight=1)
        self._slider_row(si, "Parallel threads (speed)", self.use_threads, 1, 16,
            "More = faster. Recommended: 8 for SSD, 4 for HDD.", 0)
        self._slider_row(si, "Retry count on error", self.retry_count, 0, 10,
            "Times to retry a failed file before skipping it.", 1)

        # Section 5: Progress + Log
        self._section(p, "5   Transfer Progress", **pad)

        prog_box = tk.Frame(p, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        prog_box.pack(fill="x", padx=20, pady=(0, 8))
        pb_inner = tk.Frame(prog_box, bg=SURFACE, padx=14, pady=12)
        pb_inner.pack(fill="x")

        self.status_lbl = tk.Label(pb_inner,
                                   text="Ready — fill in the folders above then press  ▶ START TRANSFER",
                                   font=F_BOLD, bg=SURFACE, fg=MUTED)
        self.status_lbl.pack(anchor="w")

        style = ttk.Style()
        style.theme_use("default")
        style.configure("TProgressbar", troughcolor=SURFACE2, background=ACCENT, thickness=7)
        self.progress = ttk.Progressbar(pb_inner, mode="indeterminate")
        self.progress.pack(fill="x", pady=(8, 6))

        self.stats_lbl = tk.Label(pb_inner, text="", font=F_MONO, bg=SURFACE, fg=MUTED)
        self.stats_lbl.pack(anchor="w")

        # Log box
        log_wrap = tk.Frame(p, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        log_wrap.pack(fill="x", padx=20, pady=(0, 24))

        log_hdr = tk.Frame(log_wrap, bg=SURFACE2, padx=12, pady=7)
        log_hdr.pack(fill="x")
        tk.Label(log_hdr, text="Live Log", font=F_BOLD, bg=SURFACE2, fg=TEXT).pack(side="left")
        tk.Button(log_hdr, text="Clear", font=F_SML, bg=SURFACE2, fg=MUTED,
                  bd=0, cursor="hand2", command=self._clear_log).pack(side="right")

        log_inner = tk.Frame(log_wrap, bg="#0a0d14")
        log_inner.pack(fill="x")

        self.log_text = tk.Text(log_inner, bg="#0a0d14", fg=TEXT, font=F_MONO,
                                bd=0, padx=10, pady=8, state="disabled",
                                wrap="word", height=10)
        vsb = tk.Scrollbar(log_inner, command=self.log_text.yview, bg=SURFACE)
        self.log_text.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.log_text.pack(side="left", fill="both", expand=True)

        self.log_text.tag_config("ok",    foreground=SUCCESS)
        self.log_text.tag_config("warn",  foreground=WARNING)
        self.log_text.tag_config("err",   foreground=DANGER)
        self.log_text.tag_config("info",  foreground=ACCENT)
        self.log_text.tag_config("muted", foreground=MUTED)

    # ── Widget helpers ────────────────────────────────────────────────────────
    def _section(self, parent, text, **kw):
        f = tk.Frame(parent, bg=BG)
        f.pack(fill="x", pady=(16, 6), **kw)
        tk.Label(f, text=text, font=F_H2, bg=BG, fg=TEXT).pack(side="left")
        tk.Frame(f, bg=BORDER, height=1).pack(side="left", fill="x",
                                              expand=True, padx=(10, 0), pady=6)

    def _path_row(self, parent, label, hint, var, **kw):
        f = tk.Frame(parent, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        f.pack(fill="x", pady=(0, 8), **kw)
        inner = tk.Frame(f, bg=SURFACE, padx=14, pady=10)
        inner.pack(fill="x")
        tk.Label(inner, text=label, font=F_BOLD, bg=SURFACE, fg=TEXT).pack(anchor="w")
        tk.Label(inner, text=hint, font=F_SML, bg=SURFACE, fg=MUTED).pack(anchor="w")
        row = tk.Frame(inner, bg=SURFACE)
        row.pack(fill="x", pady=(8, 0))
        entry = tk.Entry(row, textvariable=var, font=F_MONO, bg="#0a0d14",
                         fg=TEXT, bd=0, insertbackground=TEXT, relief="flat")
        entry.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 10))
        tk.Button(row, text="  Browse…  ", font=F_MAIN, bg=ACCENT, fg="#fff",
                  bd=0, padx=10, pady=6, cursor="hand2", relief="flat",
                  command=lambda v=var: self._browse(v)).pack(side="right")

    def _radio_card(self, parent, title, desc, value, var):
        f = tk.Frame(parent, bg=SURFACE, highlightbackground=BORDER,
                     highlightthickness=1, cursor="hand2")
        inner = tk.Frame(f, bg=SURFACE, padx=14, pady=12)
        inner.pack(fill="both", expand=True)
        top = tk.Frame(inner, bg=SURFACE)
        top.pack(fill="x")
        tk.Radiobutton(top, variable=var, value=value, bg=SURFACE,
                       activebackground=SURFACE, selectcolor=SURFACE2,
                       fg=ACCENT, cursor="hand2").pack(side="left")
        tk.Label(top, text=title, font=F_BOLD, bg=SURFACE, fg=TEXT).pack(side="left")
        tk.Label(inner, text=desc, font=F_SML, bg=SURFACE, fg=MUTED,
                 wraplength=280, justify="left").pack(anchor="w", pady=(5, 0))
        for w in [f, inner, top]:
            w.bind("<Button-1>", lambda e, v=value: var.set(v))
        return f

    def _check_card(self, parent, title, desc, var, color=ACCENT):
        f = tk.Frame(parent, bg=SURFACE, highlightbackground=BORDER,
                     highlightthickness=1, cursor="hand2")
        inner = tk.Frame(f, bg=SURFACE, padx=14, pady=12)
        inner.pack(fill="both", expand=True)
        top = tk.Frame(inner, bg=SURFACE)
        top.pack(fill="x")
        tk.Checkbutton(top, variable=var, bg=SURFACE,
                       activebackground=SURFACE, selectcolor=SURFACE2,
                       fg=color, cursor="hand2").pack(side="left")
        tk.Label(top, text=title, font=F_BOLD, bg=SURFACE, fg=TEXT).pack(side="left")
        tk.Label(inner, text=desc, font=F_SML, bg=SURFACE, fg=MUTED,
                 wraplength=200, justify="left").pack(anchor="w", pady=(5, 0))
        for w in [f, inner, top]:
            w.bind("<Button-1>", lambda e: var.set(not var.get()))
        return f

    def _slider_row(self, parent, label, var, mn, mx, hint, col):
        f = tk.Frame(parent, bg=SURFACE)
        f.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 20, 0))
        tk.Label(f, text=label, font=F_BOLD, bg=SURFACE, fg=TEXT).pack(anchor="w")
        tk.Label(f, text=hint, font=F_SML, bg=SURFACE, fg=MUTED).pack(anchor="w")
        row = tk.Frame(f, bg=SURFACE)
        row.pack(fill="x", pady=(4, 0))
        val_lbl = tk.Label(row, text=str(var.get()), font=F_BOLD,
                           bg=SURFACE, fg=ACCENT, width=3)
        val_lbl.pack(side="right")
        def _upd(v):
            val_lbl.configure(text=str(int(float(v))))
        tk.Scale(row, variable=var, from_=mn, to=mx, orient="horizontal",
                 bg=SURFACE, fg=TEXT, troughcolor=SURFACE2, highlightthickness=0,
                 sliderrelief="flat", bd=0, showvalue=False,
                 command=_upd).pack(side="left", fill="x", expand=True)

    # ── Actions ───────────────────────────────────────────────────────────────
    def _browse(self, var):
        path = filedialog.askdirectory(title="Select Folder")
        if path:
            var.set(path)

    def _clear_log(self):
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def _log(self, msg, tag="info"):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"[{ts}]  {msg}\n", tag)
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _set_status(self, text, color=TEXT):
        self.status_lbl.configure(text=text, fg=color)

    def _start_transfer(self):
        src = self.source_path.get().strip()
        dst = self.dest_path.get().strip()

        if not src or not dst:
            messagebox.showerror("Missing paths",
                "Please select both a Source folder and a Destination folder first.")
            return
        if not os.path.exists(src):
            messagebox.showerror("Invalid source",
                f"Source folder does not exist:\n{src}")
            return
        if not os.path.exists(dst):
            try:
                os.makedirs(dst)
                self._log(f"Created destination: {dst}", "warn")
            except Exception as e:
                messagebox.showerror("Error", f"Cannot create destination:\n{e}")
                return
        if os.path.normpath(src) == os.path.normpath(dst):
            messagebox.showerror("Same folder",
                "Source and destination cannot be the same folder.")
            return

        self.running = True
        self.start_btn.configure(state="disabled", bg="#555")
        self.stop_btn.configure(state="normal")
        self.progress.start(12)
        self._set_status("⏳  Transfer in progress…", ACCENT)
        self._log("═" * 55, "muted")
        self._log("Transfer started", "info")
        self._log(f"From : {src}", "muted")
        self._log(f"To   : {dst}", "muted")
        mode_str = ("Entire folder (all sub-folders)"
                    if self.transfer_mode.get() == "folder"
                    else "Files only (no sub-folders)")
        self._log(f"Mode : {mode_str}", "muted")
        self._log(f"Delete source: {'YES ⚠' if self.delete_source.get() else 'No (safe)'}",
                  "warn" if self.delete_source.get() else "muted")
        self._log("═" * 55, "muted")

        threading.Thread(target=self._run_transfer,
                         args=(src, dst), daemon=True).start()

    def _run_transfer(self, src, dst):
        try:
            mode = self.transfer_mode.get()
            if mode == "folder":
                folder_name = os.path.basename(src.rstrip("/\\"))
                actual_dst  = os.path.join(dst, folder_name)
                cmd = ["robocopy", src, actual_dst, "/E"]
            else:
                cmd = ["robocopy", src, dst]

            cmd += [f"/MT:{int(self.use_threads.get())}",
                    f"/R:{int(self.retry_count.get())}",
                    "/W:5"]

            if self.restartable.get():
                cmd += ["/Z"]
            if self.delete_source.get():
                cmd += ["/MOVE"]
            if self.save_log.get():
                log_path = os.path.join(
                    dst,
                    f"transfer_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
                cmd += [f"/LOG:{log_path}"]
                self.after(0, self._log, f"Log → {log_path}", "muted")

            self.after(0, self._log, "CMD: " + " ".join(cmd), "muted")

            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            )

            copied = skipped = failed = 0
            for line in self.process.stdout:
                line = line.rstrip()
                if not line:
                    continue
                ll  = line.lower()
                tag = "info"
                if "error" in ll or "failed" in ll:
                    tag = "err";   failed  += 1
                elif "new file" in ll or "newer" in ll:
                    tag = "ok";    copied  += 1
                elif "same" in ll or "skip" in ll:
                    tag = "muted"; skipped += 1
                elif "100%" in line:
                    tag = "ok"
                self.after(0, self._log, line, tag)
                self.after(0, self.stats_lbl.configure,
                           {"text": f"Copied: {copied}   Skipped: {skipped}   Errors: {failed}"})

            self.process.wait()
            self.after(0, self._transfer_done,
                       self.process.returncode <= 7, copied, skipped, failed)

        except FileNotFoundError:
            self.after(0, self._log, "robocopy not found — Windows only.", "err")
            self.after(0, self._transfer_done, False, 0, 0, 1)
        except Exception as e:
            self.after(0, self._log, f"Error: {e}", "err")
            self.after(0, self._transfer_done, False, 0, 0, 1)

    def _transfer_done(self, success, copied, skipped, failed):
        self.running = False
        self.process = None
        self.progress.stop()
        self.start_btn.configure(state="normal", bg=ACCENT)
        self.stop_btn.configure(state="disabled")
        if success:
            self._set_status("✅  Transfer complete!", SUCCESS)
            self._log("═" * 55, "muted")
            self._log(f"Done!  Copied: {copied}   Skipped: {skipped}   Errors: {failed}", "ok")
            messagebox.showinfo("Done!",
                f"Transfer finished!\n\nCopied : {copied} files\n"
                f"Skipped: {skipped} files\nErrors : {failed} files\n\n"
                f"Your original files were NOT deleted.")
        else:
            self._set_status("❌  Stopped or failed — see log.", DANGER)
            self._log("Transfer ended. Check log for details.", "err")

    def _stop_transfer(self):
        if self.process:
            self.process.terminate()
            self._log("Stopped by user.", "warn")
        self._transfer_done(False, 0, 0, 0)


if __name__ == "__main__":
    app = FileTransferPro()
    app.mainloop()
