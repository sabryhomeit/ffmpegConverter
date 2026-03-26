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

# ----------------------------------------------------
# Run FFmpeg in background
# ----------------------------------------------------
def run_ffmpeg(command):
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
    terminal.insert(tk.END, "\n--- Finished ---\n")
    terminal.see(tk.END)


# ----------------------------------------------------
# Convert Handler
# ----------------------------------------------------
def cut_audio():
    input_file = filedialog.askopenfilename(
        title="Select video file",
        filetypes=[("Video files", "*.mkv *.mp4 *.mov *.avi"), ("All files", "*.*")]
    )

    if not input_file:
        return

    selected_file_label.config(text=f"Selected file: {os.path.basename(input_file)}")

    try:
        start = float(start_entry.get())
        end = float(end_entry.get())
    except ValueError:
        terminal.insert(tk.END, "ERROR: Start/End must be numbers.\n")
        return

    if end <= start:
        terminal.insert(tk.END, "ERROR: End time must be greater than start time.\n")
        return

    # Build output file
    base, _ = os.path.splitext(input_file)
    output_file = base + "_cut.mp3"

    # Build FFmpeg filter
    filter_complex = (
        f"[0:a]atrim=0:{start},asetpts=PTS-STARTPTS[a1];"
        f"[0:a]atrim=start={end},asetpts=PTS-STARTPTS[a2];"
        f"[a1][a2]concat=n=2:v=0:a=1[out]"
    )

    command = [
        FFMPEG_PATH,
        "-i", input_file,
        "-filter_complex", filter_complex,
        "-map", "[out]",
        "-acodec", "libmp3lame",
        "-q:a", "2",
        output_file
    ]

    terminal.delete(1.0, tk.END)
    terminal.insert(tk.END, "Running FFmpeg audio cut...\n")
    terminal.insert(tk.END, f"Input: {input_file}\n")
    terminal.insert(tk.END, f"Output: {output_file}\n")
    terminal.insert(tk.END, f"Cutting out section: {start} → {end} seconds\n\n")

    thread = threading.Thread(target=run_ffmpeg, args=(command,))
    thread.start()


# ----------------------------------------------------
# MAIN WINDOW
# ----------------------------------------------------
root = tk.Tk()
root.title("FFmpeg Audio Cutter v1.0")
root.geometry("650x520")

# Selected file label
selected_file_label = tk.Label(root, text="No file selected", fg="blue")
selected_file_label.pack(pady=5)

# ----------------------------------------------------
# Start/End Input Row
# ----------------------------------------------------
cut_frame = tk.Frame(root)
cut_frame.pack(pady=10)

tk.Label(cut_frame, text="Start (sec):").pack(side=tk.LEFT, padx=5)
start_entry = tk.Entry(cut_frame, width=8)
start_entry.pack(side=tk.LEFT, padx=5)

tk.Label(cut_frame, text="End (sec):").pack(side=tk.LEFT, padx=5)
end_entry = tk.Entry(cut_frame, width=8)
end_entry.pack(side=tk.LEFT, padx=5)

cut_button = tk.Button(cut_frame, text="Cut Audio", command=cut_audio)
cut_button.pack(side=tk.LEFT, padx=10)

# ----------------------------------------------------
# Terminal Output
# ----------------------------------------------------
terminal = scrolledtext.ScrolledText(root, width=80, height=22, bg="black", fg="lime")
terminal.pack(pady=10)

root.mainloop()
