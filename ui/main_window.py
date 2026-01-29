import os
import threading

import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox

from core.probe import probe_file
from core.models import VideoInfo
from core.process import FFmpegWorker

from .batch_tab import BatchTab
from .tabs import TracksTab, MetadataTab, ChaptersTab

class MainWindow(ttk.Window):
    def __init__(self):
        super().__init__(themename="darkly")
        self.title("reTrack: FFStream Editor")
        self.geometry("900x750")
        
        self.video_info = None
        self.worker = FFmpegWorker()

        self._build_ui()

    def _build_ui(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=BOTH, expand=True, padx=10, pady=5)
        
        self.single_mode_frame = ttk.Frame(self.notebook)
        self.tab_batch = BatchTab(self.notebook)
        
        self.notebook.add(self.single_mode_frame, text="Single File Mode")
        self.notebook.add(self.tab_batch, text="Batch Processing")

        file_frame = ttk.Labelframe(self.single_mode_frame, text="Input", padding=10)
        file_frame.pack(fill=X, padx=10, pady=5)
        
        self.path_var = ttk.StringVar()
        entry = ttk.Entry(file_frame, textvariable=self.path_var)
        entry.pack(side=LEFT, fill=X, expand=True, padx=(0, 5))
        ttk.Button(file_frame, text="Browse", command=self.browse_file).pack(side=LEFT)

        self.inner_notebook = ttk.Notebook(self.single_mode_frame)
        self.inner_notebook.pack(fill=BOTH, expand=True, padx=5, pady=5)
        self.tab_tracks = TracksTab(self.inner_notebook)
        self.tab_meta = MetadataTab(self.inner_notebook)
        self.tab_chapters = ChaptersTab(self.inner_notebook)
        self.inner_notebook.add(self.tab_tracks, text="Tracks")
        self.inner_notebook.add(self.tab_meta, text="Metadata")
        self.inner_notebook.add(self.tab_chapters, text="Chapters")

        action_frame = ttk.Frame(self.single_mode_frame, padding=10)
        action_frame.pack(fill=X, side=BOTTOM)
        
        self.progress_var = ttk.DoubleVar()
        self.progress = ttk.Progressbar(action_frame, variable=self.progress_var, maximum=100)
        self.progress.pack(fill=X, pady=(0, 10))
        self.status_lbl = ttk.Label(action_frame, text="Ready", font=("Segoe UI", 9))
        self.status_lbl.pack(side=LEFT)
        self.btn_process = ttk.Button(action_frame, text="PROCESS VIDEO", bootstyle="success", command=self.start_processing)
        self.btn_process.pack(side=RIGHT)

    def browse_file(self):
        path = filedialog.askopenfilename(filetypes=[("Video files", "*.mkv *.mp4 *.avi *.webm")])
        if path:
            self.path_var.set(path)
            self.load_video(path)

    def load_video(self, path):
        try:
            self.status_lbl.config(text="Probing...")
            self.update_idletasks()
            self.video_info = probe_file(path)
            self.tab_tracks.load_streams(self.video_info.streams)
            self.tab_meta.load_metadata(self.video_info.metadata)
            self.tab_chapters.load_chapters(self.video_info.chapters)
            self.status_lbl.config(text=f"Loaded: {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def start_processing(self):
        if not self.video_info: 
            return
        self.tab_meta.save_to_model(self.video_info.metadata)
        
        output_path = filedialog.asksaveasfilename(defaultextension=".mkv", filetypes=[("MKV", "*.mkv"), ("MP4", "*.mp4")])
        if not output_path: 
            return

        cmd = self.worker.build_command(self.video_info, output_path)
        
        self.btn_process.config(state="disabled")
        self.progress_var.set(0)
        self.status_lbl.config(text="Processing...")
        
        def on_progress(seconds):
            if self.video_info.duration > 0:
                self.progress_var.set((seconds / self.video_info.duration) * 100)

        def on_complete():
            self.worker.cleanup()
            self.status_lbl.config(text="Done!")
            self.progress_var.set(100)
            self.btn_process.config(state="normal")
            messagebox.showinfo("Success", "Export Complete")

        def on_error(err):
            self.worker.cleanup()
            self.status_lbl.config(text="Failed")
            self.btn_process.config(state="normal")
            messagebox.showerror("Error", err)

        self.worker.run(cmd, on_progress, on_complete, on_error)

if __name__ == "__main__":
    app = MainWindow()
    app.mainloop()

