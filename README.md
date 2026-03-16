# ⇄ File Transfer Pro

> A fast, reliable Windows desktop app for transferring large files and folders — powered by Robocopy under the hood.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python)
![Platform](https://img.shields.io/badge/Platform-Windows-blue?style=flat-square&logo=windows)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Open Source](https://img.shields.io/badge/Open%20Source-%E2%9D%A4-red?style=flat-square)

---

## 🖼️ What is File Transfer Pro?

**File Transfer Pro** is a lightweight Windows desktop application that lets you transfer files and folders between drives or directories — fast, safely, and without data loss. Instead of using the slow and buggy Windows Explorer drag-and-drop, it uses **Robocopy** (a built-in Windows tool) behind the scenes, wrapped in a clean and easy-to-use GUI.

Whether you're moving 1 file or 200 GB of data, this app handles it reliably.

---

## ✨ Features

- 📁 **Transfer entire folders** — copies a folder with all its sub-folders and files into a destination
- 📄 **Transfer files only** — copies just the top-level files, skipping sub-folders
- 🔄 **Resume after interruption** — if your PC shuts down or crashes mid-transfer, just re-open the app and run it again — it continues exactly where it left off (Robocopy `/Z` restartable mode)
- ✅ **Zero data loss** — source files are **never deleted** unless you explicitly tick the option
- 🚀 **Multi-threaded transfers** — up to 16 parallel threads for maximum speed (especially on SSDs)
- 📋 **Live log** — watch every file being copied in real time
- 💾 **Save log to file** — automatically saves a full transfer log to the destination folder
- ⚙️ **Retry on error** — configurable retry count for failed files
- ⏹️ **Stop anytime** — cancel the transfer at any point safely

---

## 🖥️ Requirements

| Requirement | Details |
|---|---|
| Operating System | **Windows 10 or Windows 11 only** |
| Python | 3.8 or higher (only needed to run `.py` directly) |
| Robocopy | Built into Windows — no install needed |
| Tkinter | Included with Python by default |

> ⚠️ This app is **Windows only**. It uses Robocopy which is a Windows built-in tool.

---

## 🚀 How to Run

### Option 1 — Run the Python script directly

1. Make sure Python is installed → [python.org](https://www.python.org/downloads/)
2. Download `FileTransferPro.py`
3. Double-click it — the app opens instantly

```bash
python FileTransferPro.py
```

### Option 2 — Build a standalone `.exe` (no Python needed)

If you want to share the app with someone who doesn't have Python installed:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed FileTransferPro.py
```

Your `.exe` will appear in the `dist/` folder. That single file is the entire app — share it anywhere.

---

## 📖 How to Use

1. **Select Source Folder** — click Browse and pick the folder you want to copy (e.g. a 100 GB folder on your C: drive)
2. **Select Destination Folder** — click Browse and pick the folder on the other drive where you want to paste it
3. **Choose what to transfer:**
   - `Entire Folder` — copies the folder and everything inside it (sub-folders included)
   - `Files Only` — copies only the files directly inside the source, no sub-folders
4. **Set your options:**
   - ✅ Resume if interrupted (recommended — leave this on)
   - ✅ Save log file (saves a `.txt` log to the destination)
   - ⬜ Delete source after copy (leave OFF to keep originals safe)
5. **Adjust speed** with the Parallel Threads slider (8 is recommended for most cases)
6. **Press ▶ START TRANSFER** at the bottom of the window
7. Watch the live log and wait for the completion popup

---

## 🔄 What Happens if My PC Shuts Down Mid-Transfer?

This is handled automatically if you have **Resume if interrupted** ticked (it is ON by default).

| Scenario | Result |
|---|---|
| PC shuts down mid-transfer | Transfer stops, no data corruption |
| You re-open the app and run the same transfer again | Files already copied are **skipped** — only remaining files are copied |
| File that was mid-copy when shutdown happened | That file is re-copied from scratch |
| Files not yet started | Copied fresh |

**Zero data loss** — Robocopy only deletes source files (if you chose that option) after a successful copy is confirmed.

---

## ⚙️ Options Explained

| Option | What it does |
|---|---|
| **Entire Folder** | Copies the source folder itself (with all contents) into the destination |
| **Files Only** | Copies only files directly inside source, skips sub-folders |
| **Resume if interrupted** | Uses Robocopy `/Z` flag — enables restartable mode |
| **Save log file** | Saves a timestamped `.txt` log file inside the destination folder |
| **Delete source after copy** | Adds `/MOVE` flag — removes originals only after successful transfer |
| **Parallel threads** | Sets `/MT:N` — number of threads used for copying (1–16) |
| **Retry count** | Sets `/R:N` — how many times to retry a failed file before skipping |

---

## 🏗️ Project Structure

```
FileTransferPro/
│
├── FileTransferPro.py     # Main application — single file, everything is here
├── README.md              # This file
├── LICENSE                # MIT License
└── .gitignore             # Git ignore rules
```

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a new branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Commit: `git commit -m "Add: your feature description"`
5. Push: `git push origin feature/your-feature-name`
6. Open a Pull Request

### Ideas for contributions
- Dark/light theme toggle
- Transfer speed graph (MB/s over time)
- Scheduled transfers
- Multiple transfer queue support
- macOS/Linux support using alternative copy backends
- System tray minimization
- Transfer history

---

## 🐛 Bug Reports

Found a bug? Please open an [Issue](../../issues) and include:
- Your Windows version
- Python version (`python --version`)
- What you were trying to do
- The error message or screenshot

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

You are free to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of this software.

---

## 🙏 Acknowledgements

- Built with [Python](https://python.org) and [Tkinter](https://docs.python.org/3/library/tkinter.html)
- Transfer engine powered by [Robocopy](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/robocopy) — a Microsoft built-in Windows tool
- Packaged as `.exe` using [PyInstaller](https://pyinstaller.org)

---

<p align="center">Made with ❤️ — Open Source, Free Forever</p>
