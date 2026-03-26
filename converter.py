import tkinter as tk
from tkinter import filedialog, scrolledtext
import subprocess
import threading
import os

def load_ffmpeg_path():
    try:
        with open("ffmpeg_config.txt", "r") as f:
            path = f.readline().strip()
            return path
    except FileNotFoundError:
        return None

FFMPEG_PATH = load_ffmpeg_path()

# -----------------------------
# Run FFmpeg in background
# -----------------------------
def run_ffmpeg(input_file, output_file, bitrate):
    command = [
        FFMPEG_PATH,
        "-i", input_file,
        "-vn",
        "-acodec", "libmp3lame",
        "-b:a", f"{bitrate}k",
        output_file
    ]

    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )

    for line in process.stdout:
        terminal.insert(tk.END, line)
        terminal.see(tk.END)

    process.wait()
    terminal.insert(tk.END, "\n--- Conversion Finished ---\n")
    terminal.see(tk.END)


# -----------------------------
# Convert Handler
# -----------------------------
def convert_to_mp3():
    mode = mode_var.get()
    bitrate = bitrate_var.get()

    terminal.delete(1.0, tk.END)

    # -----------------------------
    # SINGLE FILE MODE
    # -----------------------------
    if mode == "single":
        input_file = filedialog.askopenfilename(
            title="Select video file",
            filetypes=[("Video files", "*.mkv *.mp4 *.mov *.avi"), ("All files", "*.*")]
        )

        if not input_file:
            return

        selected_file_label.config(text=f"Selected file: {os.path.basename(input_file)}")

        base, _ = os.path.splitext(input_file)
        output_file = base + ".mp3"

        terminal.insert(tk.END, f"Converting single file...\n")
        terminal.insert(tk.END, f"Input: {input_file}\n")
        terminal.insert(tk.END, f"Output: {output_file}\n")
        terminal.insert(tk.END, f"Bitrate: {bitrate} kbps\n\n")

        thread = threading.Thread(target=run_ffmpeg, args=(input_file, output_file, bitrate))
        thread.start()

    # -----------------------------
    # FOLDER MODE
    # -----------------------------
    else:
        folder = filedialog.askdirectory(title="Select folder containing videos")

        if not folder:
            return

        selected_file_label.config(text=f"Selected folder: {folder}")

        terminal.insert(tk.END, f"Converting all video files in folder:\n{folder}\n\n")

        for filename in os.listdir(folder):
            if filename.lower().endswith((".mkv", ".mp4", ".mov", ".avi")):
                input_file = os.path.join(folder, filename)
                base, _ = os.path.splitext(input_file)
                output_file = base + ".mp3"

                terminal.insert(tk.END, f"Processing: {filename}\n")
                terminal.see(tk.END)

                thread = threading.Thread(target=run_ffmpeg, args=(input_file, output_file, bitrate))
                thread.start()


# -----------------------------
# MAIN WINDOW
# -----------------------------
root = tk.Tk()
root.title("FFmpeg MP3 Converter v0.5")
root.geometry("650x520")

# Selected file/folder label
selected_file_label = tk.Label(root, text="No file selected", fg="blue")
selected_file_label.pack(pady=5)

# -----------------------------
# Mode Selection (Single / Folder)
# -----------------------------
mode_var = tk.StringVar(value="single")

mode_frame = tk.Frame(root)
mode_frame.pack(pady=5)

tk.Radiobutton(mode_frame, text="Single File", variable=mode_var, value="single").pack(side=tk.LEFT, padx=10)
tk.Radiobutton(mode_frame, text="Whole Folder", variable=mode_var, value="folder").pack(side=tk.LEFT, padx=10)

# -----------------------------
# Bitrate + Convert Button Row
# -----------------------------
controls_frame = tk.Frame(root)
controls_frame.pack(pady=10)

tk.Label(controls_frame, text="Bitrate:").pack(side=tk.LEFT, padx=5)

bitrate_var = tk.StringVar(value="192")
bitrate_options = ["64", "80", "96", "112", "128", "160", "192", "256", "320"]

bitrate_menu = tk.OptionMenu(controls_frame, bitrate_var, *bitrate_options)
bitrate_menu.pack(side=tk.LEFT, padx=5)

ffmpeg_button = tk.Button(controls_frame, text="Convert to MP3", command=convert_to_mp3)
ffmpeg_button.pack(side=tk.LEFT, padx=10)

# -----------------------------
# Terminal Output Window
# -----------------------------
terminal = scrolledtext.ScrolledText(root, width=80, height=22, bg="black", fg="lime")
terminal.pack(pady=10)

root.mainloop()
