<p align="center"><img src="packaging/icon.png" width="104" alt=""></p>
<h1 align="center">Emzon</h1>
<p align="center">Open a game clip, cut what you don't need, save it. In a few seconds.</p>
<p align="center"><a href="https://github.com/iperuranio/Emzon/releases/latest/download/Emzon-Setup.exe"><b>Download Emzon for Windows</b></a></p>
<p align="center"><a href="https://emzon.metessi.dev/">Try cutting a clip on the site</a></p>
<p align="center"><a href="README.md">Italiano</a> &nbsp;&nbsp;&nbsp; English</p>

![The Emzon window: the video on top, below it the timeline with the part to keep between two violet lines](docs/images/main.webp)

NVIDIA ShadowPlay recordings run for minutes, but the part worth keeping is the last few seconds. Emzon opens the clip with the playhead already 30 seconds from the end, trims head and tail with one key each and saves in the background, so you can move straight to the next clip.

## How it works

![From the whole file to a zoom on the ending, then the head cut, the tail cut and the export](docs/images/cut.webp)

1. Drop a clip or a folder on the window.
2. Turn the wheel over the part you care about: the timeline zooms around the pointer.
3. `Q` removes everything before the playhead, `W` everything after it.
4. `Enter` saves the video, `A` the audio only.

## Features

- **Frame-accurate cuts.** The saved video starts and ends exactly where you put the cuts. Cut lines can be dragged, and the frame under them shows in the video.
- **Every audio track at once.** Game and microphone, which ShadowPlay records separately, play together, each with its own volume. In the saved file they become a single track, mixed the way you hear it.
- **Audio only, when that is all you need.** MP3, WAV or OGG, for a soundboard for instance.
- **A queue for exports.** Encoding uses NVENC on NVIDIA cards, or the CPU when NVENC is missing, and you keep working meanwhile.
- **The original stays as it is.** The copy goes next to the original with `_edited` in its name; `.webm` and `.avi` are saved as `.mp4`. In the settings you can pick a fixed folder, or replace the original, which moves to the Recycle Bin.
- **Light preview.** Heavy clips can play at half resolution. The saved file always comes from the original.
- **No account and no connection.** Your videos stay on your computer.

### The whole folder at hand

![The folder panel: the details of the open clip and a frame from every clip](docs/images/folder.webp)

The button next to `Apri` shows the details of the open clip and a frame from every clip in the folder, newest first. `PgUp` and `PgDn` move between them, and the cuts you made stay where you left them while Emzon is open.

### Audio files too

![The window with a sound open: the wave is as tall as the window, with the part to keep between two violet lines](docs/images/sound.webp)

A file that holds only audio opens the same way: the wave takes the place of the video, `Q` and `W` cut, `Enter` saves in the format chosen in the settings.

### Exports in a queue

![The render queue: an audio file already saved and a video in progress](docs/images/queue.webp)

Every export joins the queue with its own progress. When it is ready, a button shows it in its folder.

## Keys

| Key | Action |
| --- | --- |
| `Space` | Play or pause |
| `Q` | Cut everything before the playhead |
| `W` | Cut everything after the playhead |
| `Enter` | Save the video, or the audio of a file that has nothing else |
| `A` | Save the audio only |
| `←` `→` | Back or forward by 1 second |
| `Shift` + `←` `→` | Back or forward by one frame |
| `F` | Fit the selection, again for the whole file |
| `PgUp` `PgDn` | Previous or next clip |
| `1` … `9` | Mute or unmute a track |
| `Ctrl` + `O` | Open a file |
| `Ctrl` + `Shift` + `O` | Open a folder |

## Mouse on the timeline

| Gesture | Action |
| --- | --- |
| Click | Move the playhead, without starting playback |
| Drag | Scrub through the video |
| Wheel | Zoom in or out around the pointer |
| `Shift` + wheel, or drag with the wheel pressed | Move the view |
| Drag a cut line | Move the cut |
| Right click on a cut line | Remove the cut |

## Installation

You need 64-bit Windows 10 or 11. Hardware encoding needs an NVIDIA graphics card. The interface is in Italian.

1. Download [`Emzon-Setup.exe`](https://github.com/iperuranio/Emzon/releases/latest/download/Emzon-Setup.exe) and run it. It installs for your user, without administrator rights.
2. Windows may warn that the app is unrecognised, because it is not signed: choose **More info**, then **Run anyway**.

Emzon appears in the Start menu and under **Open with** for video and audio files. To update it, run the Setup of the new version; to remove it, use Windows Settings.

To run it without installing, download [`Emzon-win-x64.zip`](https://github.com/iperuranio/Emzon/releases/latest/download/Emzon-win-x64.zip), unzip it into a folder and run `Emzon.exe`.

It opens the video files `.mp4`, `.mkv`, `.mov`, `.m4v`, `.webm` and `.avi`, and the audio files `.mp3`, `.wav`, `.ogg`, `.opus`, `.flac`, `.m4a` and `.aiff`.

## Development

Emzon is written in Python with PySide6, libmpv and FFmpeg. It needs Python 3.12 or later.

```
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -m emzon
.venv/bin/python -m pytest
```

During development FFmpeg, FFprobe and libmpv come from the system: `brew install ffmpeg mpv` on macOS, `apt install python3-venv ffmpeg libmpv2` on Debian. The Windows build bundles pinned copies. The architecture is in [`docs/architecture.md`](docs/architecture.md), the interface rules in [`docs/design.md`](docs/design.md).

## License

GPL-3.0: see [`LICENSE`](LICENSE) and [`THIRD_PARTY.md`](THIRD_PARTY.md). The game in the pictures does not exist: it is a clip generated to try Emzon.
