# TunesApp

Two small, clean music players for Linux that use [mpv](https://mpv.io) as the engine. The window is only a remote control: mpv plays the audio, and the app sends it commands. No built-in player, no heavy UI toolkit, and low memory use, so you can leave it running in the background.

| App | What it is |
| --- | --- |
| **SimpleTunes** `deprecated`| The minimal version. Plain, fast, clean. |
| **TunesEnhanced** `v2.0.02` | The same features with a modern look: sidebar, rounded cards, light and dark themes, accent colours, and a settings page that can install missing dependencies. |

## Features

- Playlist tiles on a landing page. Each playlist is a folder of songs.
- Play, pause, next, previous, a seek slider, volume, shuffle and loop-song.
- Titles, artists and albums from file tags, plus cover art (embedded, or `cover.jpg` / `folder.jpg` next to the songs).
- Formats mpv supports, including mp3, ogg, opus, wav, flac, m4a, aac, wma and aiff.
- Video: playlists with mp4, mkv, webm or mov files get a video pane inside the window (needs X11 or XWayland).
- **YouTube Music import:** paste a playlist link and it downloads every track as MP3 with metadata and cover art, with a progress bar, elapsed time and a live log. yt-dlp and ffmpeg run in the background.
- Create playlists and add songs from inside the app.
- Keyboard: `Space` pauses, `←` and `→` skip 5 seconds.
- Spotify Importing via SpotDL.
- Album importing.
- Full library of all of your songs.
- Genre stacks are playlists of a certain genre.
- Automatic lyric syncing used lcrlib (full tutorial for lyrics in lyrics.txt)
- Lots of bug fixed in tunesenhanced. Full offline play.
- install all dependencies from the settings menu. 
TunesEnhanced also has:

- Dark and light themes, five accent colours, and two tile sizes.
- A **Settings** page that shows which dependencies are installed and has a **Download** button for each missing one. mpv and ffmpeg ask for your sudo password and install with your package manager. yt-dlp and deno install into your home folder, so they don't need a password.

## Install

```bash
git clone https://github.com/atoasdev/TunesApp.git
cd Tunes/TunesApp
chmod +x install.sh
./install.sh
```

The script:

1. installs mpv, ffmpeg, Python Tk, curl and unzip with pacman, dnf or apt (asks for sudo),
2. downloads yt-dlp to `~/.local/bin` and installs deno,
3. installs PyInstaller into `~/TunesApp/.venv` if you don't already have it,
4. compiles into `~/Tunes/TunesApp/`,
5. creates app menu and desktop shortcuts.

Options: `./install.sh --skip-deps` skips step 1 and 2, and `./install.sh --uninstall` removes the binaries and shortcuts (your music and settings are kept).

### Run without installing

```bash
python3 tunesenhanced_v2.0.02-beta-hotfix.py   # or simpletunes.py
```

You need Python 3 with Tk, mpv and ffmpeg. YouTube import also needs yt-dlp and deno.

## Where things live

| Path | What |
| --- | --- |
| `~/TunesApp/` | Compiled binaries |
| `~/Music/SimpleTunes/<playlist>/` | Your library. Each folder is a playlist. |
| `~/.config/tunes/library.json` | Settings, linked folders, volume, theme |

Both apps share the same library and settings, so playlists appear in either. Don't run both at the same time.

## Troubleshooting

- **MP3 conversion or mp4 playback fails on Fedora.** Fedora's `ffmpeg-free` can't do either. Enable [RPM Fusion](https://rpmfusion.org), then run `sudo dnf swap ffmpeg-free ffmpeg --allowerasing`.
- **YouTube downloads fail.** Update yt-dlp (`yt-dlp -U`) and check that `deno --version` works. YouTube now needs a JavaScript runtime for downloads.
- **Video pane is black.** The embedded video needs X11 or XWayland.
- **The app can't find yt-dlp or deno when launched from the menu.** It looks in `~/.local/bin` and `~/.deno/bin`. If you installed them elsewhere, put them in one of those.

## How it works

The app starts mpv with an IPC socket and sends it JSON commands (play, seek, shuffle). It reads mpv's property changes without threads or polling loops. Cover art comes from ffmpeg, and YouTube import is a yt-dlp subprocess whose output feeds the log. The UI is plain Tkinter, with rounded shapes drawn on canvases in TunesEnhanced.

## Status

TunesEnhanced is v2.0.02 beta, so expect rough edges. Bug reports are welcome.
