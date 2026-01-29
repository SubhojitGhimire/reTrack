import re
import os
import threading
import subprocess
from pathlib import Path

from .models import VideoInfo, Stream
from .metadata_handler import generate_ffmetadata

class FFmpegWorker:
    def __init__(self):
        self.process = None
        self.is_cancelled = False
        self.temp_metadata_file = Path("temp_metadata.txt")

    def build_command(self, info: VideoInfo, output_path: str) -> list:
        cmd = ["ffmpeg", "-y"]
        generate_ffmetadata(info, self.temp_metadata_file)
        cmd.extend(["-i", str(info.filepath)])
        cmd.extend(["-i", str(self.temp_metadata_file)])
        external_inputs = {}
        next_input_idx = 2 
        selected_streams = [s for s in info.streams if s.selected]
        
        for s in selected_streams:
            if s.external_path and s.external_path not in external_inputs:
                cmd.extend(["-i", s.external_path])
                external_inputs[s.external_path] = next_input_idx
                next_input_idx += 1

        cmd.extend(["-map_metadata", "1"])
        cmd.extend(["-map", "0:v", "-c:v", "copy"])
        audio_out_idx = 0
        sub_out_idx = 0
        
        for s in selected_streams:
            if s.codec_type in ['audio', 'subtitle']:
                if s.external_path:
                    input_idx = external_inputs[s.external_path]
                    stream_idx = s.index 
                else:
                    input_idx = 0
                    stream_idx = s.index

                cmd.extend(["-map", f"{input_idx}:{stream_idx}"])
                type_char = 'a' if s.codec_type == 'audio' else 's'
                out_idx = audio_out_idx if s.codec_type == 'audio' else sub_out_idx
                
                if s.new_title:
                    cmd.extend([f"-metadata:s:{type_char}:{out_idx}", f"title={s.new_title}"])
                if s.new_language:
                    cmd.extend([f"-metadata:s:{type_char}:{out_idx}", f"language={s.new_language}"])

                if s.new_default:
                    cmd.extend([f"-disposition:s:{type_char}:{out_idx}", "default"])
                else:
                    cmd.extend([f"-disposition:s:{type_char}:{out_idx}", "0"])
                
                if s.codec_type == 'audio': audio_out_idx += 1
                else: sub_out_idx += 1

        cmd.extend(["-c:a", "copy", "-c:s", "copy"])
        cmd.append(str(output_path))
        return cmd

    def cleanup(self):
        if self.temp_metadata_file.exists():
            try: os.remove(self.temp_metadata_file)
            except: pass

    def run(self, cmd: list, on_progress, on_complete, on_error):
        def target():
            try:
                startupinfo = None
                if hasattr(subprocess, 'STARTUPINFO'):
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

                self.process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    universal_newlines=True,
                    encoding='utf-8',
                    startupinfo=startupinfo
                )

                time_pattern = re.compile(r"time=(\d{2}):(\d{2}):(\d{2})\.(\d{2})")

                while True:
                    if self.is_cancelled:
                        self.process.terminate()
                        break
                    line = self.process.stderr.readline()
                    if not line and self.process.poll() is not None:
                        break
                    if line:
                        match = time_pattern.search(line)
                        if match:
                            h, m, s, cs = map(int, match.groups())
                            total_seconds = (h * 3600) + (m * 60) + s + (cs / 100.0)
                            on_progress(total_seconds)

                if self.process.returncode == 0:
                    on_complete()
                else:
                    if not self.is_cancelled:
                        err_msg = self.process.stderr.read()
                        on_error(f"Error Code {self.process.returncode}\n{err_msg}")
            except Exception as e:
                on_error(str(e))
            finally:
                self.cleanup()

        t = threading.Thread(target=target, daemon=True)
        t.start()

