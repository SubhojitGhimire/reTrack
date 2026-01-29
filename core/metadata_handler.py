from pathlib import Path

from .models import VideoInfo

def generate_ffmetadata(info: VideoInfo, output_path: Path):
    lines = [";FFMETADATA1"]
    def escape(val):
        return str(val).replace("=", "\\=").replace(";", "\\;").replace("#", "\\#").replace("\n", "\\\n")
    if info.metadata.title: 
        lines.append(f"title={escape(info.metadata.title)}")
    if info.metadata.artist: 
        lines.append(f"artist={escape(info.metadata.artist)}")
    if info.metadata.date: 
        lines.append(f"date={escape(info.metadata.date)}")
    if info.metadata.comment: 
        lines.append(f"comment={escape(info.metadata.comment)}")
    for k, v in info.metadata.extra_tags.items():
        lines.append(f"{k}={escape(v)}")
    
    for chapter in info.chapters:
        lines.append("[CHAPTER]")
        lines.append(f"TIMEBASE=1/1000")
        lines.append(f"START={int(chapter.start_time * 1000)}")
        lines.append(f"END={int(chapter.end_time * 1000)}")
        lines.append(f"title={escape(chapter.title)}")
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

