import tkinter as tk
import subprocess
import sys
import os

CONFIG_FILE = "ffmpeg_config.txt"

# -----------------------------
# Load FFmpeg path
# -----------------------------
def load_ffmpeg_path():
    if not os.path.isfile(CONFIG_FILE):
        return ""
    with open(CONFIG_FILE, "r") as f:
        return f.readline().strip()

# -----------------------------
# Save FFmpeg path
# -----------------------------
def save_ffmpeg_path(new_path, window):
    with open(CONFIG_FILE, "w") as f:
        f.write(new_path.strip())
    window.destroy()

# -----------------------------
# Open settings window
# -----------------------------
def open_settings():
    settings = tk.Toplevel(root)
    settings.title("FFmpeg Path Settings")
    settings.geometry("500x150")

    tk.Label(settings, text="FFmpeg executable path:").pack(pady=5)

    ffmpeg_var = tk.StringVar(value=load_ffmpeg_path())
    entry = tk.Entry(settings, textvariable=ffmpeg_var, width=60)
    entry.pack(pady=5)

    save_button = tk.Button(
        settings,
        text="Save",
        command=lambda: save_ffmpeg_path(ffmpeg_var.get(), settings)
    )
    save_button.pack(pady=10)

# -----------------------------
# Open converter
# -----------------------------
def open_converter():
    root.destroy()
    subprocess.Popen([sys.executable, "converter.py"])

# -----------------------------
# Open cutter
# -----------------------------
def open_cutter():
    root.destroy()
    subprocess.Popen([sys.executable, "cutter.py"])

# -----------------------------
# MAIN WINDOW
# -----------------------------
root = tk.Tk()
root.title("FFmpeg Tools Launcher")
root.geometry("300x200")

tk.Label(root, text="Choose a tool:", font=("Arial", 12)).pack(pady=10)

tk.Button(root, text="Converter", width=20, command=open_converter).pack(pady=5)
tk.Button(root, text="Cutter", width=20, command=open_cutter).pack(pady=5)

# Settings button
tk.Button(root, text="Edit FFmpeg Path", width=20, command=open_settings).pack(pady=10)

root.mainloop()
