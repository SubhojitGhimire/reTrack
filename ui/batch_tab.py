import os
import threading

import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox

from ui.tabs import TracksTab
from core.probe import probe_file
from core.process import FFmpegWorker

class QueueItem:
    def __init__(self, filepath):
        self.filepath = filepath
        self.status = "Queued"
        self.info = None  
        self.override_rules = False 
        self.is_probed = False

class BatchTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.queue_data = {} 
        self.worker = FFmpegWorker()
        self.stop_event = threading.Event()
        self.current_selected_iid = None
        self._build_ui()

    def _build_ui(self):
        self.paned = ttk.Panedwindow(self, orient=HORIZONTAL)
        self.paned.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        left_panel = ttk.Frame(self.paned)
        self.paned.add(left_panel, weight=1)
        
        q_toolbar = ttk.Frame(left_panel)
        q_toolbar.pack(fill=X, pady=5)
        ttk.Button(q_toolbar, text="Add Files", command=self.add_files, bootstyle="secondary").pack(side=LEFT, padx=2)
        ttk.Button(q_toolbar, text="Add Folder", command=self.add_folder, bootstyle="secondary").pack(side=LEFT, padx=2)
        ttk.Button(q_toolbar, text="Clear", command=self.clear_list, bootstyle="danger-link").pack(side=RIGHT)
        
        self.tree = ttk.Treeview(left_panel, columns=("status", "filename"), show="headings")
        self.tree.heading("status", text="Status")
        self.tree.heading("filename", text="File Name")
        self.tree.column("status", width=80)
        self.tree.pack(fill=BOTH, expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select_file)

        right_panel = ttk.Frame(self.paned)
        self.paned.add(right_panel, weight=1)
        
        rule_frame = ttk.Labelframe(right_panel, text="Global Batch Rules", padding=10)
        rule_frame.pack(fill=X, padx=5, pady=5)
        
        def show_code_help():
            msg = (
                "Common Language Codes (ISO 639-2):\n\n"
                "• English:  eng\n"
                "• Japanese: jpn\n"
                "• Hindi:    hin\n"
                "• Spanish:  spa\n"
                "• French:   fre\n"
                "• German:   ger\n"
                "• Korean:   kor\n"
                "• Chinese:  chi\n"
            )
            messagebox.showinfo("Codes", msg)

        h_audio = ttk.Frame(rule_frame)
        h_audio.pack(fill=X)
        ttk.Label(h_audio, text="Keep Audio (eng, jpn...):").pack(side=LEFT)
        ttk.Button(h_audio, text="?", width=3, bootstyle="info-outline", command=show_code_help).pack(side=RIGHT)
        
        self.audio_lang_entry = ttk.Entry(rule_frame)
        self.audio_lang_entry.insert(0, "eng")
        self.audio_lang_entry.pack(fill=X, pady=(2, 10))

        ttk.Label(rule_frame, text="Keep Subtitles (eng...):").pack(anchor=W)
        self.sub_lang_entry = ttk.Entry(rule_frame)
        self.sub_lang_entry.insert(0, "eng")
        self.sub_lang_entry.pack(fill=X, pady=(2, 10))

        def_frame = ttk.Frame(rule_frame)
        def_frame.pack(fill=X)
        
        da_frame = ttk.Frame(def_frame)
        da_frame.pack(side=LEFT, fill=X, expand=True, padx=(0, 5))
        ttk.Label(da_frame, text="Default Audio:").pack(anchor=W)
        self.def_audio_entry = ttk.Entry(da_frame)
        self.def_audio_entry.insert(0, "eng")
        self.def_audio_entry.pack(fill=X)

        ds_frame = ttk.Frame(def_frame)
        ds_frame.pack(side=LEFT, fill=X, expand=True, padx=(5, 0))
        ttk.Label(ds_frame, text="Default Subtitle:").pack(anchor=W)
        self.def_sub_entry = ttk.Entry(ds_frame)
        self.def_sub_entry.insert(0, "eng")
        self.def_sub_entry.pack(fill=X)

        self.inspector_frame = ttk.Labelframe(right_panel, text="Individual File Settings", padding=10)
        self.inspector_frame.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        self.override_var = ttk.BooleanVar(value=False)
        self.chk_override = ttk.Checkbutton(
            self.inspector_frame, 
            text="Override Batch Rules for this file", 
            variable=self.override_var, 
            bootstyle="round-toggle", 
            command=self._on_override_toggle
        )
        self.chk_override.pack(anchor=W, pady=(0, 10))
        
        self.track_view = TracksTab(self.inspector_frame)
        self.track_view.pack(fill=BOTH, expand=True)
        
        self.overlay_lbl = ttk.Label(self.inspector_frame, text="Select a file from the queue...", anchor=CENTER)
        self.overlay_lbl.place(relx=0.5, rely=0.5, anchor=CENTER)

        btm_frame = ttk.Frame(self, padding=10)
        btm_frame.pack(fill=X, side=BOTTOM)
        self.progress_var = ttk.DoubleVar()
        self.progress = ttk.Progressbar(btm_frame, variable=self.progress_var, maximum=100)
        self.progress.pack(fill=X, pady=(0, 5))
        self.status_lbl = ttk.Label(btm_frame, text="Ready")
        self.status_lbl.pack(side=LEFT)
        self.btn_run = ttk.Button(btm_frame, text="Start Batch", bootstyle="success", command=self.start_batch)
        self.btn_run.pack(side=RIGHT)

    def add_files(self):
        paths = filedialog.askopenfilenames(parent=self, filetypes=[("Video files", "*.mkv *.mp4 *.avi")])
        for p in paths: self._add_to_queue(p)

    def add_folder(self):
        folder = filedialog.askdirectory(parent=self)
        if folder:
            for root, dirs, files in os.walk(folder):
                for f in files:
                    if f.lower().endswith(('.mkv', '.mp4', '.avi')):
                        self._add_to_queue(os.path.join(root, f))

    def _add_to_queue(self, path):
        iid = self.tree.insert("", END, values=("Queued", os.path.basename(path)))
        self.queue_data[iid] = QueueItem(path)

    def clear_list(self):
        self.queue_data.clear()
        self.tree.delete(*self.tree.get_children())
        self.track_view.load_streams([])
        self.overlay_lbl.place(relx=0.5, rely=0.5, anchor=CENTER)

    def _on_select_file(self, event):
        sel = self.tree.selection()
        if not sel: 
            return
        iid = sel[0]
        self.current_selected_iid = iid
        item = self.queue_data[iid]
        self.overlay_lbl.place_forget()
        self.override_var.set(item.override_rules)
        
        if not item.is_probed:
            self.status_lbl.config(text="Probing...")
            self.update_idletasks()
            item.info = probe_file(item.filepath)
            item.is_probed = True
            self.status_lbl.config(text="Ready")
            
        self.track_view.load_streams(item.info.streams)

    def _on_override_toggle(self):
        if self.current_selected_iid:
            self.queue_data[self.current_selected_iid].override_rules = self.override_var.get()

    def start_batch(self):
        if not self.queue_data: 
            return
        self.stop_event.clear()
        self.btn_run.config(state="disabled")
        
        keep_audio = [x.strip().lower() for x in self.audio_lang_entry.get().split(",") if x.strip()]
        keep_subs = [x.strip().lower() for x in self.sub_lang_entry.get().split(",") if x.strip()]
        def_audio = self.def_audio_entry.get().strip().lower()
        def_sub = self.def_sub_entry.get().strip().lower()

        threading.Thread(target=self._run_batch_logic, args=(keep_audio, keep_subs, def_audio, def_sub), daemon=True).start()

    def _run_batch_logic(self, keep_audio, keep_subs, def_audio, def_sub):
        for iid in self.tree.get_children():
            if self.stop_event.is_set(): 
                break
            item = self.queue_data[iid]
            if item.status == "Done": 
                continue
            
            self.tree.set(iid, column="status", value="Probing...")
            self.tree.see(iid)
            
            try:
                if not item.is_probed:
                    item.info = probe_file(item.filepath)
                    item.is_probed = True

                if item.override_rules:
                    pass
                else:
                    audio_def_done = False
                    sub_def_done = False
                    
                    for s in item.info.streams:
                        s.selected = False
                        s.new_default = False
                        lang = (s.language or "").lower().strip()
                        
                        if s.codec_type == 'video':
                            s.selected = True
                        
                        elif s.codec_type == 'audio':
                            if not keep_audio or lang in keep_audio:
                                s.selected = True
                                if def_audio and lang == def_audio and not audio_def_done:
                                    s.new_default = True
                                    audio_def_done = True
                        
                        elif s.codec_type == 'subtitle':
                            if not keep_subs or lang in keep_subs:
                                s.selected = True
                                if def_sub and lang == def_sub and not sub_def_done:
                                    s.new_default = True
                                    sub_def_done = True

                out_dir = os.path.join(os.path.dirname(item.filepath), "Processed")
                os.makedirs(out_dir, exist_ok=True)
                out_path = os.path.join(out_dir, os.path.basename(item.filepath))
                
                self.tree.set(iid, column="status", value="Encoding...")
                cmd = self.worker.build_command(item.info, out_path)
                
                done_evt = threading.Event()
                success = [False]
                self.worker.run(cmd, 
                    lambda p: self.progress_var.set((p/item.info.duration)*100), 
                    lambda: [success.__setitem__(0, True), done_evt.set()], 
                    lambda e: [print(e), done_evt.set()]
                )
                done_evt.wait()
                
                status = "Done" if success[0] else "Error"
                self.tree.set(iid, column="status", value=status)
                item.status = status

            except Exception as e:
                print(e)
                self.tree.set(iid, column="status", value="Failed")

        self.btn_run.config(state="normal")
        self.status_lbl.config(text="Complete")

