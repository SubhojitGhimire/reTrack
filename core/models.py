from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field

@dataclass
class GlobalMetadata:
    title: str = ""
    creation_time: str = ""
    artist: str = ""
    album: str = ""
    date: str = ""
    genre: str = ""
    comment: str = ""
    extra_tags: dict = field(default_factory=dict)

@dataclass
class Chapter:
    id: int
    start_time: float
    end_time: float
    title: str = ""
    
    @property
    def start_str(self) -> str:
        m, s = divmod(self.start_time, 60)
        h, m = divmod(m, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d}"

@dataclass
class Stream:
    index: int              
    codec_type: str 
    codec_name: str         
    language: str = "und"   
    title: str = ""         
    is_default: bool = False
    is_forced: bool = False
    external_path: Optional[str] = None 
    selected: bool = True   
    new_default: bool = False
    new_title: Optional[str] = None
    new_language: Optional[str] = None

    @property
    def display_title(self) -> str:
        t = self.new_title if self.new_title is not None else self.title
        l = self.new_language if self.new_language is not None else self.language
        
        if self.external_path:
            parts = ["External", self.codec_name.upper()]
        else:
            parts = [f"Track {self.index}", self.codec_name.upper()]
            
        if l and l != 'und':
            parts.append(f"[{l.upper()}]")
        if t:
            parts.append(f"- {t}")
        if self.is_forced:
            parts.append("(Forced)")
            
        return " ".join(parts)

@dataclass
class VideoInfo:
    filepath: Path
    duration: float
    streams: list[Stream] = field(default_factory=list)
    chapters: list[Chapter] = field(default_factory=list)
    metadata: GlobalMetadata = field(default_factory=GlobalMetadata)

