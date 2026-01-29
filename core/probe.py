import json
import subprocess
from pathlib import Path

from .models import VideoInfo, Stream, Chapter, GlobalMetadata

def _guess_language(tags: dict) -> str:
    lang = tags.get("language", "und")
    if lang != "und":
        return lang
    title = tags.get("title", "").lower()
    map_lang = {
        "english": "eng", "inglês": "eng", "ingles": "eng",
        "japanese": "jpn", 
        "hindi": "hin", 
        "spanish": "spa",
        "french": "fre", 
        "german": "ger", 
        "italian": "ita",
        "korean": "kor", 
        "chinese": "chi", 
        "russian": "rus"
    }
    for name, code in map_lang.items():
        if name in title:
            return code
    return "und"

def probe_file(filepath: str) -> VideoInfo:
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_format",
        "-show_streams",
        "-show_chapters",
        "-print_format", "json",
        str(filepath)
    ]

    try:
        startupinfo = None
        if hasattr(subprocess, 'STARTUPINFO'):
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True, 
            encoding='utf-8',
            startupinfo=startupinfo,
            check=True
        )
        data = json.loads(result.stdout)
    except Exception as e:
        raise RuntimeError(f"Failed to probe file: {e}")

    fmt = data.get("format", {})
    duration = float(fmt.get("duration", 0))
    tags = fmt.get("tags", {})
    
    metadata = GlobalMetadata(
        title=tags.get("title", ""),
        creation_time=tags.get("creation_time", ""),
        artist=tags.get("artist", ""),
        album=tags.get("album", ""),
        date=tags.get("date", ""),
        genre=tags.get("genre", ""),
        comment=tags.get("comment", ""),
        extra_tags={k: v for k, v in tags.items() if k not in ["title", "creation_time", "artist", "album", "date", "genre", "comment"]}
    )

    streams = []
    for s in data.get("streams", []):
        s_tags = s.get("tags", {})
        disposition = s.get("disposition", {})
        lang = _guess_language(s_tags)
        stream = Stream(
            index=s["index"],
            codec_type=s["codec_type"],
            codec_name=s.get("codec_name", "unknown"),
            language=lang,
            title=s_tags.get("title", ""),
            is_default=disposition.get("default") == 1,
            is_forced=disposition.get("forced") == 1,
            selected=True
        )
        streams.append(stream)

    chapters = []
    for c in data.get("chapters", []):
        tb_num, tb_den = map(int, c["time_base"].split('/'))
        time_base = tb_num / tb_den
        start_time = int(c["start"]) * time_base
        end_time = int(c["end"]) * time_base
        c_tags = c.get("tags", {})
        chapters.append(Chapter(
            id=c["id"],
            start_time=start_time,
            end_time=end_time,
            title=c_tags.get("title", f"Chapter {c['id']}")
        ))

    return VideoInfo(
        filepath=Path(filepath), 
        duration=duration, 
        streams=streams,
        chapters=chapters,
        metadata=metadata
    )

