# reTrack: FFStream Editor

![Python](https://img.shields.io/badge/Python-3.10-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

A professional, dark-themed GUI tool for managing video tracks (Audio & Subtitles), editing metadata, and batch processing video files without re-encoding. Built with Python and FFmpeg, this tool offers a lossless, high-speed workflow for organizing your media library.

---

## Screenshots

<img width="1919" height="1079" alt="reTrack-Preview" src="https://github.com/user-attachments/assets/c240fedb-1d65-4deb-9598-12b294ef9593" />

## Features

1. **Lossless Stream Management:**
   - **No Re-encoding:** Powered by FFmpeg's stream copy (`-c copy`) technology. Processes 4K movies in seconds, not hours.
   - **Track Selection:** View all internal Audio and Subtitle streams. Enable or disable specific tracks with a simple toggle.
   - **External Tracks:** seamlessly add external subtitle files (`.srt`, `.ass`) or audio tracks (`.aac`, `.ac3`) to your video container.

2. **Advanced Batch Processing:**
   - **Smart Queue:** Load individual files or entire folders into a processing queue.
   - **Global Rules:** Define "Keep" lists for languages (e.g., "eng, jpn") and automatically strip unwanted tracks across hundreds of files.
   - **Auto-Defaults:** Automatically detect and set the default Audio and Subtitle language based on your preferences.
   - **Individual Overrides:** Click any file in the queue to open the "Inspector". Override global rules for specific files to manually select tracks or add external files just for that item.

3. **Metadata & Chapter Editor:**
   - **Global Tags:** Edit the Movie Title, Artist, Date, Genre, and Copyright information.
   - **Track Labeling:** Rename audio or subtitle tracks (e.g., change "Track 1" to "Director's Commentary").
   - **Chapter Management:** View, rename, or adjust timestamps for video chapters directly within the UI.

4. **Modern & Responsive UI:**
   - **Theme:** Built with `ttkbootstrap` for a clean, professional Dark Mode aesthetic.
   - **Embedded Tools:** Includes a built-in Language Code helper (ISO 639-2) and robust progress tracking.
   - **Threading:** All processing happens on background threads, ensuring the UI remains responsive even during heavy batch operations.

## Pre-requisites

1. `FFmpeg`: Ensure it is on your System PATH.
2. `Python 3.10+`: Ensure you have Python installed on your system. (Recommended Python 3.10.XX)
3. `ttkbootstrap 1.10.1`: Simply run `python3.10 -m pip install --upgrade ttkbootstrap==1.10.1` once in your terminal.

## Setup and Usage

1. Download this Repository. Unzip it.
2. To run the application, simply execute the main.py script from the root directory:

```bash
cd reTrack
python3.10 -u main.py
```

<h1></h1>

**This README.md file has been improved for overall readability (grammar, sentence structure, and organization) using AI tools.*
