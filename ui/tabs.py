import ttkbootstrap as ttk
from tkinter import filedialog
from ttkbootstrap.constants import *

from core.models import Stream

class TracksTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.checkvars = {} 
        self.streams = []
        self.canvas = ttk.Canvas(self)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scroll_frame = ttk.Frame(self.canvas)

        self.scroll_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def load_streams(self, streams):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        self.checkvars.clear()
        self.streams = streams
        audio_streams = [s for s in streams if s.codec_type == 'audio']
        sub_streams = [s for s in streams if s.codec_type == 'subtitle']
        self._build_section("Audio Tracks", audio_streams, "audio")
        ttk.Separator(self.scroll_frame).pack(fill=X, pady=10)
        self._build_section("Subtitle Tracks", sub_streams, "subtitle")

    def _build_section(self, title, stream_list, codec_type):
        header_frame = ttk.Frame(self.scroll_frame)
        header_frame.pack(fill=X, pady=(10, 5), padx=5)
        
        ttk.Label(header_frame, text=title, font=("Helvetica", 11, "bold")).pack(side=LEFT)
        btn_frame = ttk.Frame(header_frame)
        btn_frame.pack(side=RIGHT)
        
        ttk.Button(btn_frame, text="+ Add External", bootstyle="outline-success", width=12, command=lambda: self._add_external(codec_type)).pack(side=LEFT, padx=(0, 10))
        ttk.Button(btn_frame, text="All", width=5, bootstyle="link-secondary", command=lambda: self._toggle_group(stream_list, True)).pack(side=LEFT)
        ttk.Label(btn_frame, text="|", bootstyle="secondary").pack(side=LEFT)
        ttk.Button(btn_frame, text="None", width=5, bootstyle="link-secondary", command=lambda: self._toggle_group(stream_list, False)).pack(side=LEFT)

        container = ttk.Frame(self.scroll_frame)
        container.pack(fill=X, padx=10)

        if not stream_list:
            ttk.Label(container, text="No tracks found", bootstyle="secondary").pack(anchor=W, padx=10)
            return

        for stream in stream_list:
            row = ttk.Frame(container)
            row.pack(fill=X, pady=2)

            var = ttk.BooleanVar(value=stream.selected)
            var.trace_add("write", lambda *args, s=stream, v=var: self._on_toggle(s, v))
            self.checkvars[id(stream)] = var 
            
            cb = ttk.Checkbutton(row, text=stream.display_title, variable=var, bootstyle="round-toggle")
            cb.pack(side=LEFT)

            def_btn = ttk.Checkbutton(row, text="Default", bootstyle="toolbutton-info")
            def_btn.var = ttk.BooleanVar(value=stream.is_default)
            def_btn.config(variable=def_btn.var, command=lambda s=stream: self._set_default(s, stream_list))
            def_btn.pack(side=RIGHT)
            
            stream.ui_default_var = def_btn.var

    def _add_external(self, codec_type):
        filetypes = [("Audio", "*.mp3 *.aac *.m4a *.ac3 *.wav")] if codec_type == 'audio' else [("Subtitle", "*.srt *.ass *.ssa *.vtt")]
        path = filedialog.askopenfilename(filetypes=filetypes)
        
        if path:
            new_stream = Stream(
                index=0,
                codec_type=codec_type,
                codec_name=path.split('.')[-1],
                title=f"External: {path.split('/')[-1]}",
                language="und",
                selected=True,
                external_path=path
            )
            
            self.streams.append(new_stream)
            self.load_streams(self.streams)

    def _on_toggle(self, stream, var):
        stream.selected = var.get()

    def _toggle_group(self, group, state):
        for s in group:
            if id(s) in self.checkvars:
                self.checkvars[id(s)].set(state)

    def _set_default(self, target_stream, group):
        for s in group:
            s.new_default = (s == target_stream)
            if hasattr(s, 'ui_default_var'):
                s.ui_default_var.set(s.new_default)

class MetadataTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.entries = {}
        self.fields = ["Title", "Artist", "Date", "Genre", "Copyright"]
        for field in self.fields:
            row = ttk.Frame(self)
            row.pack(fill=X, padx=10, pady=5)
            ttk.Label(row, text=field, width=15).pack(side=LEFT)
            entry = ttk.Entry(row)
            entry.pack(side=LEFT, fill=X, expand=True)
            self.entries[field.lower()] = entry

    def load_metadata(self, meta):
        self.entries["title"].delete(0, END)
        self.entries["title"].insert(0, meta.title or "")
        self.entries["artist"].delete(0, END)
        self.entries["artist"].insert(0, meta.artist or "")
        self.entries["date"].delete(0, END)
        self.entries["date"].insert(0, meta.date or "")
        self.entries["genre"].delete(0, END)
        self.entries["genre"].insert(0, meta.genre or "")
        self.entries["copyright"].delete(0, END)
        self.entries["copyright"].insert(0, meta.comment or "")

    def save_to_model(self, meta):
        meta.title = self.entries["title"].get()
        meta.artist = self.entries["artist"].get()
        meta.date = self.entries["date"].get()
        meta.genre = self.entries["genre"].get()
        meta.comment = self.entries["copyright"].get()

class ChaptersTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        columns = ("id", "start", "end", "title")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=10)
        self.tree.heading("id", text="#")
        self.tree.column("id", width=40)
        self.tree.heading("start", text="Start")
        self.tree.column("start", width=80)
        self.tree.heading("end", text="End")
        self.tree.column("end", width=80)
        self.tree.heading("title", text="Title (Double-click to edit)")
        self.tree.column("title", width=250)
        self.tree.pack(fill=BOTH, expand=True, padx=5, pady=5)
        self.tree.bind("<Double-1>", self._on_edit)
        self.chapters_ref = []

    def load_chapters(self, chapters):
        self.chapters_ref = chapters
        self.tree.delete(*self.tree.get_children())
        for c in chapters:
            self.tree.insert("", END, values=(c.id, c.start_str, c.end_time, c.title))

    def _on_edit(self, event):
        item = self.tree.selection()[0]
        if self.tree.identify_column(event.x) == "#4":
            self._edit_cell(item, 3)

    def _edit_cell(self, item, col_idx):
        bbox = self.tree.bbox(item, column=col_idx)
        if not bbox: 
            return
        entry = ttk.Entry(self.tree)
        entry.place(x=bbox[0], y=bbox[1], width=bbox[2], height=bbox[3])
        entry.insert(0, self.tree.item(item, "values")[col_idx])
        entry.select_range(0, END)
        entry.focus()
        def save(e=None):
            val = entry.get()
            self.tree.set(item, column=col_idx, value=val)
            cid = self.tree.item(item, "values")[0]
            for c in self.chapters_ref:
                if str(c.id) == str(cid): 
                    c.title = val
                break
            entry.destroy()
        entry.bind("<Return>", save)
        entry.bind("<FocusOut>", lambda e: entry.destroy())

