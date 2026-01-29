import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox

class FFmpegGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("reTrack Demo")

        self.input_file = None
        self.audio_streams = []
        self.subtitle_streams = []

        tk.Button(root, text="Select Video File", command=self.select_file).pack(pady=10)

        self.audio_var = tk.StringVar()
        self.subtitle_var = tk.StringVar()

        self.audio_menu = tk.OptionMenu(root, self.audio_var, "")
        self.subtitle_menu = tk.OptionMenu(root, self.subtitle_var, "")

        self.audio_menu.pack(pady=5)
        self.subtitle_menu.pack(pady=5)

        tk.Button(root, text="Process Video", command=self.process_video).pack(pady=15)

    def select_file(self):
        self.input_file = filedialog.askopenfilename()
        if not self.input_file:
            return

        self.audio_streams, self.subtitle_streams = self.get_streams(self.input_file)

        if not self.audio_streams:
            messagebox.showerror("Error", "No audio streams found")
            return

        self.update_menu(self.audio_menu, self.audio_var, self.audio_streams)
        self.update_menu(self.subtitle_menu, self.subtitle_var, self.subtitle_streams)

    def get_streams(self, filepath):
        cmd = ["ffmpeg", "-i", filepath]
        result = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

        audio = []
        subs = []

        for line in result.stderr.splitlines():
            if "Stream #" in line:
                if "Audio:" in line:
                    audio.append(line.strip())
                elif "Subtitle:" in line:
                    subs.append(line.strip())

        return audio, subs

    def update_menu(self, menu, variable, options):
        menu["menu"].delete(0, "end")
        variable.set(options[0])

        for option in options:
            menu["menu"].add_command(
                label=option,
                command=lambda v=option: variable.set(v)
            )

    def process_video(self):
        if not self.input_file:
            return

        audio_index = self.audio_streams.index(self.audio_var.get())
        subtitle_index = self.subtitle_streams.index(self.subtitle_var.get())

        output_file = filedialog.asksaveasfilename(
            defaultextension=".mkv",
            filetypes=[("MKV files", "*.mkv")]
        )

        if not output_file:
            return

        cmd = [
            "ffmpeg",
            "-i", self.input_file,
            "-map", "0:v",
            "-map", f"0:a:{audio_index}",
            "-map", f"0:s:{subtitle_index}",
            "-c", "copy",
            "-disposition:s:0", "default",
            output_file
        ]

        try:
            subprocess.run(cmd, check=True)
            messagebox.showinfo("Success", "Video processed successfully!")
        except subprocess.CalledProcessError:
            messagebox.showerror("Error", "FFmpeg processing failed")


if __name__ == "__main__":
    root = tk.Tk()
    app = FFmpegGUI(root)
    root.mainloop()

'''
ffmpeg -i input.mkv \
-map 0:v \
-map 0:a:0 \
-map 0:s:2 \
-c copy \
-disposition:s:0 default \
output.mkv

ffmpeg -i input.mkv -map 0:v -map 0:a:X -map 0:s:Y -c copy -disposition:s:0 default output.mkv
'''

'''
ffmpeg -version
ffmpeg -i input.mkv
a:0, a:1 → audio tracks
s:0, s:1, s:2 → subtitle tracks
'''

'''
pip install pyinstaller
pyinstaller --onefile --noconsole ffmpeg_stream_selector.py
'''

