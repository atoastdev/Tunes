#!/usr/bin/env python3
"""
TunesEnhanced 2.0.02-beta-hotfix — Deep OLED Glass Desktop Music Player.

Runtime: Python 3 + Tk, mpv. Recommended: ffmpeg, yt-dlp, deno, spotdl.
Optional: Pillow (PIL) for smooth anti-aliased rounded cover-art corners.
Zero Electron / Chromium / WebKit / OpenGL blur shader overhead (gaming-friendly).
"""
import base64
import cmath
import hashlib
import json
import math
import os
import queue
import random
import re
import select
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
from collections import OrderedDict
import tkinter as tk
import tkinter.font as tkfont
from tkinter import colorchooser, filedialog, messagebox, simpledialog

try:
    from PIL import Image as _PILImage, ImageDraw as _PILDraw, ImageTk as _PILImageTk
    HAS_PIL = True
except Exception:
    HAS_PIL = False

LOGO_PNG_B64 = "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAQlklEQVR4nNWba4xlR3HHf9V9zr0zc+e9O/bOjvHaq7WN1xZ2cOwgTIQTGRFFsiCBRShSFCFCQhLkPISioIAAfwmIBCUSURKUoAABgRFKZCKEiCA2Ads4JBhjDDbLetdrz3r2MY87jzv3nNNV+dDnPnd2XrtZQ0lnzp1z+lR3/bu6qrq6W9g9yQa/pe+CAzgAAkJAYBpU47vW3Tnr3E+Bx/DEZycwOO+i7zd9v3clxG6+EcCVV0fwaQRtXXuECRPUhKCCEX+P9nGtA04MKQXxzlgUw88rDsNhnDoPCO26t2hHQOwUgJaQvvy/uGCFAmhZ/gM49t8mzDaE+UyYzGO99RDvoz7ymE+NyYqxf9CYHTZuesg4QgRgc7HS8h7o1ZBtCbTdci3B89bDPa++YSSbPzety7bfRAcwBLzDEPPmPAgOAROcj1riN63XCOVdQ+xlFQ3xuYmIQnwu3mVSTWf9/uqppYdOLHbxSLuA2BKE7QDQUnMFbPKOQ6PF7MI9YSn7NZrhdmAfiauId9up7xKRYGqQh4AxR9V9V0bSB2yq8m+rT8ydLgsl9GrEBThtVVNklHP4cGVk8dS7dDF/lxjXuquHSW7dS3L9GG6mZjKcGnaZABCB9YLw/KoLP6lTPH6OcKyOBpuTsfQfKjU+unBsYYmoDRcepmwOQFv4oQNTt7rl7OM0wu3JbVMMvOVgqNw5jd8zICJOCCaXrfO7W+fFTI1Qb2r+2BzrXzjm82+9iKXyDKPp760+d+7rbAHChQBoCz88M3nE6vkn3FA6PHTvzcXgkUPOpYlzawEpDIdDRDbndqmpFMXMUBTzgg451NTWv/JcWPvI40k4s26Mpveunpr/GJuAcKEmJ0AxPDP5ZurFF9xVNUY+8qpQfcUV3i3meHMkSYJ3UXhBLp/wLbLSypkSTAlFoLCAjifkx5e0/qePEJ5ccDae/tHqC/N/wwVA2KjZHgi1a694BWcbj/qrhgfGPnGXpVcMu6QeSKsVEudx4nAiIHLZZe8ms2h6gilBC7IspxgSwnpuS+98MBTfm090Mn392sn5r1J2bPf3/W2PrurAgXR4eeERSZNbR//ptaF6416fLCvVaoXEJThxRK1/KUXvpgiCmlJoIMsyigHIzqzo0m99XcLZ9VNypd6y8szKfPlBO3ByXVxafj7UsuV30tBbB++9uajecoVP6oFqtUriOmr/0yM8gCAieOdIXUKlUsE3jPSqUVd7zyuDKPtZTN9HFNzT1fh+AIrJOw6NspS9O7ltyoaOHHJuIW+rvXeOny7B+0lwTkicp1Kp4BYLBu5+ma/cPaNWz94+cHj6auIQaAvi2l9GZKw5u3CPGDMDbzmoLk2cN9ce8y85qcVrU4qakDhP6j2uQAbeekil6mvJ2cZvEo1gK5Snu0vjfSl7s7t62Cqv2W9uLURr/9Mw5g1crYIbSrGwNRDOObxPkLVAesteSW6cMFvJ38j7ccQIUQDp1oCc104NWzP8fHLrXvETVS+FXZIxb2pcbJQoFcfKd2ZZ/f4cyfgAbigFNSzoht5dEJxzOBPcYOKTO64QK+zmgfv3vYwOACTlFw4oRl5MZxSmk+vHECcSg5yuQGenVDbMD1ewQrH1AtzOeJkayUiFU//4v5z80DfxwxX2vulG9v76YYZu2ItUPLqWoZkivsNbBBwSPZZCcv2YiXcDvp5fC5woZdaEzmQHXWnul8R5N1MzAiIX4+ON2CARlr/9POnkIAOHJtG1YkfKJIAFo/6NE0jicKnj9Ke+x7kv/pDaz00z+avXMX7XNaRTNcJq1vutRO9AobiZ4eAGfRKycHX52gHSAkBim3VQvBAnNmUzL2bYCxx/79c498DT+FrKgQ/+EpP33EBYyZAdaoJUS2U1SMYHsaAsP3KS+reeozI9wt433cj0O26L9qGPtRjIUAqpw4ow2Gldrw0o2dMZr7vVfDX8UMLq909z7oGnScYHCGsFc//8OJaF3Q2pLhtiQRHv8KNVkslBslMrnPvS09HW9LOWru8NRMS633SnsgB/6XydCNrIkdTHilOPqWG5XrwzUaNYbBDqTSxX3GBCMj6wrU/NXJRxuqMBUv6DmV1aZy/S6bmttGobTkKcENZyRn/xANf8xd2M3DGDeKGYbxCWmttrk4tzt1a6LtoALR/6vuZtK6l0kWQGCJIImuvmtkHAciOdGGTfb9/GnntuoHlyifrDJ1k/toipRcPblyvuFcHKjHQ/AIr4q7sB2CoPWZIaZoY4t3PVNovGTY1iaZ10qoY28s1BF7BCKRYa6HrBwIFxBm/Yi2UBbRR93/ZpH9Bupe4RDp0Tx6Hyn3YCs6yECIGySaZLDTeUkkwMIomwo2BHDal4sufr/PgdD/DUGz/HC3/1MOLd1lonxHIiaLOIYKzl53WAGjFh0v28NQQmTMgRR07M23/gtQ46NsAANcNMS13oa5VF4Ve/P8eZzz9JUW/G3twmCGaGqybM/t1/s/ifz6LrBbN/+xj1R07ia2m06NshkQhG39Cxsu1qpSZLW4SYwsuDIyAJAcGbcGpF8B4sBwQTQ00JqiTOoMt1mRp+uMLCV45y7N1fRdcyaq/Yx3Ufv4dkrIplypYkguVKfnYNP1JFKgmSerK51eiMLsr2GGpGMEVNy5Cm1AOHwFvaq1UuLlmpMN2QnuBHQDEKCwQNqHW0oAXF2S8+heWByv5RVp94kfrDJ3FDFdBtAFAyEi+duYJZHEoXRZ0MUaEBxXocPTjhwdOlrNM4mAYjrth0ewERVIxggVwLVLXU7rJrWirqBSs0+vlim4L3tnfz/3fILAofKEIRc4SifTEfwshKXJ5TFYdq/CcuV/VoAAIBJddAHgqCBcz67EF7IWqDKOyyUkf4PBTkWhBaBrA78mzhMBwBSDZi1SYRVKCwgChYYaQ+weO4/AsB/dTbEWpGUKXQgizkFARUYowRO6ZLO4812ohEAPpXalskgBNUjdwCptG4JOJIQ1y/lu7CLa/RMj52/pBoPyvLsgkPTHrKdURvlTG0jEPimI89X6BR+B6N7A5ybwJOwlQnH3BhAPpAUDNCELRwXQ2LPVFYIAs5IQRCKCg09LAyM/JQZqXVcEG6wq1eHkUoosHuKyfE3s5CQRHyTkrcQry31T62e6vMUQSgvmmZNjMzozAlAMEy1JS22RDIQ0EjZISQ4QNkoSjflpNMjEbIugCIatuupouHhizy7ionpXsOGmgUTULRjKtCZcimbdslW9ijH8Tbma00oB+EcjyZKUGUjvjxXYGSWU6wHG9CQQFd1sIwMitX180Qi886aZcODw15KxpDCqU7MNdWmTKzZd2Ct9u6PYoAODHm062nPi3GTuLVXVFpEMwZ5kAdvSFoq1j3UHTWWyaudWFiMJIgAz4CMJhgZbpLrDQNvuTVlQbbluAKHBw0VsRwzhLcnCFjcWdG2PLzzSsTwLkOQOfN7Pqe9b83Q4YSqCY0H32B/OkFdKlJet04tpzF8kaZ8NugEzal9lAzlofbHZ20NyPtH7wck98LkhlIxZP/eJGzv/M11h98oZPxdYIbihqh68WWvDYnNe66wnBiuDmLAKRemR1ubUt5aUgNGfSs/MvTMW1WS+lZi+lu2q5aWabCFIP7FRk3POZIMeaBmx4ykJ3FshfKv+2WDEgEqaWU/q1zdVeT7iL30F2LF8O7EoCjgJ9XjqBBd4BtaaHb41jkvIbusnkX9t0W8wBhbi3OOHcDQkvGRTHSaEetvQ9vu8plsReklmJrpbvKAm6suv15fIt2KkQihNlVrBF2vMgCoGj0qH5eOdoNQCtW2Q5PAcuV0bffRHrjJNooqB05RPXOaWw1783rCRv/blFh0ZU5ifet6g+GTFTbLnJHJADlnsSywxOgtQMT0W3aACfYekH68gmmPvU6wukG6cFRrCjHayswiTmpKJiXKGyLDCRxJAdGaPzHc7iSp6ulkLiNhfOCNQKDd80gFYet7Ux+AFoxVQ8AbdXfwSAWwRoFMpCQHhzDmmUQUfagNZXkmlHcaEqYb2JrBcnd48hQgq3kcX7RKBj93ZvR5YziWJ2BV0+z+sAx9Ow6Mlo5L72mpxsM/PJV1N58CF3Oe4OgbVMpY9nprVC4z8xuk5eLhs9C0TvnFoEs4GdqTP7la1j55I/w+2uMvvNmaGonVi8MGasy+aE7sUaB3zNA9c5pFu97jPzZehkcSDuBOnTPtUy8/w7Eu50vsPRkhdoy92qAeMlQw9bD9plL+8954FijoHrHPqqv2oeUPW5FV8MFyBXLokELc2tUb7+Sqc+8nuY3Z8mePIeu5CT7a1Rvv5LKK6ewrvI7Ed7WQwTcSWsFtQcABZBKZdbyddWTq+7iE5PEYbIWJz9WRnQbxg4t7UlcNKLV2NtDbzjYdrWWK7aad8LgnZAX9NSa00aBjFdOlk+VEgAoI2w/U53NT9iZcHTpyjL3dfFJrp02thxWutS71N2e3++UDPCO8OMlR665H/fHmW2/aadJFEiWvnFiUar+8eK7Z82WMuWiM7S7JKHjOVrXboRv8WoWmj92GvM8XT9y+Dhxj5BCBKCj6AYynP5rOLYs2bfn4pr6Szg9uGjSOLvMn1rU8MQ8Mlz9dz74UEG5IYy+2XnMLswMfFGDzjc//xNXDoOfXVKDiqd5/1Gnq3kukwOfLN+0J/4tAFqeIFn5n1NnZazysfybL0rzy88FmajCbvL9LzUFQ8Yq5I/OFdmXTjgZST638sypHxFdf+uoTU+q1IjI+EqNj1rKs2sf/m4SjtdVaj9jQ0ENKg5dynT1vu84zcNSMSzvozPk28L0b4hQQBaOLSzJePVtembdlv/kYbNmoTKY/GxoQjBIHVJxtvKeR0N4ZskxXv2D9eOLJ6C9R7BNG+0ICUC6cvzsQzaa3hueXPD1tz9EOLOmMjEQK9jpJORykBoUioymWDNo/V3/FfKvn0plovLh1efPfYbOWaIeupBvEcoDE7WZyT+Uheyv3fQQQ++9rajefZVHTWy16ADxEnnLtiI7kMEEKt7yR+fC6n3fScIzS8hE5cPLs/N/xibnhzZrehuE0QNTvxIWmn8vxoHK62YY+I3riuSWPU6G0riuWGy0W/P/mYQ4a3RiNAvLn1rU5v1Hk+xLJ9A8nHNj1T9efuHcp+kYvQ3H71Z91wZh+NC+KZabf25L2duk6keTwxOkv3Al/voxc1fVVIZSY6Ntam1qJcC32ofVaqdsDGkZUtt6ITq7JuHokssfO014Yh5dzTMZST/rh6r3LT039yzbODm2zfQHnvKkxdj1V14blppvteXiDZbrzZK4mgwm5RaZLo6XWiO6+QpYMKxRYLk2xcsPGal8mdHKZ1d/Mlcu+1yaY3Pd5VpA5K0n4y/fd6BYLq7RZnG1MxtQEDPn4qJeEIdr7Tsq7671e2PStohx1ZO4SSkOMIkblggmIoaQyWBy0g+7E/Uf/P4x5IMt1eme4G3ZDTudUUPnrLCygVU9j6sQD07zfuHBBx0jK/HtsYPC4bLMU8DBY7Gxy8Mxb8/9ipferWoXFseXV6Azhralg7ux392zeaH/8PRGB6fz4NrZRjVheKNFM4jLVdJaBo6p6yWnuHOdxG3vAWrl/N7e0eC7GAfW38/9wAiHEHLkvKPzrWPzU+UXZ8q7c3beEfoU42iP0HT97hd2x5bn/wBHZ6g6A9fxawAAAABJRU5ErkJggg=="
VERSION = "2.0.02-beta-hotfix"
CONFIG = os.path.expanduser("~/.config/tunes/library.json")
LIB = os.path.expanduser("~/Music/SimpleTunes")
VIDEO = (".mp4", ".mkv", ".webm", ".mov")
EXTS = (".mp3", ".ogg", ".oga", ".opus", ".wav", ".flac", ".m4a", ".aac", ".wma", ".aiff") + VIDEO
os.environ["PATH"] += ":" + ":".join(
    os.path.expanduser(d) for d in ("~/.local/bin", "~/.deno/bin", "~/.local/share/pipx/venvs/spotdl/bin")
)

LYRICS_SOURCES = [
    ("LRCLIB", "https://lrclib.net", "Free, open-source synced .lrc lyrics database and open API."),
    ("LrcSong", "https://lrcsong.com", "Search 3M+ LRCLIB tracks and download synced .lrc files free."),
    ("Subtitle Tools", "https://subtitletools.com", "Browser-based timed lyrics editor with automatic LRCLIB lookup."),
    ("LRCGET", "https://github.com/tranxuanthang/lrcget", "Open-source desktop utility for bulk .lrc downloads."),
]

CHANGELOG = [
    ("2.0.02-beta-hotfix", "Current hotfix", [
        "Fixed rounded-rectangle drawing (rr) to use true circular-arc geometry instead of flattened B-spline polygons.",
        "Fixed OledSegment (Settings & Library tabs) clipping into a box by sizing the pill capsule directly from real button font metrics and hiding inactive tab borders/sheen.",
        "Fixed Queue, Playlist, Collection, and Recently Added getting cut off by using crisp non-nested hairline containers and packing right-side action buttons before expanding text.",
        "Fixed Import music log getting cut off by removing the nested OledCard inside the progress card and adding a dedicated slim OledScrollbar.",
        "Fixed Settings accent swatch overflow, hardcoded Changelog/Tools wraplengths, and dynamic OledCard height syncing inside ScrollArea.",
        "Fixed right-side button clipping in Lyrics header, Track rows, Mini-tracks, and Queue items when song titles are long.",
        "Preserved missing globals fix (_COVER_CACHE, _LRC_RE) and Tile._ren_bounds init fix from v2.0-beta.",
    ]),
    ("2.0-beta", "Previous beta", [
        "Complete GUI overhaul to match the Deep OLED liquid-glass web preview while staying pure Python/Tkinter (low RAM, near-zero VRAM).",
        "Added true rounded hairline-glass OledCard panels with subtle top-edge sheen replacing flat square Tk frames.",
        "Added rounded pill inputs (OledInput), segmented capsule tab bars (OledSegment), and ultra-slim 6px rounded scrollbars (OledScrollArea).",
        "Added CoverCanvas rounded-square artwork with smooth Pillow clipping (when installed) and deterministic geometric vector covers (rings, bars, horizon, arc, grid, pulse).",
        "Upgraded Playlist cards with inline circular rename pencil buttons and rounded hover play badges matching the web preview.",
        "Upgraded audio visualiser to smooth rounded capsule bars that halt redraws when paused or disabled.",
        "Preserved all v1.3 features: Library deduplication, persistent auto-resetting Import progress, custom hex accent picker, 12 themes, LRCLIB sources, and mpv/ffmpeg/yt-dlp/deno/spotdl integration.",
    ]),
    ("1.3.0", "Stable release", [
        "Fixed Library -> Songs rendering blank and upgraded Songs to rounded square cover tiles.",
        "Fixed duplicate songs in Library when the same track exists in multiple playlists.",
        "Fixed Homepage not scrolling and improved nested mousewheel handling.",
        "Fixed Import progress resetting on tab switch and added 3-second auto-reset after completion.",
        "Added editable playlist names with metadata migration, custom hex accent picker, Changelog tab, and LRCLIB synced-lyrics sources.",
    ]),
    ("1.2.0", "Previous release", [
        "Refined theme palette system with 11 built-in dark and light presets.",
        "Improved background cover-art extraction queue and thumbnail LRU cache cap (32 entries).",
        "Added non-blocking mpv process reaping and single-owner FFT spectrum analyzer lifecycle.",
    ]),
    ("1.1.0", "Earlier release", [
        "Added Album import flow, Genre stacks, Queue management view, and Spotify public embed fallback.",
    ]),
    ("1.0.0", "Initial release", [
        "Launched native Python/Tkinter desktop player integrating mpv, ffmpeg, yt-dlp, deno, and spotdl.",
    ]),
]

THEMES = {
    "OLED Glass": dict(BG="#030406", SIDE="#06070a", PANEL="#0b0d12", PANEL2="#12151d", HOVER="#1a1f2b", TEXT="#f3f5f8", DIM="#8b95a5", BORDER="#1d222e"),
    "Spotify Noir": dict(BG="#0b0e11", SIDE="#080a0d", PANEL="#151a1f", PANEL2="#1e252c", HOVER="#29323b", TEXT="#f4f7f9", DIM="#95a1ad", BORDER="#28313a"),
    "YT Music": dict(BG="#09090b", SIDE="#060607", PANEL="#16161a", PANEL2="#222227", HOVER="#303038", TEXT="#f5f5f7", DIM="#a7a7b2", BORDER="#2b2b33"),
    "AMOLED Pure": dict(BG="#000000", SIDE="#000000", PANEL="#0c0e10", PANEL2="#15191d", HOVER="#20262c", TEXT="#ffffff", DIM="#8c98a5", BORDER="#1d242b"),
    "Midnight Glass": dict(BG="#0d1220", SIDE="#090d18", PANEL="#172036", PANEL2="#202d49", HOVER="#2c3c5e", TEXT="#edf3ff", DIM="#96a7c7", BORDER="#2a3959"),
    "Catppuccin": dict(BG="#181825", SIDE="#11111b", PANEL="#1e1e2e", PANEL2="#29293d", HOVER="#36364d", TEXT="#cdd6f4", DIM="#9399b2", BORDER="#35354c"),
    "Nord Aurora": dict(BG="#222831", SIDE="#1c222b", PANEL="#2e3440", PANEL2="#3b4252", HOVER="#434c5e", TEXT="#eceff4", DIM="#aab4c4", BORDER="#434c5e"),
    "Synthwave": dict(BG="#120d24", SIDE="#0d081c", PANEL="#201639", PANEL2="#2d1e4d", HOVER="#3e2a64", TEXT="#fff0fb", DIM="#bba4d6", BORDER="#432d6d"),
    "Forest": dict(BG="#0c1512", SIDE="#08100d", PANEL="#15231d", PANEL2="#1e3129", HOVER="#2a4338", TEXT="#ecf7f1", DIM="#98b5a6", BORDER="#294338"),
    "Sakura Night": dict(BG="#190f17", SIDE="#120a10", PANEL="#271822", PANEL2="#35222f", HOVER="#472e40", TEXT="#fff0f7", DIM="#c5a3b6", BORDER="#462d3e"),
    "Daylight": dict(BG="#f3f5f8", SIDE="#e8ecf2", PANEL="#ffffff", PANEL2="#f7f8fb", HOVER="#e8edf4", TEXT="#141922", DIM="#687386", BORDER="#dfe5ee"),
    "Warm Sand": dict(BG="#f5f0e8", SIDE="#ebe4d9", PANEL="#fffaf3", PANEL2="#f7f1e8", HOVER="#eae1d4", TEXT="#29231e", DIM="#786e63", BORDER="#e2d8ca"),
}
THEME_PREVIEW_ACCENTS = {
    "OLED Glass": "#35d7e5", "Spotify Noir": "#1ed760", "YT Music": "#ff4e45",
    "AMOLED Pure": "#4c9aff", "Midnight Glass": "#60a5fa", "Catppuccin": "#cba6f7",
    "Nord Aurora": "#88c0d0", "Synthwave": "#ff70c6", "Forest": "#4be39a",
    "Sakura Night": "#ff7eb6", "Daylight": "#1ed760", "Warm Sand": "#d97706",
}
ACCENTS = {
    "Cyan": "#35d7e5", "Mint": "#1ed760", "Sky": "#4c9aff", "Violet": "#9b7bff",
    "Pink": "#f06595", "Coral": "#ff6b5f", "Amber": "#f5b83d", "Lime": "#b5e853",
    "Teal": "#2fc4a8", "Ice": "#b9d9ff",
}
THEMES["Dark"] = THEMES["Spotify Noir"]
THEMES["Light"] = THEMES["Daylight"]
ACCENTS["Blue"] = ACCENTS["Sky"]

USAGE = """TUNESENHANCED 2.0-beta — QUICK GUIDE

WHAT'S NEW IN 2.0-beta
  Complete Deep OLED liquid-glass UI overhaul matching the web preview:
  rounded hairline-glass cards, capsule segmented tabs, pill inputs,
  thin 6px rounded scrollbars, geometric vector rounded-square cover art,
  circular transport controls, and smooth rounded-bar spectrum visualiser.
  Still pure Python + Tk + mpv (minimal RAM and near-zero VRAM while gaming).

OPTIONAL ROUNDED PHOTO THUMBNAILS
  Install Pillow (`pip install pillow` or `python3-pillow` / `python-pillow`)
  for anti-aliased rounded corners on embedded MP3 cover artwork. Without it,
  TunesEnhanced automatically frames embedded art cleanly or draws crisp
  geometric rounded-square vector covers.

SYNCED LYRICS WEBSITES
  LRCLIB:          https://lrclib.net (open-source synced .lrc database)
  LrcSong:         https://lrcsong.com (search 3M+ LRCLIB tracks free)
  Subtitle Tools:  https://subtitletools.com (online LRC editor + LRCLIB)
  LRCGET:          https://github.com/tranxuanthang/lrcget (bulk downloader)

DEPENDENCIES
  Arch / CachyOS:   sudo pacman -S mpv ffmpeg tk deno pipx && pipx install "yt-dlp[default]" spotdl
  Fedora / Nobara:  sudo dnf install mpv python3-tkinter pipx && pipx install "yt-dlp[default]" spotdl
  Debian / Ubuntu:  sudo apt install mpv ffmpeg python3-tk pipx && pipx install "yt-dlp[default]" spotdl

PLAYBACK SHORTCUTS
  Space: Play/Pause   Left/Right: Seek +/-5s   Ctrl+L: Lyrics   Ctrl+K: Search
"""


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    av = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    bv = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(av, bv))


def is_hex_color(value):
    return isinstance(value, str) and bool(re.fullmatch(r"#[0-9a-fA-F]{6}", value.strip()))


def is_light_theme(name):
    return name in ("Daylight", "Warm Sand", "Light")


def apply_theme(d):
    g = globals()
    tname = d.get("theme") or "OLED Glass"
    t = THEMES.get(tname, THEMES["OLED Glass"])
    for k, v in t.items():
        g[k] = v
    custom = d.get("accent_custom")
    accent = d.get("accent")
    if is_hex_color(accent):
        g["ACCENT"] = accent.strip().lower()
    elif accent == "Custom" and is_hex_color(custom):
        g["ACCENT"] = custom.strip().lower()
    else:
        g["ACCENT"] = ACCENTS.get(accent, ACCENTS["Cyan"])
    r, gr, b = (int(g["ACCENT"][i:i + 2], 16) for i in (1, 3, 5))
    g["ON"] = "#06080b" if 0.299 * r + 0.587 * gr + 0.114 * b > 145 else "#ffffff"
    g["IS_LIGHT"] = is_light_theme(tname)
    g["HAIRLINE"] = mix(g["BORDER"], g["TEXT"], 0.13 if g["IS_LIGHT"] else 0.10)
    g["GLASS_SHEEN"] = mix(g["PANEL"], "#ffffff", 0.55 if g["IS_LIGHT"] else 0.08)
    g["GLASS"] = mix(g["PANEL"], g["PANEL2"], 0.35)
    g["SOFT"] = mix(g["BG"], g["ACCENT"], 0.15)
    g["SOFT_SIDE"] = mix(g["SIDE"], g["ACCENT"], 0.15)


apply_theme({})
FONT = "Plus Jakarta Sans"
MONO = "JetBrains Mono"


def choose_font(root):
    global FONT, MONO
    try:
        fam = {f.lower(): f for f in tkfont.families(root)}
        for candidate in ("plus jakarta sans", "dm sans", "inter", "sf pro text", "segoe ui", "cantarell", "dejavu sans"):
            if candidate in fam:
                FONT = fam[candidate]
                break
        for candidate in ("jetbrains mono", "fira code", "ibm plex mono", "dejavu sans mono", "liberation mono"):
            if candidate in fam:
                MONO = fam[candidate]
                return
    except tk.TclError:
        pass


def songs_in(folder):
    found = []
    try:
        for root, dirs, files in os.walk(folder):
            dirs.sort(key=str.lower)
            found += [os.path.join(root, f) for f in sorted(files, key=str.lower) if f.lower().endswith(EXTS)]
    except OSError:
        pass
    return found


def _cover_png_bytes(path, size):
    """Worker-thread only: return encoded PNG bytes; never touch Tk objects here."""
    if not path or not shutil.which("ffmpeg"):
        return b""
    folder = os.path.dirname(path)
    images = [os.path.join(folder, n + e) for n in ("cover", "folder", "Cover", "Folder")
              for e in (".jpg", ".png") if os.path.isfile(os.path.join(folder, n + e))]
    for src in [path] + images:
        try:
            proc = subprocess.run(
                ["ffmpeg", "-nostdin", "-threads", "1", "-v", "quiet", "-i", src, "-an", "-frames:v", "1", "-vf",
                 f"scale={size}:{size}:force_original_aspect_ratio=increase,crop={size}:{size}",
                 "-f", "image2pipe", "-vcodec", "png", "-"],
                stdin=subprocess.DEVNULL, capture_output=True, timeout=3)
            if proc.stdout:
                return proc.stdout
        except (subprocess.TimeoutExpired, OSError):
            pass
    return b""


def track_label(path):
    name = os.path.splitext(os.path.basename(path))[0]
    clean = re.sub(r"^\d+\s*-\s*", "", name)
    if " - " in clean:
        title, artist = clean.split(" - ", 1)
        return title.strip(), artist.strip()
    return clean.strip(), "Local library"


_TAG_CACHE = OrderedDict()
_ID3_GENRE_NAMES = {0: "Blues", 1: "Classic Rock", 2: "Country", 3: "Dance", 4: "Disco", 5: "Funk",
                    7: "Hip-Hop", 8: "Jazz", 9: "Metal", 13: "Pop", 14: "R&B", 15: "Rap", 17: "Rock",
                    18: "Techno", 32: "Classical", 34: "Folk", 80: "Folk", 116: "Electronic"}


def _id3_text(data):
    if not data:
        return ""
    enc, body = data[0], data[1:]
    try:
        if enc == 0:
            text = body.decode("latin-1", "replace")
        elif enc == 1:
            text = body.decode("utf-16", "replace")
        elif enc == 2:
            text = body.decode("utf-16-be", "replace")
        else:
            text = body.decode("utf-8", "replace")
    except (UnicodeError, LookupError):
        text = body.decode("utf-8", "replace")
    return text.split("\x00")[0].strip()


def read_id3_tags(path):
    """Fast stdlib MP3 tag reader (ID3v2.3/2.4 plus ID3v1 fallback), cached by mtime."""
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        return {}
    cached = _TAG_CACHE.get(path)
    if cached and cached[0] == mtime:
        return dict(cached[1])
    tags = {}
    try:
        with open(path, "rb") as f:
            hdr = f.read(10)
            if len(hdr) == 10 and hdr[:3] == b"ID3":
                ver = hdr[3]
                size = ((hdr[6] & 127) << 21) | ((hdr[7] & 127) << 14) | ((hdr[8] & 127) << 7) | (hdr[9] & 127)
                body = f.read(min(size, 2 * 1024 * 1024))
                pos = 0
                if hdr[5] & 0x40 and len(body) >= 4:
                    ext = int.from_bytes(body[:4], "big") if ver == 3 else ((body[0] & 127) << 21) | ((body[1] & 127) << 14) | ((body[2] & 127) << 7) | (body[3] & 127)
                    pos = ext if ver == 3 else ext
                while pos + 10 <= len(body):
                    fid = body[pos:pos + 4]
                    if fid == b"\x00\x00\x00\x00":
                        break
                    raw_size = body[pos + 4:pos + 8]
                    if ver == 4:
                        fsize = ((raw_size[0] & 127) << 21) | ((raw_size[1] & 127) << 14) | ((raw_size[2] & 127) << 7) | (raw_size[3] & 127)
                    else:
                        fsize = int.from_bytes(raw_size, "big")
                    if fsize < 1 or pos + 10 + fsize > len(body):
                        break
                    if fid in (b"TIT2", b"TPE1", b"TALB", b"TCON"):
                        key = {b"TIT2": "title", b"TPE1": "artist", b"TALB": "album", b"TCON": "genre"}[fid]
                        val = _id3_text(body[pos + 10:pos + 10 + fsize])
                        if val and key not in tags:
                            tags[key] = val
                    pos += 10 + fsize
            # ID3v1 fallback for title/artist/album/genre byte.
            try:
                f.seek(-128, os.SEEK_END)
                tail = f.read(128)
                if len(tail) == 128 and tail[:3] == b"TAG":
                    tags.setdefault("title", tail[3:33].split(b"\x00")[0].decode("latin-1", "ignore").strip())
                    tags.setdefault("artist", tail[33:63].split(b"\x00")[0].decode("latin-1", "ignore").strip())
                    tags.setdefault("album", tail[63:93].split(b"\x00")[0].decode("latin-1", "ignore").strip())
                    if "genre" not in tags and tail[127] in _ID3_GENRE_NAMES:
                        tags["genre"] = _ID3_GENRE_NAMES[tail[127]]
            except OSError:
                pass
    except OSError:
        pass
    if "genre" in tags:
        gm = re.fullmatch(r"\(?(\d{1,3})\)?", tags["genre"])
        if gm and int(gm.group(1)) in _ID3_GENRE_NAMES:
            tags["genre"] = _ID3_GENRE_NAMES[int(gm.group(1))]
    _TAG_CACHE[path] = (mtime, dict(tags))
    while len(_TAG_CACHE) > 4096:
        _TAG_CACHE.popitem(last=False)
    return tags


class SpectrumAnalyzer:
    """Single-owner FFT spectrum worker. Never blocks or calls Tk on the UI thread."""
    def __init__(self, bars=32):
        self.player = None
        self.nbars = max(8, int(bars))
        self.bars = [0.025] * self.nbars
        self.lock = threading.Lock()
        self.stop_ev = threading.Event()
        self.thread = None
        self.generation = 0
        self._procs = set()
        self.sample_rate = 12000
        self.n = 512                       # 42.7 ms FFT window
        self.hop = 480                     # 40 ms hop -> at most 25 spectra/sec
        self.window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (self.n - 1)) for i in range(self.n)]
        self.rev = [int(f"{i:09b}"[::-1], 2) for i in range(self.n)]
        self.twiddles = []
        length = 2
        while length <= self.n:
            self.twiddles.append([cmath.exp(-2j * math.pi * k / length) for k in range(length // 2)])
            length *= 2
        self.band_bins = self._make_bands(self.nbars)

    def _make_bands(self, count):
        sr, n = self.sample_rate, self.n
        max_f = min(5400.0, sr * 0.45)
        freqs = [42.0 * ((max_f / 42.0) ** (i / max(1, count - 1))) for i in range(count)]
        edges = [freqs[0] / 1.12]
        for a, b in zip(freqs, freqs[1:]):
            edges.append(math.sqrt(a * b))
        edges.append(freqs[-1] * 1.12)
        result = []
        for lo, hi in zip(edges, edges[1:]):
            b0 = max(1, int(lo * n / sr))
            b1 = min(n // 2 - 1, max(b0, int(math.ceil(hi * n / sr))))
            result.append((b0, b1))
        return result

    def set_bars(self, count):
        """Change band count in place—never orphan the worker or its ffmpeg process."""
        count = max(8, min(64, int(count)))
        with self.lock:
            self.nbars = count
            self.band_bins = self._make_bands(count)
            self.bars = [0.025] * count

    def _fft_mags(self, pcm_values):
        a = [complex(pcm_values[i] * self.window[i] / 32768.0, 0.0) for i in self.rev]
        size = 2
        for tw in self.twiddles:
            half = size // 2
            for base in range(0, self.n, size):
                for k, w in enumerate(tw):
                    u = a[base + k]
                    v = a[base + k + half] * w
                    a[base + k] = u + v
                    a[base + k + half] = u - v
            size *= 2
        return [abs(a[k]) for k in range(1, self.n // 2)]

    def _cancel_workers(self):
        self.stop_ev.set()
        with self.lock:
            procs = list(self._procs)
        for proc in procs:
            try:
                proc.terminate()           # non-blocking; worker performs wait/kill
            except (OSError, ProcessLookupError):
                pass

    def start(self, path, position=0):
        self._cancel_workers()             # zero joins / zero main-thread waits
        self.stop_ev = threading.Event()
        ev = self.stop_ev
        self.generation += 1
        gen = self.generation
        self.path = path
        if path and shutil.which("ffmpeg"):
            self.thread = threading.Thread(target=self._run, args=(path, float(position or 0), gen, ev), daemon=True)
            self.thread.start()
        else:
            with self.lock:
                self.bars = [0.025] * self.nbars

    def _run(self, path, position, gen, stop_ev):
        cmd = ["ffmpeg", "-nostdin", "-threads", "1", "-v", "quiet", "-ss", f"{max(0, position):.2f}",
               "-i", path, "-vn", "-sn", "-dn", "-ac", "1", "-ar", str(self.sample_rate),
               "-f", "s16le", "-"]
        raw = bytearray()
        frame_bytes = self.hop * 2
        window_bytes = self.n * 2
        next_t = time.monotonic()
        expected_pos = position
        last_seek_check = time.monotonic()

        while not stop_ev.is_set() and gen == self.generation:
            proc = None
            restart_pos = None
            try:
                run_cmd = ["ffmpeg", "-nostdin", "-threads", "1", "-v", "quiet", "-ss", f"{max(0, position):.2f}",
                           "-i", path, "-vn", "-sn", "-dn", "-ac", "1", "-ar", str(self.sample_rate), "-f", "s16le", "-"]
                proc = subprocess.Popen(run_cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL, bufsize=0)
            except OSError:
                return
            with self.lock:
                self._procs.add(proc)
            fd = proc.stdout.fileno()
            try:
                while not stop_ev.is_set() and gen == self.generation:
                    state = getattr(self.player, "state", None) or {}
                    if state.get("pause"):
                        next_t = time.monotonic()
                        stop_ev.wait(0.05)
                        continue
                    now = time.monotonic()
                    if now - last_seek_check > 0.25:
                        last_seek_check = now
                        try:
                            cur = float(state.get("time-pos") or 0)
                            if cur > 0 and abs(cur - expected_pos) > 1.0:
                                restart_pos = cur
                                break
                        except (TypeError, ValueError):
                            pass
                    ready, _, _ = select.select([fd], [], [], 0.05)
                    if not ready:
                        continue
                    chunk = os.read(fd, frame_bytes)
                    if not chunk:
                        restart_pos = float(state.get("time-pos") or 0)
                        break
                    raw.extend(chunk)
                    if len(raw) < window_bytes:
                        continue
                    block = bytes(raw[:window_bytes])
                    del raw[:frame_bytes]
                    vals = struct.unpack(f"<{self.n}h", block)
                    mags = self._fft_mags(vals)
                    with self.lock:
                        bands = list(self.band_bins)
                        old = list(self.bars)
                    out = []
                    for b0, b1 in bands:
                        s = max(0, b0 - 1)
                        e = min(len(mags), max(s + 1, b1))
                        amp = max(mags[s:e]) / (self.n * 0.25)
                        out.append(min(1.0, math.log1p(amp * 42.0) / 4.0))
                    with self.lock:
                        self.bars = [round(max(.025, b * .58 + o * .42), 3) for b, o in zip(out, old)]
                    expected_pos += self.hop / self.sample_rate
                    next_t += self.hop / self.sample_rate
                    delay = next_t - time.monotonic()
                    if delay > 0:
                        stop_ev.wait(delay)
                    elif delay < -0.2:
                        next_t = time.monotonic()
            except (OSError, ValueError, struct.error):
                pass
            finally:
                with self.lock:
                    self._procs.discard(proc)
                try:
                    proc.terminate()
                    proc.wait(timeout=.15)
                except Exception:
                    try:
                        proc.kill()
                        proc.wait(timeout=.15)
                    except Exception:
                        pass
                try:
                    proc.stdout.close()
                except Exception:
                    pass
            if stop_ev.is_set() or gen != self.generation:
                return
            # Track looped in mpv or an external seek occurred. Retry gently, never spin.
            position = restart_pos if restart_pos is not None else float(getattr(self.player, "state", {}).get("time-pos") or 0)
            raw.clear()
            expected_pos = position
            next_t = time.monotonic()
            stop_ev.wait(0.2)

    def snapshot(self):
        with self.lock:
            return list(self.bars)

    def close(self):
        self._cancel_workers()
        self.generation += 1
        with self.lock:
            self.bars = [0.025] * self.nbars




_COVER_CACHE = OrderedDict()
_LRC_RE = re.compile(r"\[(\d{1,3}):(\d{1,2}(?:\.\d{1,3})?)\]")


def lrc_stamp(seconds):
    seconds = max(0.0, float(seconds))
    m, s = divmod(seconds, 60)
    return f"[{int(m):02d}:{s:05.2f}]"


def parse_lyrics(text):
    timed, plain = [], []
    for raw in (text or "").splitlines():
        stamps = _LRC_RE.findall(raw)
        clean = _LRC_RE.sub("", raw).strip()
        if stamps:
            for m, s in stamps:
                timed.append((int(m) * 60 + float(s), clean))
        elif clean:
            plain.append(clean)
    timed.sort(key=lambda x: x[0])
    return timed if timed else [(None, line) for line in plain]


def shift_lrc(text, delta):
    def repl(m):
        return lrc_stamp(int(m.group(1)) * 60 + float(m.group(2)) + delta)
    return _LRC_RE.sub(repl, text)


def clean_timestamp(text):
    return _LRC_RE.sub("", text).strip()


# ---------- Low-VRAM Deep OLED Glass UI Primitives ----------

def rr(c, x1, y1, x2, y2, r, **kw):
    """Crisp rounded rectangle polygon using true circular-arc corner vertices."""
    if x2 <= x1 or y2 <= y1:
        return None
    r = max(1.0, min(float(r), (x2 - x1) / 2.0, (y2 - y1) / 2.0))
    steps = 8 if r >= 10 else 5
    pts = []
    corners = (
        (x2 - r, y1 + r, -90, 0),
        (x2 - r, y2 - r, 0, 90),
        (x1 + r, y2 - r, 90, 180),
        (x1 + r, y1 + r, 180, 270),
    )
    for cx, cy, a0, a1 in corners:
        for i in range(steps + 1):
            ang = math.radians(a0 + (a1 - a0) * i / steps)
            pts.append(cx + r * math.cos(ang))
            pts.append(cy + r * math.sin(ang))
    kw.pop("smooth", None)
    return c.create_polygon(pts, **kw)


def _rounded_tk_photo(png_bytes, size, radius=14):
    """Convert PNG bytes to a PhotoImage, applying rounded-square mask if Pillow is installed."""
    if HAS_PIL:
        try:
            import io
            img = _PILImage.open(io.BytesIO(png_bytes)).convert("RGBA")
            img = img.resize((size, size), _PILImage.LANCZOS)
            mask = _PILImage.new("L", (size, size), 0)
            draw = _PILDraw.Draw(mask)
            draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
            img.putalpha(mask)
            return _PILImageTk.PhotoImage(img)
        except Exception:
            pass
    try:
        return tk.PhotoImage(data=png_bytes)
    except tk.TclError:
        return None


_COVER_PALETTES = [
    ("#0f1d2e", "#1e3a5f", "#35d7e5"),
    ("#151226", "#2b1d4a", "#9b7bff"),
    ("#0d1924", "#1b3648", "#4c9aff"),
    ("#22101d", "#452038", "#f06595"),
    ("#0d1b16", "#1a352b", "#2fc4a8"),
    ("#21170c", "#473116", "#f5b83d"),
    ("#101820", "#1f2e3d", "#b9d9ff"),
    ("#1b1210", "#3a221c", "#ff6b5f"),
]
_COVER_MOTIFS = ("rings", "bars", "horizon", "arc", "grid", "pulse")


def _cover_style_for(seed_text):
    h = int(hashlib.md5((seed_text or "tunes").encode("utf-8", "ignore")).hexdigest()[:8], 16)
    return _COVER_PALETTES[h % len(_COVER_PALETTES)], _COVER_MOTIFS[(h // 8) % len(_COVER_MOTIFS)]


def draw_cover_art(canvas, x, y, size, seed_text="", radius=14, photo=None):
    """Draw rounded-square cover artwork or crisp deterministic geometric motif (web-preview parity)."""
    x2, y2 = x + size, y + size
    pal, motif = _cover_style_for(seed_text)
    c1, c2, c3 = pal
    if photo is not None:
        rr(canvas, x, y, x2, y2, radius, fill=PANEL2, outline=BORDER, width=1)
        canvas.create_image(x + size / 2, y + size / 2, image=photo)
        # Subtle hairline rounded frame overlay
        if HAS_PIL:
            rr(canvas, x + 0.5, y + 0.5, x2 - 0.5, y2 - 0.5, radius, fill="", outline=mix(BORDER, TEXT, 0.08), width=1)
        return
    # Layered diagonal backdrop
    rr(canvas, x, y, x2, y2, radius, fill=c1, outline=mix(BORDER, c3, 0.20), width=1)
    rr(canvas, x + size * 0.14, y + size * 0.14, x2 - 2, y2 - 2, max(4, radius - 3), fill=mix(c1, c2, 0.72), outline="")
    cx, cy = x + size / 2, y + size / 2
    s = size / 120.0
    if motif == "rings":
        for rad, col_t, lw in ((40, 0.30, 1.1), (27, 0.48, 1.3), (14, 0.68, 1.5)):
            canvas.create_oval(cx - rad * s, cy - rad * s, cx + rad * s, cy + rad * s,
                               outline=mix(c2, c3, col_t), width=max(1, lw))
        canvas.create_oval(cx - 5 * s, cy - 5 * s, cx + 5 * s, cy + 5 * s, fill=c3, outline="")
    elif motif == "bars":
        heights = (28, 52, 74, 42, 68, 36, 22)
        for i, bh in enumerate(heights):
            bx = x + (24 + i * 12) * s
            half = (bh / 2) * s
            rr(canvas, bx - 3 * s, cy - half, bx + 3 * s, cy + half, max(2, 3 * s),
               fill=mix(c2, c3, 0.45 + (i % 3) * 0.22), outline="")
    elif motif == "horizon":
        canvas.create_oval(cx - 22 * s, cy - 30 * s, cx + 22 * s, cy + 14 * s, fill=mix(c2, c3, 0.30), outline="")
        canvas.create_oval(cx - 13 * s, cy - 21 * s, cx + 13 * s, cy + 5 * s, fill=mix(c2, c3, 0.65), outline="")
        for i in range(5):
            ly = y + (66 + i * 7.5) * s
            pad = (18 + i * 5) * s
            canvas.create_line(x + pad, ly, x2 - pad, ly, fill=mix(c2, c3, 0.62 - i * 0.1), width=max(1, 1.5 * s))
    elif motif == "arc":
        for rad, start, extent, lw in ((44, 0, 90, 2.0), (32, 0, 90, 1.6), (20, 0, 90, 1.3)):
            canvas.create_arc(x + 22 * s - rad * s, y + 96 * s - rad * s, x + 22 * s + rad * s, y + 96 * s + rad * s,
                              start=start, extent=extent, style="arc", outline=mix(c2, c3, 0.35 + lw * 0.22), width=max(1, lw))
        canvas.create_oval(x + 36 * s, y + 36 * s, x + 48 * s, y + 48 * s, fill=c3, outline="")
    elif motif == "grid":
        gcol = mix(c2, c3, 0.32)
        for p in (26, 43, 60, 77, 94):
            canvas.create_line(x + p * s, y + 18 * s, x + p * s, y + 102 * s, fill=gcol, width=1)
            canvas.create_line(x + 18 * s, y + p * s, x + 102 * s, y + p * s, fill=gcol, width=1)
        canvas.create_oval(cx - 14 * s, cy - 14 * s, cx + 14 * s, cy + 14 * s, fill=c3, outline="")
    else:  # pulse
        pts = [(14, 60), (34, 60), (44, 36), (56, 82), (68, 28), (80, 74), (90, 54), (106, 60)]
        flat = []
        for px, py in pts:
            flat.extend((x + px * s, y + py * s))
        canvas.create_line(*flat, fill=c3, width=max(1.5, 2.2 * s), capstyle="round", joinstyle="round")


class CoverCanvas(tk.Canvas):
    """Standalone rounded-square cover artwork widget (matches web preview CoverArt)."""
    def __init__(self, parent, size=48, seed="", radius=12, bg=None):
        super().__init__(parent, width=size, height=size, bd=0, highlightthickness=0,
                         bg=bg or parent.cget("bg"))
        self.size = size
        self.radius = radius
        self.seed = seed
        self._photo = None
        self.redraw()

    def set_track(self, seed="", photo=None):
        self.seed = seed or ""
        self._photo = photo
        self.redraw()

    def redraw(self):
        if not self.winfo_exists():
            return
        self.delete("all")
        draw_cover_art(self, 1, 1, self.size - 2, self.seed, self.radius, self._photo)


class OledCard(tk.Canvas):
    """Rounded Deep OLED glass container with 1px hairline border and subtle top sheen."""
    def __init__(self, parent, fill=None, border=None, radius=22, padx=18, pady=16,
                 sheen=True, bg=None, height=None, stretch=False, width=None):
        self._fill = fill or PANEL
        self._border = border or HAIRLINE
        self._radius = radius
        self._px, self._py = padx, pady
        self._sheen = sheen
        self._fixed_h = height
        self._stretch = stretch
        self._sync_job = None
        kw = {"bg": bg or parent.cget("bg"), "bd": 0, "highlightthickness": 0}
        if height is not None:
            kw["height"] = height
        if width is not None:
            kw["width"] = width
        super().__init__(parent, **kw)
        self.body = tk.Frame(self, bg=self._fill)
        self._win = self.create_window(padx, pady, window=self.body, anchor="nw")
        self.body.bind("<Configure>", self._schedule_sync)
        self.bind("<Configure>", self._redraw)
        self.after_idle(self.sync_size)

    def _notify_scroll_parent(self):
        cur = getattr(self, "master", None)
        while cur is not None:
            if isinstance(cur, ScrollArea):
                cur.refresh()
                return
            cur = getattr(cur, "master", None)

    def _schedule_sync(self, _=None):
        if self._fixed_h is not None or self._stretch or self._sync_job is not None:
            return
        try:
            self._sync_job = self.after_idle(self.sync_size)
        except tk.TclError:
            self._sync_job = None

    def sync_size(self, _=None):
        self._sync_job = None
        if not self.winfo_exists():
            return
        if self._fixed_h is None and not self._stretch:
            try:
                self.body.update_idletasks()
            except tk.TclError:
                pass
            req_h = max(20, self.body.winfo_reqheight() + self._py * 2)
            cur_h = int(float(self.cget("height") or 0))
            if abs(req_h - cur_h) > 1:
                super().configure(height=req_h)
            self._notify_scroll_parent()
        self._redraw()

    def _redraw(self, _=None):
        if not self.winfo_exists():
            return
        w = max(24, self.winfo_width())
        h = max(20, self.winfo_height())
        if not self._stretch and self._fixed_h is None:
            req_h = self.body.winfo_reqheight() + self._py * 2
            if req_h > h + 1:
                super().configure(height=req_h)
                h = req_h
        inner_w = max(10, w - self._px * 2)
        self.itemconfigure(self._win, width=inner_w)
        if self._fixed_h is not None or self._stretch:
            self.itemconfigure(self._win, height=max(10, h - self._py * 2))
        self.delete("chrome")
        rr(self, 1, 1, w - 2, h - 2, self._radius, fill=self._fill, outline=self._border, width=1, tags="chrome")
        if self._sheen and w > self._radius * 2 + 12:
            self.create_line(self._radius, 2, w - self._radius, 2, fill=GLASS_SHEEN, width=1, tags="chrome")
        self.tag_lower("chrome")

    def set_border(self, color):
        self._border = color
        self._redraw()


class GlassButton(tk.Canvas):
    """Crisp pill or circular glass button matching the web preview controls."""
    def __init__(self, parent, text="", command=None, size=10, bg=None, fg=None, w=0, h=38,
                 anchor="center", radius=None, outline=None, bold=False, sheen=True, padx=15, **_):
        super().__init__(parent, bd=0, highlightthickness=0, bg=parent.cget("bg"), cursor="hand2")
        self._t, self._cmd, self._st = text, command, "normal"
        self._fill = bg if bg is not None else PANEL2
        self._base_fill = self._fill
        self._parent_bg = parent.cget("bg")
        self._fg = fg if fg is not None else (ON if self._fill == ACCENT else TEXT)
        self._font = (FONT, size, "bold" if bold else "normal")
        self._fsize, self._bold = size, bold
        self._mw, self._h, self._anchor = w, h, anchor
        self._r = radius if radius is not None else h // 2
        self._outline = outline
        self._sheen = sheen
        self._padx = padx
        self._hot = False
        self.bind("<Enter>", lambda e: self._set_hot(True))
        self.bind("<Leave>", lambda e: self._set_hot(False))
        self.bind("<Button-1>", self._click)
        self.bind("<Configure>", lambda e: self.draw())
        self.draw()

    def measure_width(self):
        try:
            f = tkfont.Font(family=FONT, size=self._fsize, weight="bold" if self._bold else "normal")
            tw = f.measure(self._t)
        except Exception:
            tw = int(len(self._t) * self._fsize * 0.72)
        return max(self._mw, tw + (self._padx * 2 + 6 if self._anchor == "w" else self._padx * 2), self._h)

    def _set_hot(self, on):
        self._hot = on
        self.draw()

    def _click(self, _=None):
        if self._st != "disabled" and self._cmd:
            self._cmd()

    def configure(self, **kw):
        redraw = False
        for k, attr in (("text", "_t"), ("fg", "_fg"), ("state", "_st"), ("command", "_cmd"), ("bg", "_fill"), ("outline", "_outline")):
            if k in kw:
                setattr(self, attr, kw.pop(k))
                if k == "bg":
                    self._base_fill = self._fill
                redraw = True
        if redraw and self.winfo_exists():
            self.draw()
        if kw:
            super().configure(**kw)
    config = configure

    def draw(self):
        if not self.winfo_exists():
            return
        self.delete("all")
        probe = self.create_text(0, 0, text=self._t, font=self._font)
        bbox = self.bbox(probe)
        self.delete(probe)
        tw = (bbox[2] - bbox[0]) if bbox else 0
        req_w = max(self._mw, tw + (self._padx * 2 + 6 if self._anchor == "w" else self._padx * 2), self._h)
        H = self._h
        super().configure(width=req_w, height=H)
        alloc_w = self.winfo_width()
        W = alloc_w if alloc_w > req_w else req_w

        ghost = (self._fill in (BG, SIDE, PANEL) and self._outline in (None, "") and not self._hot)
        if self._st == "disabled":
            fill = mix(self._fill, BG, 0.45)
        elif self._hot:
            fill = mix(self._fill, TEXT, 0.14 if self._fill == ACCENT else 0.08)
        else:
            fill = self._fill

        is_circle = abs(W - H) <= 2 and self._r >= H // 2 - 1
        if ghost:
            pass
        elif is_circle:
            outline = self._outline if self._outline is not None else (
                mix(ACCENT, "#ffffff", 0.22) if self._fill == ACCENT else HAIRLINE
            )
            self.create_oval(1, 1, W - 2, H - 2, fill=fill, outline=outline, width=1)
        else:
            outline = self._outline if self._outline is not None else (
                mix(ACCENT, "#ffffff", 0.22) if self._fill == ACCENT else HAIRLINE
            )
            rr(self, 1, 1, W - 2, H - 2, self._r, fill=fill, outline=outline, width=1)
            if self._sheen and self._fill != ACCENT and self._st != "disabled" and self._fill not in (BG, SIDE):
                self.create_line(max(8, self._r), 2, max(10, W - max(8, self._r)), 2, fill=GLASS_SHEEN, width=1)

        fg = DIM if self._st == "disabled" else (ON if self._fill == ACCENT else self._fg)
        center = self._anchor == "center"
        self.create_text(W / 2 if center else 16, H / 2, text=self._t, font=self._font,
                         fill=fg, anchor="center" if center else "w")


button = GlassButton


class OledSegment(tk.Canvas):
    """Single true rounded pill capsule holding segmented tab buttons (never clips into a box)."""
    def __init__(self, parent, items, active_key, on_select, bg=None):
        self._bg = bg or parent.cget("bg")
        self._pad_x = 5
        self._pad_y = 5
        self._gap = 3
        self._btn_h = 34
        self._h = self._btn_h + self._pad_y * 2
        self._active = active_key
        self._on_select = on_select
        self._specs = list(items)
        self._hot = None
        self._rects = []
        super().__init__(parent, width=120, height=self._h, bd=0, highlightthickness=0,
                         bg=self._bg, cursor="hand2")
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", lambda e: self._set_hot(None))
        self.bind("<Button-1>", self._on_click)
        self._draw()

    def _measure(self, text):
        try:
            f = tkfont.Font(family=FONT, size=9, weight="bold")
            return f.measure(text)
        except Exception:
            return int(len(text) * 7.2)

    def _set_hot(self, key):
        if key != self._hot:
            self._hot = key
            self._draw()

    def _on_motion(self, e):
        hit = None
        for key, x1, y1, x2, y2 in self._rects:
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                hit = key
                break
        self._set_hot(hit)

    def _on_click(self, e):
        for key, x1, y1, x2, y2 in self._rects:
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                self._active = key
                self._on_select(key)
                return

    def _draw(self):
        if not self.winfo_exists():
            return
        self.delete("all")
        self._rects = []
        x = self._pad_x
        layout = []
        for key, label in self._specs:
            bw = max(68, self._measure(label) + 32)
            layout.append((key, label, x, x + bw))
            x += bw + self._gap
        total_w = x - self._gap + self._pad_x
        super().configure(width=total_w, height=self._h)

        # Outer pill capsule with crisp hairline border and subtle top sheen
        rr(self, 1, 1, total_w - 2, self._h - 2, self._h / 2.0, fill=PANEL, outline=HAIRLINE, width=1)
        if total_w > self._h + 12:
            self.create_line(self._h / 2.0, 2, total_w - self._h / 2.0, 2, fill=GLASS_SHEEN, width=1)

        y1, y2 = self._pad_y, self._pad_y + self._btn_h
        for key, label, x1, x2 in layout:
            active = key == self._active
            hot = key == self._hot
            if active:
                rr(self, x1, y1, x2, y2, self._btn_h / 2.0, fill=ACCENT, outline="")
                fg = ON
            elif hot:
                rr(self, x1, y1, x2, y2, self._btn_h / 2.0, fill=HOVER, outline="")
                fg = TEXT
            else:
                fg = DIM
            self.create_text((x1 + x2) / 2.0, (y1 + y2) / 2.0, text=label,
                             font=(FONT, 9, "bold"), fill=fg, anchor="center")
            self._rects.append((key, x1, y1, x2, y2))


class OledInput(tk.Canvas):
    """True rounded pill text input with focus hairline highlight."""
    def __init__(self, parent, textvariable=None, placeholder="", width=280, height=38,
                 prefix="", bg=None, fill=None, mono=False, on_submit=None):
        self._fill = fill or PANEL
        self._border = HAIRLINE
        self._h = height
        self._placeholder = placeholder
        self._prefix = prefix
        super().__init__(parent, width=width, height=height, bd=0, highlightthickness=0,
                         bg=bg or parent.cget("bg"))
        self.entry = tk.Entry(
            self, textvariable=textvariable, font=(MONO if mono else FONT, 10),
            bg=self._fill, fg=TEXT, insertbackground=ACCENT, relief="flat", bd=0,
            highlightthickness=0,
        )
        self._prefix_w = 24 if prefix else 0
        self._win = self.create_window(15 + self._prefix_w, height / 2, window=self.entry, anchor="w")
        self._using_ph = False
        if textvariable is None and placeholder:
            self.entry.insert(0, placeholder)
            self.entry.config(fg=DIM)
            self._using_ph = True
        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)
        if on_submit:
            self.entry.bind("<Return>", lambda e: on_submit())
        self.bind("<Configure>", self._redraw)
        self.bind("<Button-1>", lambda e: self.entry.focus_set())

    def _on_focus_in(self, _=None):
        self._border = ACCENT
        if self._using_ph and self.entry.get() == self._placeholder:
            self.entry.delete(0, "end")
            self.entry.config(fg=TEXT)
            self._using_ph = False
        self._redraw()

    def _on_focus_out(self, _=None):
        self._border = HAIRLINE
        if self._placeholder and not self.entry.get().strip():
            self.entry.insert(0, self._placeholder)
            self.entry.config(fg=DIM)
            self._using_ph = True
        self._redraw()

    def value(self):
        v = self.entry.get().strip()
        return "" if (self._using_ph and v == self._placeholder) else v

    def _redraw(self, _=None):
        if not self.winfo_exists():
            return
        w = max(60, self.winfo_width())
        h = self._h
        self.delete("chrome")
        rr(self, 1, 1, w - 2, h - 2, h // 2, fill=self._fill, outline=self._border, width=1, tags="chrome")
        if self._prefix:
            self.create_text(18, h / 2, text=self._prefix, font=(FONT, 12), fill=DIM, anchor="center", tags="chrome")
        self.itemconfigure(self._win, width=max(30, w - 30 - self._prefix_w))
        self.tag_lower("chrome")


class Slider(tk.Canvas):
    """Thin 4px rounded pill track with circular thumb."""
    def __init__(self, parent, on_set, width=100, bg=None, readonly=False, **kw):
        super().__init__(parent, height=18, width=width, bg=bg or parent.cget("bg"),
                         highlightthickness=0, cursor="" if readonly else "hand2", **kw)
        self.value, self.drag, self.on_set, self.readonly = 0.0, False, on_set, readonly
        self._hot = False
        self.bind("<Configure>", lambda e: self.draw())
        if not readonly:
            self.bind("<Enter>", lambda e: self._set_hot(True))
            self.bind("<Leave>", lambda e: self._set_hot(False))
            self.bind("<Button-1>", self.move)
            self.bind("<B1-Motion>", self.move)
            self.bind("<ButtonRelease-1>", self.release)

    def _set_hot(self, on):
        self._hot = on
        self.draw()

    def move(self, e):
        self.drag = True
        self.value = min(1, max(0, (e.x - 6) / max(1, self.winfo_width() - 12)))
        self.draw()

    def release(self, _):
        self.drag = False
        if self.on_set:
            self.on_set(self.value)

    def set(self, value):
        if not self.drag:
            self.value = min(1, max(0, value or 0))
            self.draw()

    def draw(self):
        if not self.winfo_exists():
            return
        self.delete("all")
        w = max(16, self.winfo_width() - 6)
        h = max(12, self.winfo_height())
        cy = h / 2
        x = 6 + (w - 6) * self.value
        tw = 6 if self.readonly else 4
        self.create_line(6, cy, w, cy, fill=HOVER, width=tw, capstyle="round")
        if self.value > 0.005:
            self.create_line(6, cy, x, cy, fill=ACCENT, width=tw, capstyle="round")
        if not self.readonly and (self.drag or self._hot):
            self.create_oval(x - 5.5, cy - 5.5, x + 5.5, cy + 5.5, fill=TEXT, outline=BG, width=1)


class LogoMark(tk.Canvas):
    """Circular accent emblem matching the web preview Music2 mark."""
    def __init__(self, parent, size=38, bg=None):
        super().__init__(parent, width=size, height=size, bd=0, highlightthickness=0,
                         bg=bg or parent.cget("bg"))
        self.s = size
        self.redraw()

    def redraw(self):
        self.delete("all")
        s = self.s
        self.create_oval(1, 1, s - 1, s - 1, fill=ACCENT, outline=mix(ACCENT, "#ffffff", 0.30), width=1)
        # Clean geometric note glyph matching Lucide Music2
        self.create_oval(s * 0.25, s * 0.56, s * 0.45, s * 0.74, outline=ON, width=max(2, s * 0.065))
        self.create_oval(s * 0.54, s * 0.49, s * 0.74, s * 0.67, outline=ON, width=max(2, s * 0.065))
        self.create_line(s * 0.44, s * 0.64, s * 0.44, s * 0.31, fill=ON, width=max(2, s * 0.065), capstyle="round")
        self.create_line(s * 0.73, s * 0.57, s * 0.73, s * 0.25, fill=ON, width=max(2, s * 0.065), capstyle="round")
        self.create_line(s * 0.44, s * 0.31, s * 0.73, s * 0.25, fill=ON, width=max(2, s * 0.07), capstyle="round")


class OledScrollbar(tk.Canvas):
    """Ultra-slim 6px rounded capsule scrollbar (zero Motif bevels/arrows)."""
    def __init__(self, parent, command, bg=None):
        self._bg = bg or BG
        super().__init__(parent, width=8, bg=self._bg, bd=0, highlightthickness=0)
        self.command = command
        self._lo, self._hi = 0.0, 1.0
        self._dragging = False
        self._drag_off = 0.0
        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Button-1>", self._press)
        self.bind("<B1-Motion>", self._drag)
        self.bind("<ButtonRelease-1>", lambda e: setattr(self, "_dragging", False))

    def set(self, lo, hi):
        self._lo, self._hi = float(lo), float(hi)
        self._draw()

    def _draw(self):
        if not self.winfo_exists():
            return
        self.delete("all")
        if self._hi - self._lo >= 0.995:
            return
        h = max(20, self.winfo_height())
        y1 = max(2, self._lo * h)
        y2 = min(h - 2, max(y1 + 26, self._hi * h))
        rr(self, 1, y1, 7, y2, 3, fill=HAIRLINE, outline="")

    def _press(self, e):
        h = max(1, self.winfo_height())
        frac = e.y / h
        if self._lo <= frac <= self._hi:
            self._dragging = True
            self._drag_off = frac - self._lo
        else:
            span = self._hi - self._lo
            self.command("moveto", max(0.0, min(1.0 - span, frac - span / 2)))

    def _drag(self, e):
        if not self._dragging:
            return
        h = max(1, self.winfo_height())
        span = self._hi - self._lo
        target = max(0.0, min(1.0 - span, e.y / h - self._drag_off))
        self.command("moveto", target)


class ScrollArea(tk.Frame):
    """Smooth nested-safe scrollable viewport with thin 6px capsule scrollbar."""
    def __init__(self, parent, bg=None, **kw):
        self.color = bg or BG
        super().__init__(parent, bg=self.color, **kw)
        self.canvas = tk.Canvas(self, bg=self.color, highlightthickness=0, bd=0)
        self.bar = OledScrollbar(self, self.canvas.yview, bg=self.color)
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.bar.pack(side="right", fill="y", padx=(4, 0))
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=self.color)
        self.win = self.canvas.create_window(0, 0, window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", self._scrollregion)
        self.canvas.bind("<Configure>", self._resize)
        self.bind("<Enter>", self._bind_wheel)
        self.canvas.bind("<Enter>", self._bind_wheel)
        self.inner.bind("<Enter>", self._bind_wheel)

    def refresh(self):
        if self.winfo_exists():
            try:
                self.canvas.configure(scrollregion=self.canvas.bbox("all"))
            except tk.TclError:
                pass

    def _scrollregion(self, _=None):
        self.refresh()

    def _resize(self, e):
        self.canvas.itemconfigure(self.win, width=max(10, e.width))
        self.refresh()

    def _is_inside(self, widget):
        cur = widget
        while cur is not None:
            if cur is self:
                return True
            cur = getattr(cur, "master", None)
        return False

    def _bind_wheel(self, _=None):
        top = self.winfo_toplevel()
        top.bind_all("<MouseWheel>", self._wheel, add="+")
        top.bind_all("<Button-4>", self._linux_wheel, add="+")
        top.bind_all("<Button-5>", self._linux_wheel, add="+")

    def _wheel(self, e):
        try:
            if not self.winfo_exists():
                return
            w = self.winfo_containing(self.winfo_pointerx(), self.winfo_pointery())
            if not self._is_inside(w):
                return
            self.canvas.yview_scroll(int(-e.delta / 120) or (-1 if e.delta > 0 else 1), "units")
        except (tk.TclError, KeyError):
            pass

    def _linux_wheel(self, e):
        try:
            if not self.winfo_exists():
                return
            w = self.winfo_containing(self.winfo_pointerx(), self.winfo_pointery())
            if not self._is_inside(w):
                return
            self.canvas.yview_scroll(-1 if e.num == 4 else 1, "units")
        except (tk.TclError, KeyError):
            pass


class Tile(tk.Canvas):
    """Deep OLED rounded-square cover tile with circular hover play badge and optional rename icon."""
    def __init__(self, parent, title, sub, art, command, size=168, glyph="♫", dashed=False,
                 on_rename=None, seed=None, is_current=False):
        W, H = size + 28, size + 82
        super().__init__(parent, width=W, height=H, bd=0, highlightthickness=0,
                         bg=parent.cget("bg"), cursor="hand2")
        self.art, self.command, self.on_rename = art, command, on_rename
        self._size, self._dashed, self._seed = size, dashed, seed or title
        self._W, self._H = W, H
        self._is_current = is_current
        self._hot = False
        self._ren_bounds = None
        self._art_pos = (W // 2, 14 + size // 2)
        self.base = ACCENT if is_current else (HAIRLINE if not dashed else BORDER)
        self.card = rr(self, 1, 1, W - 2, H - 2, 20, fill=PANEL if not dashed else BG,
                       outline=self.base, width=1, dash=(4, 4) if dashed else None)
        if not dashed:
            self.create_line(20, 2, W - 20, 2, fill=GLASS_SHEEN, width=1)
            self._draw_art()
        else:
            self.create_oval(W / 2 - 22, size / 2 - 8, W / 2 + 22, size / 2 + 36,
                             fill=PANEL2, outline=HAIRLINE, width=1)
            self.create_text(W / 2, size / 2 + 14, text=glyph, font=(FONT, 20), fill=ACCENT)

        max_chars = max(14, int(size / 8.0) - (2 if on_rename else 0))
        short_title = title if len(title) <= max_chars else title[:max_chars - 1] + "…"
        short_sub = sub if len(sub) <= max_chars + 4 else sub[:max_chars + 3] + "…"
        self.create_text(14, size + 38, text=short_title, anchor="w",
                         font=(FONT, 10, "bold"), fill=ACCENT if is_current else TEXT)
        self.create_text(14, size + 58, text=short_sub, anchor="w", font=(FONT, 9), fill=DIM)

        # Circular play badge on bottom-right of cover artwork
        bx, by = size - 8, size - 8
        self.badge = self.create_oval(bx - 18, by - 18, bx + 18, by + 18,
                                      fill=ACCENT, outline=mix(ACCENT, "#ffffff", 0.30),
                                      width=1, state="normal" if is_current else "hidden")
        self.badge_txt = self.create_text(bx + 1, by, text="▶", font=(FONT, 10, "bold"),
                                          fill=ON, state="normal" if is_current else "hidden")

        # Optional inline circular rename button for playlists
        if on_rename and not dashed:
            rx, ry = W - 26, size + 46
            self._ren_bounds = (rx - 14, ry - 14, rx + 14, ry + 14)
            self.ren_bg = self.create_oval(*self._ren_bounds, fill=PANEL, outline="", tags="ren")
            self.create_text(rx, ry, text="✎", font=(FONT, 11), fill=DIM, tags="ren")

        self.bind("<Button-1>", self._handle_click)
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)

    def _draw_art(self):
        self.delete("art")
        before = self.find_all()
        draw_cover_art(self, 14, 14, self._size, self._seed, 14, self.art)
        for item in self.find_all():
            if item not in before:
                self.addtag_withtag("art", item)
        if hasattr(self, "badge"):
            self.tag_raise(self.badge)
            self.tag_raise(self.badge_txt)
        if getattr(self, "_ren_bounds", None):
            self.tag_raise("ren")

    def set_art(self, img):
        if not img or not self.winfo_exists():
            return
        self.art = img
        self._draw_art()

    def _handle_click(self, e):
        if self._ren_bounds:
            x1, y1, x2, y2 = self._ren_bounds
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                self.on_rename()
                return
        if self.command:
            self.command()

    def _enter(self, _=None):
        self._hot = True
        self.itemconfigure(self.card, fill=PANEL2 if not self._dashed else PANEL,
                           outline=ACCENT if self._is_current else mix(ACCENT, BORDER, 0.35))
        if not self._dashed:
            self.itemconfigure(self.badge, state="normal")
            self.itemconfigure(self.badge_txt, state="normal")

    def _leave(self, _=None):
        self._hot = False
        self.itemconfigure(self.card, fill=PANEL if not self._dashed else BG, outline=self.base)
        if not self._is_current:
            self.itemconfigure(self.badge, state="hidden")
            self.itemconfigure(self.badge_txt, state="hidden")


class VisualizerCanvas(tk.Canvas):
    """Smooth rounded capsule spectrum bars (updates coords only, zero redraw when paused/off)."""
    def __init__(self, parent, analyzer, bars=32, height=150, bg=None, mini=False):
        super().__init__(parent, height=height, width=92 if mini else 420,
                         bg=bg or PANEL, highlightthickness=0, bd=0)
        self.analyzer, self.nbars, self.mini = analyzer, bars, mini
        self.values = [0.05] * bars
        self.enabled = True
        self.bar_items = []
        self._layout_key = None
        self.bind("<Configure>", lambda e: self.draw())

    def _ensure_items(self, w, h):
        key = (w, h, self.nbars, self.mini)
        if key == self._layout_key:
            return
        self.delete("all")
        self.bar_items = [self.create_line(0, 0, 0, 1, fill=ACCENT, width=3, capstyle="round") for _ in range(self.nbars)]
        self.values = [0.05] * self.nbars
        self._layout_key = key

    def draw(self):
        if not self.winfo_exists():
            return
        w, h = max(20, self.winfo_width()), max(16, self.winfo_height())
        self._ensure_items(w, h)
        vals = self.analyzer.snapshot() if self.enabled else [0.04] * self.nbars
        owner = getattr(self.analyzer, "player", None)
        playing = owner is not None and bool(owner.state.get("path")) and not owner.state.get("pause")
        if not playing:
            vals = [0.04] * self.nbars
        gap = 2 if self.mini else max(3, int(w / self.nbars * 0.28))
        bw = max(2, min(10 if not self.mini else 4, (w - gap * (self.nbars - 1)) / self.nbars))
        total_w = self.nbars * bw + (self.nbars - 1) * gap
        x0 = max(0, (w - total_w) / 2) + bw / 2
        col = ACCENT if self.enabled else DIM
        for i in range(self.nbars):
            target = vals[min(len(vals) - 1, int(i * len(vals) / self.nbars))]
            self.values[i] = self.values[i] * 0.58 + target * 0.42
            v = self.values[i]
            bh = max(3.0, v * (h - 6))
            x = x0 + i * (bw + gap)
            y_bottom = h - 3 - bw / 2
            y_top = max(3 + bw / 2, y_bottom - bh + bw / 2)
            self.coords(self.bar_items[i], x, y_top, x, y_bottom)
            self.itemconfigure(self.bar_items[i], width=bw, fill=mix(col, PANEL, 0.35 if not playing else 0.0))


class Player:
    def __init__(self, root):
        self.root = root
        choose_font(root)
        self.proc = self.sock = None
        self.tmp = tempfile.mkdtemp(prefix="tunes-")
        self.ipc = os.path.join(self.tmp, "mpv.sock")
        self.data = {
            "playlists": [], "playlist_names": {}, "volume": 80, "shuffle": False,
            "theme": "OLED Glass", "accent": "Cyan", "accent_custom": "#35d7e5",
            "tile": "Roomy", "songs_view": "tiles", "lyrics": {},
            "visualizer": True, "vis_bars": 32,
        }
        try:
            with open(CONFIG, encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                self.data.update(loaded)
        except (OSError, ValueError):
            pass
        for key, default in (("track_genres", {}), ("genre_stacks", []), ("albums", {}), ("lyrics", {}), ("playlist_names", {})):
            self.data.setdefault(key, default)
        if self.data.get("theme") == "Dark":
            self.data["theme"] = "Spotify Noir"
        elif self.data.get("theme") == "Light":
            self.data["theme"] = "Daylight"
        self.shuffle, self.loop = bool(self.data.get("shuffle")), False
        apply_theme(self.data)
        self.screen, self.view, self.songs = "home", None, []
        self.state, self.buf, self.images = {}, b"", []
        self.listbox = None
        self.track_rows = []
        self.current_lyrics = []
        self.lyric_track = None
        self.lyric_active = -1
        self.lyric_labels = []
        self.import_jobs = set()
        self.import_meta = {}
        self.import_before = {}
        self.import_state = {"progress": 0.0, "status": "Ready", "logs": [], "active": False}
        self._import_reset_after = None
        self.library_tab = "songs"
        self.settings_tab = "appearance"
        self.collection_meta = None
        self._lib_cache = (0.0, [])
        self._tag_cache = {}
        self._queue_after = None
        self._transition_job = None
        self.analyzer = SpectrumAnalyzer(int(self.data.get("vis_bars", 32)))
        self.analyzer.player = self
        self.cover_queue = queue.Queue()
        self.cover_inflight = {}
        self._closed = False
        self.cover_image = None
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._search_changed)

        root.title(f"TunesEnhanced {VERSION}")
        root.geometry("1320x840")
        root.minsize(980, 660)
        root.configure(bg=BG)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self._set_icon()
        self.build()
        self._update_import_nav_badge()
        root.bind("<space>", self._space)
        root.bind("<Left>", self._left)
        root.bind("<Right>", self._right)
        root.bind("<Control-l>", lambda e: self.show_lyrics())
        root.bind("<Control-k>", lambda e: (self.search_entry.focus_set(), "break")[1])
        self.home()
        self.tick()

    def _set_cover_label(self, widget, img, path=None, match_playback=False):
        if not img:
            return
        try:
            if not widget.winfo_exists():
                return
            if match_playback and self.state.get("path") != path:
                return
            if isinstance(widget, CoverCanvas):
                widget.set_track(path or "", img)
            else:
                widget.config(image=img, text="")
                widget._cover_photo = img
                if widget is self.art:
                    self.cover_image = img
        except (tk.TclError, AttributeError):
            pass

    # ---------- Shell (Deep OLED Sidebar + Clean Top Bar + Circular Player Bar) ----------
    def build(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.root.configure(bg=BG)
        self._build_player_bar()

        shell = tk.Frame(self.root, bg=BG)
        shell.pack(side="top", fill="both", expand=True)

        self.side = tk.Frame(shell, bg=SIDE, width=236)
        self.side.pack(side="left", fill="y")
        self.side.pack_propagate(False)
        tk.Frame(shell, bg=BORDER, width=1).pack(side="left", fill="y")

        brand = tk.Frame(self.side, bg=SIDE, cursor="hand2")
        brand.pack(fill="x", padx=20, pady=(20, 26))
        lm = LogoMark(brand, 38, SIDE)
        lm.pack(side="left")
        bt = tk.Label(brand, text="TunesEnhanced", font=(FONT, 14, "bold"), bg=SIDE, fg=TEXT)
        bt.pack(side="left", padx=11)
        for bw in (brand, lm, bt):
            bw.bind("<Button-1>", lambda e: self.home())

        self.nav = {}
        nav_items = [
            ("home", "⌂   Home", self.home),
            ("library", "▦   Library", self.library),
            ("queue", "≡   Queue", self.show_queue),
            ("import", "⇩   Import music", self.import_page),
            ("lyrics", "♫   Lyrics", self.show_lyrics),
            ("now", "◉   Now playing", self.now_playing),
            ("settings", "⚙   Settings & themes", self.settings),
        ]
        for key, label, fn in nav_items:
            b = GlassButton(self.side, label, fn, 10, bg=SIDE, fg=DIM, w=204, h=40,
                            anchor="w", radius=20, bold=False)
            b.pack(padx=16, pady=2)
            self.nav[key] = b

        footer = tk.Frame(self.side, bg=SIDE)
        footer.pack(side="bottom", fill="x", padx=20, pady=18)
        tk.Frame(footer, bg=BORDER, height=1).pack(fill="x", pady=(0, 12))
        tk.Label(footer, text=f"Release {VERSION} · OLED glass", font=(MONO, 8), bg=SIDE, fg=DIM, anchor="w").pack(fill="x")
        links = tk.Frame(footer, bg=SIDE)
        links.pack(fill="x", pady=(4, 0))
        cl = tk.Label(links, text="View changelog", font=(FONT, 9, "bold"), bg=SIDE, fg=ACCENT, cursor="hand2")
        cl.pack(side="left")
        cl.bind("<Button-1>", lambda e: self.settings("changelog"))
        gl = tk.Label(links, text="Guide", font=(FONT, 9), bg=SIDE, fg=DIM, cursor="hand2")
        gl.pack(side="right")
        gl.bind("<Button-1>", lambda e: self.usage())

        self.right = tk.Frame(shell, bg=BG)
        self.right.pack(side="left", fill="both", expand=True)

        self.topbar = tk.Frame(self.right, bg=BG, height=64)
        self.topbar.pack(fill="x", padx=28)
        self.topbar.pack_propagate(False)
        self.page_title = tk.Label(self.topbar, text="", font=(FONT, 1, "bold"), bg=BG, fg=BG)
        self.search_box = OledInput(self.topbar, textvariable=self.search_var, prefix="⌕", width=320, height=38, bg=BG, fill=PANEL)
        self.search_box.pack(side="left", pady=13)
        self.search_entry = self.search_box.entry
        self.search_entry.bind("<Escape>", lambda e: self.search_var.set(""))
        GlassButton(self.topbar, "⇩   Import", self.import_page, 10, bg=ACCENT, fg=ON, h=36, bold=True).pack(side="right", pady=14)
        tk.Frame(self.right, bg=BORDER, height=1).pack(fill="x")

        self.vid = tk.Frame(self.right, bg="black", height=260)
        self.vid.pack_propagate(False)
        self.page = tk.Frame(self.right, bg=BG)
        self.page.pack(fill="both", expand=True, padx=28, pady=(18, 8))
        self.mark("home")

    def _build_player_bar(self):
        bar = tk.Frame(self.root, bg=PANEL, height=84, padx=22, pady=12)
        bar.pack(side="bottom", fill="x")
        bar.pack_propagate(False)
        tk.Frame(self.root, bg=BORDER, height=1).pack(side="bottom", fill="x")

        left = tk.Frame(bar, bg=PANEL, width=280)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        self.art = CoverCanvas(left, size=50, seed="", radius=12, bg=PANEL)
        self.art.pack(side="left", pady=4)
        self.art.bind("<Button-1>", lambda e: self.now_playing())
        info = tk.Frame(left, bg=PANEL, cursor="hand2")
        info.pack(side="left", fill="x", expand=True, padx=12)
        self.title = tk.Label(info, text="Nothing playing", font=(FONT, 11, "bold"), bg=PANEL, fg=TEXT, anchor="w")
        self.sub = tk.Label(info, text="Pick a song from Library", font=(FONT, 9), bg=PANEL, fg=DIM, anchor="w")
        self.title.pack(fill="x", pady=(10, 1))
        self.sub.pack(fill="x")
        for w in (info, self.title, self.sub):
            w.bind("<Button-1>", lambda e: self.now_playing())

        center = tk.Frame(bar, bg=PANEL)
        center.pack(side="left", fill="both", expand=True)
        controls = tk.Frame(center, bg=PANEL)
        controls.pack(anchor="center")
        self.shuf_btn = GlassButton(controls, "⇄", self.toggle_shuffle, 12, bg=PANEL, fg=DIM, w=32, h=32, radius=16)
        self.shuf_btn.pack(side="left", padx=4)
        GlassButton(controls, "«", lambda: self.cmd("playlist-prev", "force"), 12, bg=PANEL2, w=36, h=36, radius=18).pack(side="left", padx=4)
        self.play_btn = GlassButton(controls, "▶", self.toggle, 13, bg=ACCENT, fg=ON, w=42, h=42, radius=21, bold=True)
        self.play_btn.pack(side="left", padx=6)
        GlassButton(controls, "»", lambda: self.cmd("playlist-next", "force"), 12, bg=PANEL2, w=36, h=36, radius=18).pack(side="left", padx=4)
        self.loop_btn = GlassButton(controls, "↻", self.toggle_loop, 12, bg=PANEL, fg=DIM, w=32, h=32, radius=16)
        self.loop_btn.pack(side="left", padx=4)

        seekrow = tk.Frame(center, bg=PANEL)
        seekrow.pack(fill="x", padx=28, pady=(2, 0))
        self.now = tk.Label(seekrow, text="0:00", width=5, bg=PANEL, fg=DIM, font=(MONO, 8), anchor="e")
        self.total = tk.Label(seekrow, text="0:00", width=5, bg=PANEL, fg=DIM, font=(MONO, 8), anchor="w")
        self.now.pack(side="left")
        self.total.pack(side="right")
        self.seek = Slider(seekrow, lambda v: self.cmd("seek", v * 100, "absolute-percent"), bg=PANEL)
        self.seek.pack(side="left", fill="x", expand=True, padx=6)

        right = tk.Frame(bar, bg=PANEL, width=230)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        self.mini_vis = VisualizerCanvas(right, self.analyzer, bars=14, height=24, bg=PANEL, mini=True)
        self.mini_vis.enabled = bool(self.data.get("visualizer", True))
        self.mini_vis.pack(side="left", padx=(0, 10), pady=18)
        tk.Label(right, text="🔊", bg=PANEL, fg=DIM, font=(FONT, 10)).pack(side="left", pady=18)
        vol = Slider(right, self.set_volume, width=82, bg=PANEL)
        vol.pack(side="left", padx=(6, 0), pady=18)
        vol.set(self.data["volume"] / 100)
        self.vol_bar = vol
        self.paint_toggles()

    def _paint_nav(self, key):
        for k, b in self.nav.items():
            active = k == key
            b.config(
                bg=SOFT_SIDE if active else SIDE,
                fg=ACCENT if active else DIM,
                outline=mix(ACCENT, SIDE, 0.72) if active else None,
            )

    mark = _paint_nav

    def clear(self):
        if self._transition_job:
            try:
                self.root.after_cancel(self._transition_job)
            except Exception:
                pass
            self._transition_job = None
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.root.unbind_all(seq)
        for child in self.page.winfo_children():
            child.destroy()
        self.images = []
        self.track_rows = []
        self.listbox = None

    def transition(self, builder, page_key=None):
        self.clear()
        if page_key:
            self.mark(page_key)
        holder = tk.Frame(self.page, bg=BG)
        holder.pack(fill="both", expand=True)
        builder(holder)

    def heading(self, parent, eyebrow, title, subtitle=None, back=None):
        if back:
            GlassButton(parent, "‹  Back", back, 9, bg=PANEL2, fg=TEXT, h=32).pack(anchor="w", pady=(0, 10))
        tk.Label(parent, text=title, font=(FONT, 24, "bold"), bg=BG, fg=TEXT, anchor="w").pack(fill="x", pady=(0, 2))
        if subtitle:
            tk.Label(parent, text=subtitle, font=(FONT, 10), bg=BG, fg=DIM, anchor="w").pack(fill="x", pady=(0, 14))

    def _search_changed(self, *_):
        q = self.search_var.get().strip().lower()
        if self.screen == "playlist" and self.view:
            self._filter_tracks(q)
        elif self.screen == "collection":
            self._filter_collection(q)
        elif self.screen == "library":
            self.library(render_only=True)
        elif q:
            self.library()

    # ---------- Home (Scrollable Deep OLED Hero + Playlists + Recently Added) ----------
    def home(self):
        self.screen = "home"
        self.view = None
        self.vid.pack_forget()

        def build(p):
            scroll = ScrollArea(p)
            scroll.pack(fill="both", expand=True)
            rootp = scroll.inner

            hero_h = 196
            hero = tk.Canvas(rootp, height=hero_h, bg=BG, highlightthickness=0, bd=0)
            hero.pack(fill="x", pady=(0, 24))

            def paint_hero(_=None):
                hero.delete("all")
                w = max(560, hero.winfo_width())
                rr(hero, 1, 1, w - 2, hero_h - 2, 26, fill=PANEL, outline=HAIRLINE, width=1)
                hero.create_line(26, 2, w - 26, 2, fill=GLASS_SHEEN, width=1)
                hero.create_oval(w - 280, -100, w + 90, hero_h + 70, fill=mix(PANEL, ACCENT, 0.08), outline="")
                hero.create_oval(w - 210, -50, w + 50, hero_h + 40, fill=mix(PANEL, ACCENT, 0.14), outline="")
                for i, val in enumerate((0.28, 0.52, 0.78, 0.96, 0.60, 0.86, 0.48, 0.70, 0.34)):
                    x = w - 255 + i * 22
                    bh = 104 * val
                    rr(hero, x, hero_h / 2 - bh / 2, x + 10, hero_h / 2 + bh / 2, 5,
                       fill=mix(ACCENT, PANEL, 0.12 + (i % 4) * 0.14), outline="")
            hero.bind("<Configure>", paint_hero)
            paint_hero()

            tk.Label(hero, text="Your music. Zero bloat.", font=(FONT, 26, "bold"), bg=PANEL, fg=TEXT).place(x=32, y=28)
            tk.Label(hero, text="Deep OLED hairline glass built for 8 GB VRAM gaming rigs. Combines mpv, ffmpeg, yt-dlp, deno, and spotdl.",
                     font=(FONT, 10), bg=PANEL, fg=DIM, wraplength=480, justify="left").place(x=32, y=78)
            GlassButton(hero, "▶   Play library", self.play_library, 10, bg=ACCENT, fg=ON, h=38, bold=True).place(x=32, y=132)
            GlassButton(hero, "⇩   Import music", self.import_page, 10, bg=PANEL2, fg=TEXT, h=38).place(x=176, y=132)

            top = tk.Frame(rootp, bg=BG)
            top.pack(fill="x", pady=(0, 10))
            tk.Label(top, text="Your playlists", font=(FONT, 17, "bold"), bg=BG, fg=TEXT).pack(side="left")
            GlassButton(top, "See all playlists", lambda: self.library("playlists"), 9, bg=BG, fg=DIM, h=30).pack(side="right")
            folders = self.playlists()[:8]
            self._playlist_grid(rootp, folders, compact=True)

            all_songs = self.library_songs()
            all_songs.sort(key=lambda x: os.path.getmtime(x) if os.path.exists(x) else 0, reverse=True)
            if all_songs:
                rhead = tk.Frame(rootp, bg=BG)
                rhead.pack(fill="x", pady=(18, 10))
                tk.Label(rhead, text="Recently added", font=(FONT, 17, "bold"), bg=BG, fg=TEXT).pack(side="left")
                tk.Label(rhead, text=f"{len(all_songs)} songs", font=(MONO, 9), bg=BG, fg=DIM).pack(side="right")
                card = tk.Frame(rootp, bg=PANEL, highlightbackground=HAIRLINE, highlightthickness=1, bd=0, padx=6, pady=6)
                card.pack(fill="x", pady=(0, 22))
                for idx, s in enumerate(all_songs[:8]):
                    self._mini_track(card, s, all_songs, divider=(idx > 0))
                scroll.refresh()

        self.transition(build, "home")

    def _playlist_grid(self, parent, folders, compact=False):
        wrap = tk.Frame(parent, bg=BG)
        wrap.pack(fill="x")
        tsz = 136 if (self.data.get("tile") == "Compact" or compact) else 164
        tiles = []
        for folder in folders:
            songs = songs_in(folder)
            name = self.playlist_display_name(folder)
            own = os.path.dirname(os.path.abspath(folder)) == os.path.abspath(LIB)
            tag = "Managed" if own else "Linked"
            t = Tile(
                wrap, name, f"{len(songs)} tracks · {tag}", None,
                lambda f=folder: self.open(f), tsz,
                on_rename=lambda f=folder: self.rename_playlist(f),
                seed=name,
            )
            if songs:
                self.request_cover(songs[0], tsz, lambda img, tile=t: tile.set_art(img) if img else None)
            t.bind("<Button-3>", lambda e, f=folder: self._playlist_menu(e, f))
            tiles.append(t)
        if not compact:
            t = Tile(wrap, "Create playlist", "Editable anytime", None, self.new, tsz, "+", True)
            tiles.append(t)
        elif not folders:
            t = Tile(wrap, "Create your first mix", "Local folder", None, self.new, tsz, "+", True)
            tiles.append(t)

        def layout(_=None):
            w = max(320, wrap.winfo_width())
            cols = max(1, min(len(tiles) or 1, w // (tsz + 40)))
            for i, tile in enumerate(tiles):
                tile.grid(row=i // cols, column=i % cols, padx=(0, 14), pady=(2, 14), sticky="nw")
        wrap.bind("<Configure>", layout)
        wrap.after_idle(layout)

    def _mini_track(self, parent, path, queue_list=None, divider=False):
        if divider:
            tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=8)
        info = self.song_info(path)
        active = path == self.state.get("path")
        row = tk.Frame(parent, bg=PANEL, padx=10, pady=8, cursor="hand2")
        row.pack(fill="x")
        cov = CoverCanvas(row, size=42, seed=info["title"] + info["artist"], radius=10, bg=PANEL)
        cov.pack(side="left")
        self.request_cover(path, 42, lambda img, c=cov, p=path: self._set_cover_label(c, img, p))
        play_list = queue_list if queue_list is not None else self.library_songs()
        GlassButton(row, "▶", lambda p=path, ql=play_list: self.play_collection_song(p, ql), 9,
                    bg=ACCENT if active else PANEL2, fg=ON if active else TEXT, w=34, h=34, radius=17).pack(side="right", padx=(8, 4))
        box = tk.Frame(row, bg=PANEL)
        box.pack(side="left", padx=(12, 0), fill="x", expand=True)
        tl = tk.Label(box, text=info["title"], bg=PANEL, fg=ACCENT if active else TEXT, font=(FONT, 10, "bold"), anchor="w")
        sl = tk.Label(box, text=info["artist"] + (f" · {info['album']}" if info["album"] else ""), bg=PANEL, fg=DIM, font=(FONT, 9), anchor="w")
        tl.pack(fill="x")
        sl.pack(fill="x")
        for w in (row, box, tl, sl):
            w.bind("<Button-1>", lambda e, p=path, ql=play_list: self.play_collection_song(p, ql))

    # ---------- Library (Segmented Capsule + Rounded Square Song Cover Tiles) ----------
    def library(self, section=None, render_only=False):
        if section:
            self.library_tab = section
        self.screen = "library"
        self.view = None
        self.vid.pack_forget()
        if render_only:
            if getattr(self, "_lib_after", None):
                try:
                    self.root.after_cancel(self._lib_after)
                except Exception:
                    pass
            self._lib_after = self.root.after(150, lambda: self.library() if self.screen == "library" else None)
            return

        def build(p):
            all_songs = self.library_songs()
            head = tk.Frame(p, bg=BG)
            head.pack(fill="x", pady=(0, 12))
            left = tk.Frame(head, bg=BG)
            left.pack(side="left")
            tk.Label(left, text="Library", font=(FONT, 24, "bold"), bg=BG, fg=TEXT, anchor="w").pack(anchor="w")
            tk.Label(left, text=f"{len(all_songs)} songs · {len(self.playlists())} playlists · {len(self._album_groups())} albums",
                     font=(MONO, 9), bg=BG, fg=DIM, anchor="w").pack(anchor="w", pady=(2, 0))
            actions = tk.Frame(head, bg=BG)
            actions.pack(side="right", pady=6)
            if self.library_tab == "genres":
                GlassButton(actions, "+  New stack", self.new_genre_stack, 9, bg=PANEL2, h=34).pack(side="left", padx=4)
            GlassButton(actions, "+  Add folder", self.add, 9, bg=PANEL2, h=34).pack(side="left", padx=4)
            GlassButton(actions, "⇩  Import", self.import_page, 9, bg=ACCENT, fg=ON, h=34, bold=True).pack(side="left", padx=(4, 0))

            bar = tk.Frame(p, bg=BG)
            bar.pack(fill="x", pady=(0, 14))
            seg = OledSegment(
                bar,
                [("songs", "Songs"), ("albums", "Albums"), ("genres", "Genre stacks"), ("playlists", "Playlists")],
                self.library_tab, self.library, bg=BG,
            )
            seg.pack(side="left")

            q = self.search_var.get().strip().lower()
            if self.library_tab == "songs":
                visible = [s for s in all_songs if self._song_matches(s, q)]
                mode = self.data.get("songs_view", "tiles")
                tools = tk.Frame(bar, bg=BG)
                tools.pack(side="right", pady=2)
                if visible:
                    GlassButton(tools, "⇄  Shuffle", lambda: self.play_collection(visible, shuffle=True), 9, bg=PANEL2, h=34).pack(side="left", padx=4)
                GlassButton(tools, "List" if mode == "tiles" else "Tiles", self._toggle_songs_view, 9, bg=PANEL2, h=34).pack(side="left", padx=(4, 0))

                scroll = ScrollArea(p)
                scroll.pack(fill="both", expand=True)
                self.collection_container = scroll.inner
                self.track_container = scroll.inner
                self.collection_source = all_songs
                if mode == "tiles":
                    self._song_tile_grid(scroll.inner, visible)
                else:
                    self._render_collection_rows(visible)
            elif self.library_tab in ("albums", "genres"):
                groups_dict = self._album_groups() if self.library_tab == "albums" else self._genre_groups()
                entries = [(k, v[0], v[1]) for k, v in sorted(groups_dict.items(), key=lambda kv: kv[1][0].lower())
                           if not q or q in v[0].lower()]
                scroll = ScrollArea(p)
                scroll.pack(fill="both", expand=True)
                self._group_grid(scroll.inner, entries, "album" if self.library_tab == "albums" else "genre")
            else:
                folders = [f for f in self.playlists() if not q or q in self.playlist_display_name(f).lower()]
                scroll = ScrollArea(p)
                scroll.pack(fill="both", expand=True)
                self._playlist_grid(scroll.inner, folders)

        self.transition(build, "library")
        self.highlight()

    def _song_tile_grid(self, parent, songs):
        if not songs:
            empty = OledCard(parent, fill=PANEL, radius=22, padx=24, pady=36, bg=BG)
            empty.pack(fill="x", pady=12)
            tk.Label(empty.body, text="No songs in your library yet. Import a playlist or add a local folder.",
                     bg=PANEL, fg=DIM, font=(FONT, 10)).pack()
            return
        wrap = tk.Frame(parent, bg=BG)
        wrap.pack(fill="x", pady=(2, 18))
        tsz = 138 if self.data.get("tile") == "Compact" else 166
        current = self.state.get("path")
        tiles = []
        for path in songs:
            info = self.song_info(path)
            t = Tile(
                wrap, info["title"], info["artist"], None,
                lambda p=path, ss=songs: self.play_collection_song(p, ss),
                tsz, seed=info["title"] + info["artist"], is_current=(path == current),
            )
            self.request_cover(path, tsz, lambda img, tile=t: tile.set_art(img) if img else None)
            t.bind("<Button-3>", lambda e, p=path, ss=songs: self._collection_popup(p, ss, None, e))
            tiles.append(t)

        def layout(_=None):
            w = max(320, wrap.winfo_width())
            cols = max(1, min(len(tiles), w // (tsz + 40)))
            for i, tile in enumerate(tiles):
                tile.grid(row=i // cols, column=i % cols, padx=(0, 14), pady=(2, 16), sticky="nw")
        wrap.bind("<Configure>", layout)
        wrap.after_idle(layout)

    def _group_grid(self, parent, entries, kind):
        wrap = tk.Frame(parent, bg=BG)
        wrap.pack(fill="x")
        tsz = 152
        tiles = []
        for key, title, paths in entries:
            t = Tile(wrap, title, f"{len(paths)} tracks", None,
                     lambda k=key, kd=kind: self.open_collection(k, kd), tsz, seed=title)
            if paths:
                self.request_cover(paths[0], tsz, lambda img, tile=t: tile.set_art(img) if img else None)
            tiles.append(t)
        label = "Import album" if kind == "album" else "New stack"
        cmd = (lambda: self.import_page(True)) if kind == "album" else self.new_genre_stack
        tiles.append(Tile(wrap, label, "Add collection", None, cmd, tsz, "+", True))

        def layout(_=None):
            cols = max(1, wrap.winfo_width() // (tsz + 40))
            for i, tile in enumerate(tiles):
                tile.grid(row=i // cols, column=i % cols, padx=(0, 14), pady=(2, 14), sticky="nw")
        wrap.bind("<Configure>", layout)
        wrap.after_idle(layout)

    def open_collection(self, key, kind, title=None, paths=None):
        if kind == "genre":
            group = self._genre_groups().get(key.lower(), (title or key.title(), []))
            title, paths = group[0], group[1]
        elif kind == "album":
            group = self._album_groups().get(key.lower(), (title or key, []))
            title, paths = group[0], group[1]
        paths = [p for p in (paths or []) if os.path.exists(p)]
        self.collection_meta = (kind, key, title)
        self.screen = "collection"
        self.view = None
        self.songs = list(paths)
        self.vid.pack_forget()
        stack_name = title if kind == "genre" else None
        back_tab = "genres" if kind == "genre" else ("albums" if kind == "album" else "songs")

        def build(p):
            GlassButton(p, "‹  Back to library", lambda: self.library(back_tab), 9, bg=PANEL2, h=32).pack(anchor="w", pady=(0, 12))
            banner = OledCard(p, fill=PANEL, radius=24, padx=22, pady=20, bg=BG)
            banner.pack(fill="x", pady=(0, 14))
            cov = CoverCanvas(banner.body, size=132, seed=title, radius=16, bg=PANEL)
            cov.pack(side="left")
            if paths:
                self.request_cover(paths[0], 132, lambda img, c=cov: self._set_cover_label(c, img))
            info = tk.Frame(banner.body, bg=PANEL)
            info.pack(side="left", fill="both", expand=True, padx=22)
            tk.Label(info, text=title[:48], font=(FONT, 24, "bold"), bg=PANEL, fg=TEXT, anchor="w").pack(fill="x")
            tk.Label(info, text=f"{len(paths)} tracks", font=(MONO, 9), bg=PANEL, fg=DIM, anchor="w").pack(anchor="w", pady=(3, 14))
            actions = tk.Frame(info, bg=PANEL)
            actions.pack(anchor="w")
            if paths:
                GlassButton(actions, "▶  Play", lambda: self.play_collection(paths), 10, bg=ACCENT, fg=ON, h=36, bold=True).pack(side="left", padx=(0, 6))
                GlassButton(actions, "⇄  Shuffle", lambda: self.play_collection(paths, True), 10, bg=PANEL2, h=36).pack(side="left", padx=4)
            if kind == "genre":
                GlassButton(actions, "+  Add songs", lambda: self._add_to_genre_dialog(title), 10, bg=PANEL2, h=36).pack(side="left", padx=4)

            scroll = ScrollArea(p)
            scroll.pack(fill="both", expand=True)
            list_card = tk.Frame(scroll.inner, bg=PANEL, highlightbackground=HAIRLINE, highlightthickness=1, bd=0, padx=6, pady=6)
            list_card.pack(fill="x", pady=(0, 16))
            self.collection_container = list_card
            self._render_collection_rows(paths, stack_name)
            scroll.refresh()

        self.transition(build, "library")
        self.highlight()

    def _render_collection_rows(self, songs, stack_name=None):
        if not hasattr(self, "collection_container") or not self.collection_container.winfo_exists():
            return
        for w in self.collection_container.winfo_children():
            w.destroy()
        self.track_rows = []
        current = self.state.get("path")
        for i, path in enumerate(songs):
            if i > 0:
                tk.Frame(self.collection_container, bg=BORDER, height=1).pack(fill="x", padx=8)
            info = self.song_info(path)
            sub = info["artist"] + (f" · {info['album']}" if info["album"] and info["album"] != info["title"] else "")
            row = tk.Frame(self.collection_container, bg=PANEL, padx=10, pady=8, cursor="hand2")
            row.pack(fill="x")
            num = tk.Label(row, text="▶" if path == current else f"{i + 1:02d}", width=4, bg=PANEL,
                           fg=ACCENT if path == current else DIM, font=(MONO, 9, "bold"))
            num.pack(side="left")
            cov = CoverCanvas(row, size=38, seed=info["title"] + info["artist"], radius=9, bg=PANEL)
            cov.pack(side="left", padx=(2, 10))
            self.request_cover(path, 38, lambda img, c=cov, p=path: self._set_cover_label(c, img, p))
            GlassButton(row, "⋯", lambda p=path, ss=songs: self._collection_popup(p, ss, stack_name), 11,
                        bg=PANEL, fg=DIM, w=32, h=30).pack(side="right", padx=(8, 2))
            txt = tk.Frame(row, bg=PANEL)
            txt.pack(side="left", fill="x", expand=True)
            title_lbl = tk.Label(txt, text=info["title"], bg=PANEL, fg=ACCENT if path == current else TEXT,
                                 font=(FONT, 10, "bold"), anchor="w")
            sub_lbl = tk.Label(txt, text=sub, bg=PANEL, fg=DIM, font=(FONT, 9), anchor="w")
            title_lbl.pack(fill="x")
            sub_lbl.pack(fill="x")
            for w in (row, num, txt, title_lbl, sub_lbl):
                w.bind("<Button-1>", lambda e, p=path, ss=songs: self.play_collection_song(p, ss))
                w.bind("<Button-3>", lambda e, p=path, ss=songs: self._collection_popup(p, ss, stack_name, e))
            self.track_rows.append((path, row, [], num, title_lbl))
        if not songs:
            tk.Label(self.collection_container, text="No songs here yet.", bg=PANEL, fg=DIM, font=(FONT, 10)).pack(pady=28)

    def _filter_collection(self, q):
        if getattr(self, "_col_after", None):
            try:
                self.root.after_cancel(self._col_after)
            except Exception:
                pass
        stack_name = self.collection_meta[2] if self.collection_meta and self.collection_meta[0] == "genre" else None
        def redraw():
            full = self._collection_full_paths()
            self._render_collection_rows([p for p in full if self._song_matches(p, q)], stack_name)
            self.highlight()
        self._col_after = self.root.after(120, redraw)

    # ---------- Queue ----------
    def show_queue(self):
        self.screen = "queue"
        self.vid.pack_forget()
        items = self.effective_queue()
        current = self.state.get("path")

        def build(p):
            top = tk.Frame(p, bg=BG)
            top.pack(fill="x", pady=(0, 14))
            actions = tk.Frame(top, bg=BG)
            actions.pack(side="right", pady=6)
            if items:
                GlassButton(actions, "Play from start", lambda: self.start(0, items), 9, bg=ACCENT, fg=ON, h=34, bold=True).pack(side="left", padx=4)
                GlassButton(actions, "Shuffle", lambda: self.cmd("playlist-shuffle"), 9, bg=PANEL2, h=34).pack(side="left", padx=4)
            GlassButton(actions, "Clear", self._clear_queue, 9, bg=PANEL2, h=34).pack(side="left", padx=4)
            left = tk.Frame(top, bg=BG)
            left.pack(side="left", fill="x", expand=True)
            tk.Label(left, text="Queue", font=(FONT, 24, "bold"), bg=BG, fg=TEXT, anchor="w").pack(anchor="w")
            tk.Label(left, text=f"{len(items)} queued tracks", font=(MONO, 9), bg=BG, fg=DIM, anchor="w").pack(anchor="w")

            scroll = ScrollArea(p)
            scroll.pack(fill="both", expand=True)
            card = tk.Frame(scroll.inner, bg=PANEL, highlightbackground=HAIRLINE, highlightthickness=1, bd=0, padx=6, pady=6)
            card.pack(fill="x", pady=(0, 18))
            for i, path in enumerate(items):
                if i > 0:
                    tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=8)
                info = self.song_info(path)
                active = path == current
                row = tk.Frame(card, bg=PANEL, padx=10, pady=8, cursor="hand2")
                row.pack(fill="x")
                tk.Label(row, text="▶" if active else str(i + 1), width=4, bg=PANEL, fg=ACCENT if active else DIM, font=(MONO, 9, "bold")).pack(side="left")
                cov = CoverCanvas(row, size=38, seed=info["title"] + info["artist"], radius=9, bg=PANEL)
                cov.pack(side="left", padx=(2, 10))
                self.request_cover(path, 38, lambda img, c=cov, p=path: self._set_cover_label(c, img, p))
                GlassButton(row, "×", lambda idx=i: self._remove_queue_item(idx), 11, bg=PANEL, fg=DIM, w=32, h=30, sheen=False).pack(side="right", padx=(8, 0))
                box = tk.Frame(row, bg=PANEL)
                box.pack(side="left", fill="x", expand=True)
                tl = tk.Label(box, text=info["title"], bg=PANEL, fg=ACCENT if active else TEXT, font=(FONT, 10, "bold"), anchor="w")
                sl = tk.Label(box, text=info["artist"], bg=PANEL, fg=DIM, font=(FONT, 9), anchor="w")
                tl.pack(fill="x")
                sl.pack(fill="x")
                for w in (row, box, tl, sl):
                    w.bind("<Button-1>", lambda e, idx=i: self._jump_queue(idx, items))
            if not items:
                tk.Label(card, text="Queue is empty — play any song from Home or Library to fill it.",
                         bg=PANEL, fg=DIM, font=(FONT, 10)).pack(pady=32)
            scroll.refresh()

        self.transition(build, "queue")

    # ---------- Playlist Detail ----------
    def open(self, folder):
        self.view, self.songs = folder, songs_in(folder)
        self.screen = "playlist"
        if any(x.lower().endswith(VIDEO) for x in self.songs):
            self.vid.pack(fill="x", before=self.page)
            self.vid.update()
        else:
            self.vid.pack_forget()
        self.mark("library")

        def build(p):
            GlassButton(p, "‹  Back to playlists", lambda: self.library("playlists"), 9, bg=PANEL2, h=32).pack(anchor="w", pady=(0, 12))
            banner = OledCard(p, fill=PANEL, radius=24, padx=22, pady=20, bg=BG)
            banner.pack(fill="x", pady=(0, 14))
            title = self.playlist_display_name(folder)
            cov = CoverCanvas(banner.body, size=136, seed=title, radius=16, bg=PANEL)
            cov.pack(side="left")
            if self.songs:
                self.request_cover(self.songs[0], 136, lambda img, c=cov: self._set_cover_label(c, img))
            info = tk.Frame(banner.body, bg=PANEL)
            info.pack(side="left", fill="both", expand=True, padx=22)
            trow = tk.Frame(info, bg=PANEL)
            trow.pack(fill="x")
            tk.Label(trow, text=title[:48], font=(FONT, 24, "bold"), bg=PANEL, fg=TEXT, anchor="w").pack(side="left")
            GlassButton(trow, "✎  Rename", lambda f=folder: self.rename_playlist(f), 9, bg=PANEL2, fg=DIM, h=30).pack(side="left", padx=12)
            tk.Label(info, text=f"{len(self.songs)} tracks · {folder}", font=(MONO, 9), bg=PANEL, fg=DIM, anchor="w").pack(anchor="w", pady=(4, 14))
            actions = tk.Frame(info, bg=PANEL)
            actions.pack(anchor="w")
            GlassButton(actions, "▶  Play all", self.play_all, 10, bg=ACCENT, fg=ON, h=36, bold=True).pack(side="left", padx=(0, 6))
            GlassButton(actions, "⇄  Shuffle", self._play_shuffled, 10, bg=PANEL2, h=36).pack(side="left", padx=4)
            if os.path.dirname(os.path.abspath(folder)) == os.path.abspath(LIB):
                GlassButton(actions, "+  Add songs", self.add_songs, 10, bg=PANEL2, h=36).pack(side="left", padx=4)
            GlassButton(actions, "⋮", self._folder_options, 12, bg=PANEL2, w=36, h=36, radius=18).pack(side="left", padx=4)

            scroll = ScrollArea(p)
            scroll.pack(fill="both", expand=True)
            list_card = tk.Frame(scroll.inner, bg=PANEL, highlightbackground=HAIRLINE, highlightthickness=1, bd=0, padx=6, pady=6)
            list_card.pack(fill="x", pady=(0, 16))
            self.track_container = list_card
            self._render_track_rows(self.songs)
            scroll.refresh()

        self.transition(build, "library")
        self.highlight()

    def _render_track_rows(self, songs):
        for w in self.track_container.winfo_children():
            w.destroy()
        self.track_rows = []
        current = self.state.get("path")
        for i, path in enumerate(songs):
            if i > 0:
                tk.Frame(self.track_container, bg=BORDER, height=1).pack(fill="x", padx=8)
            info = self.song_info(path)
            row = tk.Frame(self.track_container, bg=PANEL, padx=10, pady=8, cursor="hand2")
            row.pack(fill="x")
            num = tk.Label(row, text="▶" if path == current else f"{i + 1:02d}", width=4, bg=PANEL,
                           fg=ACCENT if path == current else DIM, font=(MONO, 9, "bold"))
            num.pack(side="left")
            cov = CoverCanvas(row, size=38, seed=info["title"] + info["artist"], radius=9, bg=PANEL)
            cov.pack(side="left", padx=(2, 10))
            self.request_cover(path, 38, lambda img, c=cov, p=path: self._set_cover_label(c, img, p))
            GlassButton(row, "⋯", lambda p=path: self._track_popup(p), 11, bg=PANEL, fg=DIM, w=32, h=30, sheen=False).pack(side="right", padx=(6, 0))
            if os.path.isfile(os.path.splitext(path)[0] + ".lrc") or path in self.data.get("lyrics", {}):
                tk.Label(row, text="LRC", bg=PANEL, fg=ACCENT, font=(MONO, 8, "bold")).pack(side="right", padx=6)
            txt = tk.Frame(row, bg=PANEL)
            txt.pack(side="left", fill="x", expand=True)
            title_lbl = tk.Label(txt, text=info["title"], bg=PANEL, fg=ACCENT if path == current else TEXT,
                                 font=(FONT, 10, "bold"), anchor="w")
            sub_lbl = tk.Label(txt, text=info["artist"], bg=PANEL, fg=DIM, font=(FONT, 9), anchor="w")
            title_lbl.pack(fill="x")
            sub_lbl.pack(fill="x")
            for w in (row, num, txt, title_lbl, sub_lbl):
                w.bind("<Button-1>", lambda e, p=path: self.play_path(p))
                w.bind("<Button-3>", lambda e, p=path: self._track_popup(p, e))
            self.track_rows.append((path, row, [], num, title_lbl))
        if not songs:
            tk.Label(self.track_container, text="No tracks in this playlist yet.", bg=PANEL, fg=DIM, font=(FONT, 10)).pack(pady=28)

    # ---------- Import Music (Rounded Cards + Persistent Auto-Reset Progress) ----------
    def import_page(self, focus_album=False):
        self.screen = "import"
        self.vid.pack_forget()

        def build(p):
            scroll = ScrollArea(p)
            scroll.pack(fill="both", expand=True)
            rootp = scroll.inner
            self.heading(
                rootp, "", "Import music",
                "Downloads stay active across tabs and the progress bar resets automatically 3 seconds after completion.",
            )

            cards = tk.Frame(rootp, bg=BG)
            cards.pack(fill="x")
            for col in range(3):
                cards.columnconfigure(col, weight=1, uniform="imp")

            specs = [
                (0, "youtube", "YouTube Music", "Uses yt-dlp + ffmpeg + deno", "https://music.youtube.com/playlist?list=...", "Download playlist", "yt_entry"),
                (1, "spotify", "Spotify playlist", "Uses spotdl or public embed fallback", "https://open.spotify.com/playlist/...", "Download playlist", "sp_entry"),
                (2, "album", "Album", "Saves into its own album folder", "YouTube Music or Spotify album link", "Import album", "album_entry"),
            ]
            for col, kind, title, note, ph, cta, attr in specs:
                pad = (0, 7) if col == 0 else ((7, 0) if col == 2 else (7, 7))
                c = OledCard(cards, fill=PANEL, radius=22, padx=18, pady=18, bg=BG)
                c.grid(row=0, column=col, sticky="nsew", padx=pad)
                tk.Label(c.body, text=title, font=(FONT, 13, "bold"), bg=PANEL, fg=TEXT, anchor="w").pack(fill="x")
                tk.Label(c.body, text=note, font=(FONT, 9), bg=PANEL, fg=DIM, anchor="w").pack(fill="x", pady=(2, 12))
                inp = OledInput(c.body, placeholder=ph, width=220, height=38, bg=PANEL, fill=BG, on_submit=lambda k=kind: self.start_import(k))
                inp.pack(fill="x")
                setattr(self, attr, inp.entry)
                GlassButton(c.body, cta, lambda k=kind: self.start_import(k), 10, bg=ACCENT, fg=ON, h=38, bold=True).pack(fill="x", pady=(12, 0))
                if kind == "spotify" and not shutil.which("spotdl"):
                    GlassButton(c.body, "Install spotdl", lambda: self.install("spotdl"), 9, bg=PANEL2, h=32).pack(fill="x", pady=(8, 0))

            prog = OledCard(rootp, fill=PANEL, radius=24, padx=20, pady=18, bg=BG)
            prog.pack(fill="x", pady=(18, 20))
            top = tk.Frame(prog.body, bg=PANEL)
            top.pack(fill="x")
            GlassButton(top, "Stop download", self.cancel_imports, 9, bg=PANEL2, h=32).pack(side="right", padx=(10, 0))
            self.import_status = tk.Label(top, text="Ready", font=(FONT, 12, "bold"), bg=PANEL, fg=TEXT, anchor="w")
            self.import_status.pack(side="left", fill="x", expand=True)

            self.import_bar = Slider(prog.body, None, bg=PANEL, readonly=True)
            self.import_bar.pack(fill="x", pady=(12, 12))

            # Clean non-nested bordered log container with dedicated slim scrollbar (never clips)
            log_frame = tk.Frame(prog.body, bg=BG, highlightbackground=BORDER, highlightthickness=1, bd=0, padx=8, pady=8)
            log_frame.pack(fill="x")
            self.import_log = tk.Text(
                log_frame, font=(MONO, 9), bg=BG, fg=DIM, relief="flat", wrap="word",
                height=12, state="disabled", highlightthickness=0, bd=0, padx=4, pady=2,
            )
            log_sb = OledScrollbar(log_frame, self.import_log.yview, bg=BG)
            self.import_log.configure(yscrollcommand=log_sb.set)
            log_sb.pack(side="right", fill="y", padx=(6, 0))
            self.import_log.pack(side="left", fill="both", expand=True)

            self._hydrate_import_ui()
            prog.sync_size()
            scroll.refresh()
            if focus_album:
                self.root.after(150, self.album_entry.focus_set)

        self.transition(build, "import")

    # ---------- Lyrics & Sync Editor (LRCLIB + LrcSong + Subtitle Tools + LRCGET) ----------
    def show_lyrics(self):
        self.screen = "lyrics"
        self.vid.pack_forget()
        path = self.state.get("path")

        def build(p):
            top = tk.Frame(p, bg=BG)
            top.pack(fill="x", pady=(0, 12))
            actions = tk.Frame(top, bg=BG)
            actions.pack(side="right", pady=6, padx=(10, 0))
            GlassButton(actions, "Choose song", self._pick_lyrics_song, 9, bg=PANEL2, h=36).pack(side="left", padx=4)
            GlassButton(actions, "Edit & sync", lambda: self.lyrics_editor(self._lyric_path()), 9, bg=ACCENT, fg=ON, h=36, bold=True).pack(side="left", padx=4)
            info = tk.Frame(top, bg=BG)
            info.pack(side="left", fill="x", expand=True)
            self.lyric_title = tk.Label(info, text=self.song_info(path)["title"] if path else "Lyrics",
                                        font=(FONT, 24, "bold"), bg=BG, fg=TEXT, anchor="w")
            self.lyric_title.pack(fill="x")
            self.lyric_sub = tk.Label(info, text=self.song_info(path)["artist"] if path else "Choose a song to view synced lyrics",
                                      font=(FONT, 10), bg=BG, fg=DIM, anchor="w")
            self.lyric_sub.pack(fill="x")

            src_card = OledCard(p, fill=PANEL, radius=18, padx=14, pady=8, bg=BG)
            src_card.pack(fill="x", pady=(0, 12))
            tk.Label(src_card.body, text="Synced .lrc sources:", font=(FONT, 9, "bold"), bg=PANEL, fg=DIM).pack(side="left", padx=(0, 10))
            for sname, surl, _sd in LYRICS_SOURCES:
                GlassButton(src_card.body, f"{sname} ↗", lambda u=surl: webbrowser.open(u), 8, bg=PANEL2, h=28).pack(side="left", padx=3)

            body = tk.Frame(p, bg=BG)
            body.pack(fill="both", expand=True)
            body.columnconfigure(0, weight=3, uniform="lyr")
            body.columnconfigure(1, weight=2, uniform="lyr")
            body.rowconfigure(0, weight=1)

            left_card = OledCard(body, fill=PANEL, radius=24, padx=18, pady=16, bg=BG, stretch=True)
            left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
            self.lyric_text = tk.Text(left_card.body, font=(FONT, 13), bg=PANEL, fg=TEXT, relief="flat", bd=0, wrap="word",
                                      padx=8, pady=8, spacing1=8, spacing3=8, cursor="arrow", highlightthickness=0)
            self.lyric_text.tag_configure("active", foreground=ACCENT, background=SOFT, font=(FONT, 14, "bold"))
            self.lyric_text.pack(fill="both", expand=True)
            self.lyric_text.bind("<Key>", lambda e: "break")

            right_card = OledCard(body, fill=PANEL, radius=24, padx=20, pady=20, bg=BG, stretch=True)
            right_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
            cov = CoverCanvas(right_card.body, size=150, seed=path or "lyrics", radius=16, bg=PANEL)
            cov.pack(pady=(6, 16))
            if path:
                self.request_cover(path, 150, lambda img, c=cov, pth=path: self._set_cover_label(c, img, pth))
            vis = VisualizerCanvas(right_card.body, self.analyzer, bars=self.nbar(), height=140, bg=PANEL)
            vis.enabled = bool(self.data.get("visualizer", True))
            vis.pack(fill="x", pady=(4, 16))
            self._lyr_vis = vis
            GlassButton(right_card.body, "Open lyrics & sync editor", lambda: self.lyrics_editor(self._lyric_path()),
                        9, bg=PANEL2, h=36).pack(fill="x")

        self.transition(build, "lyrics")
        self.lyric_track = None
        self.preview_lyrics_path = None
        self._load_lyric_view()

    def lyrics_editor(self, path=None):
        path = path or self._lyric_path()
        if not path:
            messagebox.showinfo("Choose a song", "Open a playlist and right-click a song to add lyrics.")
            return
        win = tk.Toplevel(self.root, bg=BG, padx=20, pady=18)
        win.title("Lyrics & sync — " + self.song_info(path)["title"])
        win.geometry("920x680")
        win.minsize(740, 560)
        win.transient(self.root)
        tk.Label(win, text=self.song_info(path)["title"], font=(FONT, 18, "bold"), bg=BG, fg=TEXT, anchor="w").pack(fill="x")
        tk.Label(win, text="Paste plain lines or LRC timestamps like [01:12.40]. Saves as .lrc beside the song when writable.",
                 font=(FONT, 9), bg=BG, fg=DIM, anchor="w").pack(fill="x", pady=(2, 10))

        src_card = OledCard(win, fill=PANEL, radius=16, padx=12, pady=8, bg=BG)
        src_card.pack(fill="x", pady=(0, 8))
        tk.Label(src_card.body, text="Synced .lrc sources:", font=(FONT, 9, "bold"), bg=PANEL, fg=DIM).pack(side="left", padx=(0, 8))
        for sname, surl, _sd in LYRICS_SOURCES:
            GlassButton(src_card.body, f"{sname} ↗", lambda u=surl: webbrowser.open(u), 8, bg=PANEL2, h=28).pack(side="left", padx=3)

        toolbar = OledCard(win, fill=PANEL, radius=16, padx=8, pady=8, bg=BG)
        toolbar.pack(fill="x", pady=(0, 10))

        ed_card = OledCard(win, fill=PANEL, radius=18, padx=12, pady=10, bg=BG, stretch=True)
        ed_card.pack(fill="both", expand=True)
        editor = tk.Text(ed_card.body, font=(MONO, 11), bg=PANEL, fg=TEXT, insertbackground=ACCENT, relief="flat",
                         wrap="word", highlightthickness=0, undo=True)
        editor.pack(fill="both", expand=True)
        editor.insert("1.0", self.load_lyrics(path))

        def pos_now():
            if self.state.get("path") == path:
                return float(self.state.get("time-pos") or 0)
            if messagebox.askyesno("Play this song?", "This song is not playing. Start it now to sync timestamps?", parent=win):
                self.play_collection_song(path, self.library_songs())
            return float(self.state.get("time-pos") or 0)

        def stamp_current():
            pos = pos_now()
            line = editor.index("insert").split(".")[0]
            content = clean_timestamp(editor.get(f"{line}.0", f"{line}.end"))
            editor.delete(f"{line}.0", f"{line}.end")
            editor.insert(f"{line}.0", f"{lrc_stamp(pos)} {content}")

        def shift_all(d):
            editor.delete("1.0", "end")
            editor.insert("1.0", shift_lrc(editor.get("1.0", "end-1c"), d))

        def auto_sync():
            lines_ = [clean_timestamp(x) for x in editor.get("1.0", "end").splitlines() if clean_timestamp(x)]
            if not lines_:
                return
            dur = float(self.state.get("duration") or 0) if self.state.get("path") == path else 0
            if dur <= 10:
                dur = simpledialog.askfloat("Song length", "Duration in seconds:", initialvalue=180, minvalue=10, parent=win) or 180
            step = max(1.5, (dur - 4.0) / max(1, len(lines_)))
            editor.delete("1.0", "end")
            editor.insert("1.0", "\n".join(f"{lrc_stamp(i * step)} {ln}" for i, ln in enumerate(lines_)))

        def import_file():
            f = filedialog.askopenfilename(title="Import lyrics", filetypes=[("Lyrics", "*.lrc *.txt"), ("All files", "*.*")], parent=win)
            if f:
                with open(f, encoding="utf-8", errors="replace") as fh:
                    editor.delete("1.0", "end")
                    editor.insert("1.0", fh.read())

        def save_it(close=False):
            self.save_lyrics(path, editor.get("1.0", "end").strip())
            if self.screen == "lyrics":
                self.lyric_track = None
            if close:
                win.destroy()

        for label, fn, col in (
            ("Time current line", stamp_current, ACCENT),
            ("−0.5s all", lambda: shift_all(-0.5), PANEL2),
            ("+0.5s all", lambda: shift_all(0.5), PANEL2),
            ("Auto-sync lines", auto_sync, PANEL2),
            ("Import .lrc / .txt", import_file, PANEL2),
        ):
            GlassButton(toolbar.body, label, fn, 9, bg=col, fg=ON if col == ACCENT else TEXT, h=32).pack(side="left", padx=3)

        bottom = tk.Frame(win, bg=BG)
        bottom.pack(fill="x", pady=(10, 0))
        GlassButton(bottom, "Save & close", lambda: save_it(True), 10, bg=ACCENT, fg=ON, h=38, bold=True).pack(side="right", padx=(6, 0))
        GlassButton(bottom, "Save", save_it, 10, bg=PANEL2, h=38).pack(side="right")

    # ---------- Now Playing (3-Column Deep OLED Layout) ----------
    def now_playing(self):
        self.screen = "now"
        self.vid.pack_forget()

        def build(p):
            body = tk.Frame(p, bg=BG)
            body.pack(fill="both", expand=True)
            body.columnconfigure(0, weight=2, uniform="np")
            body.columnconfigure(1, weight=3, uniform="np")
            body.columnconfigure(2, weight=2, uniform="np")
            body.rowconfigure(0, weight=1)

            left = OledCard(body, fill=PANEL, radius=24, padx=22, pady=22, bg=BG, stretch=True)
            left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
            self.np_art = CoverCanvas(left.body, size=220, seed=self.state.get("path") or "now", radius=18, bg=PANEL)
            self.np_art.pack(pady=(6, 18))
            self.np_title = tk.Label(left.body, text=self.title.cget("text"), font=(FONT, 17, "bold"), bg=PANEL, fg=TEXT, wraplength=240, justify="left", anchor="w")
            self.np_sub = tk.Label(left.body, text=self.sub.cget("text"), font=(FONT, 10), bg=PANEL, fg=DIM, wraplength=240, justify="left", anchor="w")
            self.np_title.pack(fill="x")
            self.np_sub.pack(fill="x", pady=(3, 0))

            center = OledCard(body, fill=PANEL, radius=24, padx=22, pady=22, bg=BG, stretch=True)
            center.grid(row=0, column=1, sticky="nsew", padx=8)
            tk.Label(center.body, text="Spectrum visualiser", font=(FONT, 12, "bold"), bg=PANEL, fg=TEXT, anchor="w").pack(fill="x")
            tk.Label(center.body, text="Halts automatically when paused or turned off.", font=(FONT, 9), bg=PANEL, fg=DIM, anchor="w").pack(fill="x", pady=(2, 16))
            big_vis = VisualizerCanvas(center.body, self.analyzer, bars=self.nbar(), height=250, bg=PANEL)
            big_vis.enabled = bool(self.data.get("visualizer", True))
            big_vis.pack(fill="both", expand=True, pady=(6, 16))
            self._np_vis = big_vis
            opts = tk.Frame(center.body, bg=PANEL)
            opts.pack(fill="x")
            for count in (16, 24, 32, 48):
                GlassButton(opts, str(count), lambda n=count: self.set_vis_bars(n), 9,
                            bg=ACCENT if self.nbar() == count else PANEL2,
                            fg=ON if self.nbar() == count else DIM, w=40, h=32).pack(side="left", padx=2)
            GlassButton(opts, "Turn off" if self.data.get("visualizer", True) else "Turn on", self.toggle_visualizer,
                        9, bg=PANEL2, h=32).pack(side="right")

            right = OledCard(body, fill=PANEL, radius=24, padx=20, pady=22, bg=BG, stretch=True)
            right.grid(row=0, column=2, sticky="nsew", padx=(8, 0))
            top = tk.Frame(right.body, bg=PANEL)
            top.pack(fill="x", pady=(0, 10))
            tk.Label(top, text="Synced lyrics", font=(FONT, 12, "bold"), bg=PANEL, fg=TEXT).pack(side="left")
            GlassButton(top, "Edit", lambda: self.lyrics_editor(self.state.get("path")), 9, bg=PANEL2, h=28).pack(side="right")
            self.np_lyric_labels = []
            for _ in range(7):
                lbl = tk.Label(right.body, text="", font=(FONT, 10), bg=PANEL, fg=DIM, wraplength=240, justify="left", anchor="w")
                lbl.pack(fill="x", pady=6)
                self.np_lyric_labels.append(lbl)

        self.transition(build, "now")
        self._refresh_now_art()

    def _refresh_now_art(self):
        path = self.state.get("path")
        if not hasattr(self, "np_art") or not self.np_art.winfo_exists():
            return
        self.np_art.set_track(path or "now", None)
        if path:
            self.request_cover(path, 220, lambda img, p=path: self._set_cover_label(self.np_art, img, p, True))
        self.np_title.config(text=self.title.cget("text"))
        self.np_sub.config(text=self.sub.cget("text"))

    # ---------- Settings & Themes (Segmented Capsule + Custom Hex + Changelog) ----------
    def settings(self, tab=None):
        if tab:
            self.settings_tab = tab
        self.screen = "settings"
        self.vid.pack_forget()

        def build(p):
            scroll = ScrollArea(p)
            scroll.pack(fill="both", expand=True)
            rootp = scroll.inner
            self.heading(rootp, "", "Settings & themes", f"TunesEnhanced {VERSION} · Saved automatically to library.json")

            seg = OledSegment(
                rootp,
                [("appearance", "Appearance & themes"), ("tools", "Performance & tools"), ("changelog", "Changelog")],
                self.settings_tab, self.settings, bg=BG,
            )
            seg.pack(anchor="w", pady=(0, 18))

            if self.settings_tab == "appearance":
                tk.Label(rootp, text="Accent colour", font=(FONT, 13, "bold"), bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 8))
                acard = OledCard(rootp, fill=PANEL, radius=24, padx=20, pady=18, bg=BG)
                acard.pack(fill="x", pady=(0, 18))
                sgrid = tk.Frame(acard.body, bg=PANEL)
                sgrid.pack(fill="x")
                seen_colors = set()
                unique = []
                for name, color in ACCENTS.items():
                    if color not in seen_colors:
                        unique.append((name, color))
                        seen_colors.add(color)
                for idx, (name, color) in enumerate(unique):
                    active = self.data.get("accent") == name or (self.data.get("accent") == "Blue" and name == "Sky")
                    cell = tk.Frame(sgrid, bg=PANEL, cursor="hand2")
                    cell.grid(row=idx // 6, column=idx % 6, padx=10, pady=6)
                    c = tk.Canvas(cell, width=42, height=42, bg=PANEL, highlightthickness=0)
                    if active:
                        c.create_oval(2, 2, 40, 40, outline=TEXT, width=2)
                    c.create_oval(6, 6, 36, 36, fill=color, outline="")
                    c.pack()
                    lbl = tk.Label(cell, text=name, font=(FONT, 8, "bold" if active else "normal"),
                                   bg=PANEL, fg=ACCENT if active else DIM)
                    lbl.pack()
                    for w in (cell, c, lbl):
                        w.bind("<Button-1>", lambda e, n=name: (self.data.__setitem__("accent", n), self.save(), self.restyle()))

                tk.Frame(acard.body, bg=BORDER, height=1).pack(fill="x", pady=14)
                crow = tk.Frame(acard.body, bg=PANEL)
                crow.pack(fill="x")
                tk.Label(crow, text="Custom accent hex", font=(FONT, 10), bg=PANEL, fg=DIM).pack(side="left", padx=(0, 10))
                hex_var = tk.StringVar(value=ACCENT)
                hinp = OledInput(crow, textvariable=hex_var, width=124, height=34, bg=PANEL, fill=BG, mono=True)
                hinp.pack(side="left", padx=(0, 8))

                def apply_hex():
                    val = hex_var.get().strip()
                    if not is_hex_color(val):
                        messagebox.showerror("Invalid hex colour", "Use a 6-digit hex colour such as #ff5a7a.")
                        return
                    self.data["accent"] = "Custom"
                    self.data["accent_custom"] = val.lower()
                    self.save()
                    self.restyle()

                def open_picker():
                    picked = colorchooser.askcolor(color=ACCENT, title="Choose accent colour", parent=self.root)[1]
                    if picked and is_hex_color(picked):
                        hex_var.set(picked.lower())
                        apply_hex()

                GlassButton(crow, "Apply hex", apply_hex, 9, bg=ACCENT, fg=ON, h=32, bold=True).pack(side="left", padx=3)
                GlassButton(crow, "Color picker…", open_picker, 9, bg=PANEL2, h=32).pack(side="left", padx=3)

                tk.Label(rootp, text="Theme palette", font=(FONT, 13, "bold"), bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 8))
                grid = tk.Frame(rootp, bg=BG)
                grid.pack(fill="x", pady=(0, 16))
                for col in range(3):
                    grid.columnconfigure(col, weight=1, uniform="th")
                theme_names = [k for k in THEMES.keys() if k not in ("Dark", "Light")]
                for i, name in enumerate(theme_names):
                    t = THEMES[name]
                    active = self.data.get("theme") == name
                    tc = OledCard(grid, fill=PANEL, border=ACCENT if active else HAIRLINE, radius=20, padx=14, pady=12, bg=BG)
                    tc.grid(row=i // 3, column=i % 3, sticky="ew", padx=5, pady=5)
                    sw = tk.Canvas(tc.body, height=38, bg=PANEL, highlightthickness=0, cursor="hand2")
                    sw.pack(fill="x")
                    def paint_sw(_=None, canvas=sw, th=t, tname=name):
                        canvas.delete("all")
                        w = max(120, canvas.winfo_width())
                        seg_w = w / 4
                        prev_acc = THEME_PREVIEW_ACCENTS.get(tname, ACCENT)
                        for idx, col_hex in enumerate((th["BG"], th["PANEL"], th["PANEL2"], prev_acc)):
                            canvas.create_rectangle(idx * seg_w, 2, (idx + 1) * seg_w, 36, fill=col_hex, outline="")
                        rr(canvas, 0, 2, w - 1, 36, 10, fill="", outline=HAIRLINE, width=1)
                    sw.bind("<Configure>", paint_sw)
                    sw.after_idle(paint_sw)
                    lbl = tk.Label(tc.body, text=("✓  " if active else "") + name, font=(FONT, 10, "bold"),
                                   bg=PANEL, fg=ACCENT if active else TEXT, anchor="w", cursor="hand2")
                    lbl.pack(fill="x", pady=(8, 0))
                    for w in (tc, tc.body, sw, lbl):
                        w.bind("<Button-1>", lambda e, n=name: (self.data.__setitem__("theme", n), self.save(), self.restyle()))

                dens = OledCard(rootp, fill=PANEL, radius=22, padx=20, pady=16, bg=BG)
                dens.pack(fill="x", pady=(0, 18))
                tk.Label(dens.body, text="Tile density", font=(FONT, 12, "bold"), bg=PANEL, fg=TEXT, anchor="w").pack(fill="x")
                trow = tk.Frame(dens.body, bg=PANEL)
                trow.pack(anchor="w", pady=(10, 0))
                for mode in ("Roomy", "Compact"):
                    active = self.data.get("tile") == mode
                    GlassButton(trow, f"{mode} tiles", lambda m=mode: self._set_tile(m), 9,
                                bg=ACCENT if active else PANEL2, fg=ON if active else DIM, h=34, bold=True).pack(side="left", padx=(0, 8))

            elif self.settings_tab == "tools":
                row2 = tk.Frame(rootp, bg=BG)
                row2.pack(fill="x", pady=(0, 16))
                for col in (0, 1):
                    row2.columnconfigure(col, weight=1, uniform="set")
                viscard = OledCard(row2, fill=PANEL, radius=22, padx=20, pady=18, bg=BG)
                viscard.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
                tk.Label(viscard.body, text="Low-VRAM & visualiser", font=(FONT, 12, "bold"), bg=PANEL, fg=TEXT, anchor="w").pack(fill="x")
                vdesc = tk.Label(viscard.body, text="Pure Tk hairline glass uses zero GPU blur shaders to keep VRAM free while gaming on 8 GB GPUs.",
                                 font=(FONT, 9), bg=PANEL, fg=DIM, justify="left", anchor="w")
                vdesc.pack(fill="x", pady=(6, 12))
                viscard.body.bind("<Configure>", lambda e, l=vdesc: l.config(wraplength=max(160, e.width - 4)), add="+")
                vrow = tk.Frame(viscard.body, bg=PANEL)
                vrow.pack(anchor="w")
                on = bool(self.data.get("visualizer", True))
                GlassButton(vrow, f"Visualiser: {'On' if on else 'Off'}", self.toggle_visualizer, 9,
                            bg=ACCENT if on else PANEL2, fg=ON if on else TEXT, h=34, bold=True).pack(side="left", padx=(0, 6))
                GlassButton(vrow, f"{self.nbar()} bars", lambda: self.set_vis_bars(16 if self.nbar() >= 48 else self.nbar() + 8),
                            9, bg=PANEL2, h=34).pack(side="left")

                dep = OledCard(row2, fill=PANEL, radius=22, padx=20, pady=18, bg=BG)
                dep.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
                tk.Label(dep.body, text="Dependencies", font=(FONT, 12, "bold"), bg=PANEL, fg=TEXT, anchor="w").pack(fill="x", pady=(0, 6))
                for name in ("mpv", "ffmpeg", "yt-dlp", "deno", "spotdl"):
                    r = tk.Frame(dep.body, bg=PANEL)
                    r.pack(fill="x", pady=4)
                    ok = bool(shutil.which(name))
                    if not ok:
                        GlassButton(r, "Install", lambda n=name: self.install(n), 8, bg=PANEL2, h=26).pack(side="right", padx=(6, 0))
                    tk.Label(r, text=name, font=(MONO, 9, "bold"), bg=PANEL, fg=TEXT, width=10, anchor="w").pack(side="left")
                    tk.Label(r, text="Installed" if ok else "Not found", font=(FONT, 9), bg=PANEL,
                             fg=ACCENT if ok else DIM).pack(side="left")
                viscard.sync_size()
                dep.sync_size()

                about = OledCard(rootp, fill=PANEL, radius=22, padx=20, pady=16, bg=BG)
                about.pack(fill="x", pady=(0, 18))
                LogoMark(about.body, 36, PANEL).pack(side="left")
                ab = tk.Frame(about.body, bg=PANEL)
                ab.pack(side="left", padx=12, fill="x", expand=True)
                tk.Label(ab, text=f"TunesEnhanced {VERSION}", font=(FONT, 12, "bold"), bg=PANEL, fg=TEXT, anchor="w").pack(fill="x")
                apath = tk.Label(ab, text=f"Music: {LIB} · Config: {CONFIG} · Pillow rounded art: {'Enabled' if HAS_PIL else 'Optional (not installed)'}",
                                 font=(MONO, 8), bg=PANEL, fg=DIM, anchor="w", justify="left")
                apath.pack(fill="x")
                ab.bind("<Configure>", lambda e, l=apath: l.config(wraplength=max(200, e.width - 6)), add="+")
                about.sync_size()

            else:
                tk.Label(rootp, text="Release history", font=(FONT, 13, "bold"), bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 8))
                for ver, tag, notes in CHANGELOG:
                    box = OledCard(rootp, fill=PANEL, radius=22, padx=20, pady=16, bg=BG)
                    box.pack(fill="x", pady=(0, 10))
                    hdr = tk.Frame(box.body, bg=PANEL)
                    hdr.pack(fill="x", pady=(0, 6))
                    tk.Label(hdr, text=f"v{ver}", font=(MONO, 12, "bold"), bg=PANEL,
                             fg=ACCENT if ver == VERSION else TEXT).pack(side="left")
                    tk.Label(hdr, text=f" · {tag}", font=(FONT, 9), bg=PANEL, fg=DIM).pack(side="left")
                    note_lbls = []
                    for note in notes:
                        nl = tk.Label(box.body, text=f"•  {note}", font=(FONT, 9), bg=PANEL, fg=DIM,
                                      anchor="w", justify="left")
                        nl.pack(fill="x", pady=2)
                        note_lbls.append(nl)
                    box.body.bind("<Configure>", lambda e, ls=note_lbls: [l.config(wraplength=max(200, e.width - 6)) for l in ls], add="+")
                    box.sync_size()

                tk.Label(rootp, text="Recommended synced lyrics websites", font=(FONT, 13, "bold"), bg=BG, fg=TEXT).pack(anchor="w", pady=(16, 8))
                for sname, surl, sdesc in LYRICS_SOURCES:
                    lc = OledCard(rootp, fill=PANEL, radius=20, padx=18, pady=14, bg=BG)
                    lc.pack(fill="x", pady=(0, 8))
                    GlassButton(lc.body, "Open site ↗", lambda u=surl: webbrowser.open(u), 9, bg=PANEL2, h=30).pack(side="right", padx=(10, 0))
                    txt = tk.Frame(lc.body, bg=PANEL)
                    txt.pack(side="left", fill="x", expand=True)
                    tk.Label(txt, text=sname, font=(FONT, 11, "bold"), bg=PANEL, fg=TEXT, anchor="w").pack(fill="x")
                    dl = tk.Label(txt, text=sdesc, font=(FONT, 9), bg=PANEL, fg=DIM, anchor="w", justify="left")
                    dl.pack(fill="x", pady=(2, 0))
                    txt.bind("<Configure>", lambda e, l=dl: l.config(wraplength=max(180, e.width - 6)), add="+")
                    lc.sync_size()

            scroll.refresh()

        self.transition(build, "settings")

    def usage(self):
        self.screen = "usage"
        self.vid.pack_forget()

        def build(p):
            self.heading(p, "", "Guide & dependencies")
            card = OledCard(p, fill=PANEL, radius=22, padx=20, pady=16, bg=BG, stretch=True)
            card.pack(fill="both", expand=True)
            box = tk.Text(card.body, font=(MONO, 9), bg=PANEL, fg=TEXT, relief="flat", wrap="word", highlightthickness=0)
            box.pack(fill="both", expand=True)
            box.insert("1.0", USAGE)
            box.config(state="disabled")

        self.transition(build, "usage")

    def highlight(self):
        path = self.state.get("path")
        for idx, (p, row, _widgets, num, title_lbl) in enumerate(self.track_rows):
            if not row.winfo_exists():
                continue
            active = p == path
            try:
                num.config(fg=ACCENT if active else DIM, text="▶" if active else f"{idx + 1:02d}")
                title_lbl.config(fg=ACCENT if active else TEXT)
            except tk.TclError:
                pass


    def request_cover(self, path, size, callback=None):
        """Non-blocking artwork lookup; PhotoImage creation happens only on Tk's thread."""
        if not path:
            if callback:
                callback(None)
            return
        key = (path, size)
        if key in _COVER_CACHE:
            _COVER_CACHE.move_to_end(key)
            if callback:
                callback(_COVER_CACHE[key])
            return
        if key in self.cover_inflight:
            if callback:
                self.cover_inflight[key].append(callback)
            return
        self.cover_inflight[key] = [callback] if callback else []
        threading.Thread(target=self._cover_worker, args=(key,), daemon=True).start()


    def _cover_worker(self, key):
        try:
            data = _cover_png_bytes(key[0], key[1])
        except Exception:
            data = b""
        self.cover_queue.put((key, data))


    def _drain_covers(self):
        for _ in range(4):
            try:
                key, data = self.cover_queue.get_nowait()
            except queue.Empty:
                break
            callbacks = self.cover_inflight.pop(key, [])
            img = None
            if data and not self._closed:
                try:
                    img = _rounded_tk_photo(data, key[1], radius=max(8, int(key[1] * 0.10)))
                    _COVER_CACHE[key] = img
                    while len(_COVER_CACHE) > 32:
                        _COVER_CACHE.popitem(last=False)
                except tk.TclError:
                    img = None
            for cb in callbacks:
                try:
                    cb(img)
                except tk.TclError:
                    pass


    def _set_icon(self):
        try:
            # Embedded 64px logo is supplied during release packaging; vector logo also renders everywhere.
            if "LOGO_PNG_B64" in globals():
                self.icon_img = tk.PhotoImage(data=base64.b64decode(LOGO_PNG_B64))
                self.root.iconphoto(True, self.icon_img)
        except Exception:
            pass


    def _typing(self):
        w = self.root.focus_get()
        return isinstance(w, (tk.Entry, tk.Text))


    def _space(self, _=None):
        if not self._typing():
            self.toggle()
            return "break"


    def _left(self, _=None):
        if not self._typing():
            self.cmd("seek", -5)
            return "break"


    def _right(self, _=None):
        if not self._typing():
            self.cmd("seek", 5)
            return "break"


    def playlists(self):
        os.makedirs(LIB, exist_ok=True)
        own = sorted((e.path for e in os.scandir(LIB) if e.is_dir()), key=str.lower)
        return own + [p for p in self.data["playlists"] if p not in own and os.path.isdir(p)]


    def playlist_display_name(self, folder):
        names = self.data.get("playlist_names") or {}
        return names.get(folder) or os.path.basename(folder) or folder


    def _playlist_menu(self, event, folder):
        menu = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT, activebackground=ACCENT, activeforeground=ON)
        menu.add_command(label="Open playlist", command=lambda: self.open(folder))
        menu.add_command(label="Play now", command=lambda: (self.open(folder), self.play_all()))
        menu.add_command(label="Rename playlist…", command=lambda: self.rename_playlist(folder))
        menu.add_separator()
        menu.add_command(label="Remove / delete playlist", command=lambda: self.remove(folder))
        menu.tk_popup(event.x_root, event.y_root)


    def song_info(self, path):
        ft, fa = track_label(path)
        tags = read_id3_tags(path)
        genre = self.data["track_genres"][path] if path in self.data["track_genres"] else tags.get("genre", "")
        return {"title": tags.get("title") or ft, "artist": tags.get("artist") or (fa if fa != "Local library" else "Unknown artist"),
                "album": tags.get("album", ""), "genre": (genre or "").strip()}


    @staticmethod
    def _norm_dedup_text(value):
        text = re.sub(
            r"\s*[\(\[]\s*(?:official\s*(?:audio|video|music\s*video|lyric\s*video)|lyrics?|audio|hd|hq|mv|visuali[sz]er)\s*[\)\]]",
            "",
            str(value or ""),
            flags=re.I,
        )
        return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


    def _song_dedup_key(self, path, info):
        nt = self._norm_dedup_text(info.get("title", ""))
        artist_raw = (info.get("artist") or "").strip()
        na = "" if artist_raw.lower() in ("", "unknown artist", "local library") else self._norm_dedup_text(artist_raw)
        if nt and na:
            # Handle both "Artist - Title" and "Title - Artist" naming across spotdl / yt-dlp imports.
            return ("meta", tuple(sorted((nt, na))))
        try:
            fsize = os.path.getsize(path)
        except OSError:
            fsize = -1
        return ("file", nt or os.path.basename(path).lower(), fsize)


    def _song_copy_score(self, path, info):
        score = 0
        if os.path.isfile(os.path.splitext(path)[0] + ".lrc") or path in self.data.get("lyrics", {}):
            score += 2
        if info.get("album"):
            score += 1
        if (info.get("artist") or "").lower() not in ("", "unknown artist", "local library"):
            score += 1
        if path in self.data.get("track_genres", {}):
            score += 1
        return score


    def library_songs(self, force=False):
        now = time.monotonic()
        if not force and now - self._lib_cache[0] < 4.0:
            return list(self._lib_cache[1])
        found, seen_paths, seen_keys = [], set(), {}
        for folder in [LIB] + self.data.get("playlists", []):
            for path in songs_in(folder):
                rp = os.path.realpath(path)
                if rp in seen_paths:
                    continue
                seen_paths.add(rp)
                info = self.song_info(path)
                key = self._song_dedup_key(path, info)
                if key in seen_keys:
                    idx = seen_keys[key]
                    existing = found[idx]
                    if self._song_copy_score(path, info) > self._song_copy_score(existing, self.song_info(existing)):
                        found[idx] = path
                else:
                    seen_keys[key] = len(found)
                    found.append(path)
        found.sort(key=lambda p: self.song_info(p)["title"].lower())
        self._lib_cache = (now, found)
        return list(found)


    def _album_groups(self):
        groups = {}
        album_folders = self.data.get("albums", {})
        for path in self.library_songs():
            album = self.song_info(path)["album"]
            if not album and os.path.dirname(path) in album_folders:
                album = album_folders[os.path.dirname(path)]
            if not album:
                continue
            key = album.strip().lower()
            title, paths = groups.get(key, (album.strip(), []))
            if path not in paths:
                paths.append(path)
            groups[key] = (title, paths)
        for folder, title in album_folders.items():
            paths = songs_in(folder) if os.path.isdir(folder) else []
            key = title.strip().lower()
            if key in groups:
                merged = groups[key][1]
                groups[key] = (groups[key][0], list(dict.fromkeys(merged + paths)))
            else:
                groups[key] = (title, paths)
        return groups


    def _genre_groups(self):
        groups = {}
        names = list(self.data.get("genre_stacks", []))
        per_song = []
        for path in self.library_songs():
            g = self.song_info(path)["genre"] or "Unsorted"
            per_song.append((path, g))
            names.append(g)
        for name in names:
            key = name.strip().lower() or "unsorted"
            title = "Unsorted" if key == "unsorted" else name.strip()
            groups.setdefault(key, [title, []])
        for path, g in per_song:
            key = g.strip().lower() or "unsorted"
            groups.setdefault(key, ["Unsorted" if key == "unsorted" else g.strip(), []])[1].append(path)
        return groups


    def _toggle_songs_view(self):
        self.data["songs_view"] = "list" if self.data.get("songs_view", "tiles") == "tiles" else "tiles"
        self.save()
        self.library("songs")


    def _song_matches(self, path, q):
        if not q:
            return True
        info = self.song_info(path)
        return q in " ".join((info["title"], info["artist"], info["album"], info["genre"])).lower()


    def _collection_full_paths(self):
        if not self.collection_meta:
            return []
        kind, key, _title = self.collection_meta
        if kind == "genre":
            return list(self._genre_groups().get(key, (key.title(), []))[1])
        if kind == "album":
            return list(self._album_groups().get(key, (key.title(), []))[1])
        return [p for p in self.songs if os.path.exists(p)]


    def play_collection(self, songs, shuffle=False):
        songs = list(songs)
        if not songs:
            return
        self.songs = list(songs)
        self.shuffle = bool(shuffle or self.shuffle)
        self.data["shuffle"] = self.shuffle
        self.paint_toggles()
        self.save()
        self.start(random.randrange(len(songs)) if shuffle else 0, songs)


    def play_collection_song(self, path, songs):
        queue = list(songs)
        if not queue or path not in queue:
            queue = songs_in(os.path.dirname(path))
        if path not in queue:
            queue = [path] + queue
        self.start(queue.index(path), queue)
        if self.screen == "queue":
            self.root.after(200, self.show_queue)


    def _collection_popup(self, path, songs, stack_name=None, event=None):
        menu = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT, activebackground=ACCENT, activeforeground=ON)
        menu.add_command(label="Play now", command=lambda: self.play_collection_song(path, songs))
        menu.add_command(label="Add to queue", command=lambda: self._append_to_queue(path))
        menu.add_command(label="Genre stack…", command=lambda: self.assign_genre_dialog(path))
        menu.add_command(label="Lyrics…", command=lambda: self.lyrics_editor(path))
        if stack_name:
            menu.add_command(label="Remove from this stack", command=lambda: self.remove_from_genre(path, stack_name))
        menu.add_separator()
        menu.add_command(label="Delete file…", command=lambda: self._delete_track(path))
        menu.tk_popup(event.x_root, event.y_root) if event else menu.tk_popup(self.root.winfo_pointerx(), self.root.winfo_pointery())


    def assign_genre_dialog(self, path):
        groups = self._genre_groups()
        win = tk.Toplevel(self.root, bg=BG, padx=16, pady=14)
        win.title("Genre stack")
        win.geometry("400x440")
        win.transient(self.root)
        tk.Label(win, text=self.song_info(path)["title"], font=(FONT, 12, "bold"), bg=BG, fg=TEXT,
                 wraplength=360, anchor="w").pack(fill="x", pady=(0, 8))
        box = tk.Listbox(win, bg=PANEL, fg=TEXT, selectbackground=ACCENT, selectforeground=ON, relief="flat", font=(FONT, 10))
        names = sorted([v[0] for v in groups.values() if v[0] != "Unsorted"], key=str.lower)
        box.insert("end", *names)
        box.pack(fill="both", expand=True)
        current = self.song_info(path)["genre"]
        if current in names:
            box.selection_set(names.index(current))

        def apply_name(name):
            name = name.strip()
            if not name:
                return
            if name not in self.data["genre_stacks"]:
                self.data["genre_stacks"].append(name)
            self.data["track_genres"][path] = name
            self.save()
            win.destroy()
            self._refresh_after_genre_change()

        def choose(_=None):
            sel = box.curselection()
            if sel:
                apply_name(names[sel[0]])
        def create_new():
            name = simpledialog.askstring("New genre stack", "Genre name:", parent=win)
            if name:
                apply_name(name)
        box.bind("<Double-Button-1>", choose)
        row = tk.Frame(win, bg=BG)
        row.pack(fill="x", pady=(10, 0))
        GlassButton(row, "Set genre", choose, 10, bg=ACCENT, h=36).pack(side="left")
        GlassButton(row, "New & assign", create_new, 10, bg=PANEL, h=36).pack(side="left", padx=6)


    def remove_from_genre(self, path, stack_name):
        # Override to empty moves the song out of its current genre stack into Unsorted.
        self.data["track_genres"][path] = ""
        self.save()
        groups = self._genre_groups()
        if self.collection_meta and not groups.get(stack_name.lower(), ("", []))[1]:
            self.library("genres")
        else:
            self._refresh_after_genre_change()


    def _refresh_after_genre_change(self):
        if self.screen == "collection" and self.collection_meta:
            kind, key, title = self.collection_meta
            self.open_collection(key, kind, title)
        elif self.screen == "library":
            self.library()
        elif self.screen == "playlist" and self.view:
            self.open(self.view)


    def new_genre_stack(self):
        name = simpledialog.askstring("New genre stack", "Stack name:", parent=self.root)
        name = (name or "").strip()
        if not name:
            return
        if name.lower() not in [x.lower() for x in self.data["genre_stacks"]]:
            self.data["genre_stacks"].append(name)
            self.save()
        self.open_collection(name.lower(), "genre", name, [])


    def _add_to_genre_dialog(self, stack_name):
        songs = self.library_songs(force=True)
        win = tk.Toplevel(self.root, bg=BG, padx=16, pady=14)
        win.title(f"Add songs to {stack_name}")
        win.geometry("620x560")
        win.transient(self.root)
        qvar = tk.StringVar()
        entry = tk.Entry(win, textvariable=qvar, bg=PANEL, fg=TEXT, insertbackground=ACCENT, relief="flat", font=(FONT, 10))
        entry.pack(fill="x", ipady=7)
        box = tk.Listbox(win, selectmode="extended", bg=PANEL, fg=TEXT, selectbackground=ACCENT, selectforeground=ON,
                         relief="flat", font=(FONT, 10), highlightthickness=0)
        box.pack(fill="both", expand=True, pady=(10, 8))
        visible = []

        def refill(*_):
            q = qvar.get().strip().lower()
            visible[:] = [p for p in songs if self._song_matches(p, q)]
            box.delete(0, "end")
            box.insert("end", *[self.song_info(p)["title"] + "  —  " + self.song_info(p)["artist"] for p in visible])
        qvar.trace_add("write", refill)
        refill()

        def add_selected():
            for i in box.curselection():
                p = visible[i]
                self.data["track_genres"][p] = stack_name
            if stack_name.lower() != "unsorted" and stack_name not in self.data["genre_stacks"]:
                self.data["genre_stacks"].append(stack_name)
            self.save()
            win.destroy()
            self._refresh_after_genre_change()
        GlassButton(win, "Add selected songs", add_selected, 10, bg=ACCENT, h=38).pack(anchor="e")
        entry.focus_set()


    def effective_queue(self):
        pl = self.state.get("playlist")
        if isinstance(pl, list):
            files = [e.get("filename") for e in pl if isinstance(e, dict) and e.get("filename")]
            if files:
                return files
        return list(getattr(self, "queue", []) or self.songs)


    def _append_to_queue(self, path):
        if self.sock:
            self.cmd("loadfile", path, "append")
        else:
            self.play_collection_song(path, [path])
        self.root.after(200, self._refresh_queue_view)


    def _refresh_queue_view(self):
        if self.screen == "queue":
            self.show_queue()


    def _refresh_queue_later(self):
        if self._queue_after:
            try:
                self.root.after_cancel(self._queue_after)
            except Exception:
                pass
        self._queue_after = self.root.after(160, self._refresh_queue_view)


    def _jump_queue(self, index, items):
        if self.sock and self.state.get("playlist"):
            self.cmd("playlist-play-index", index)
            self.cmd("set_property", "pause", False)
        else:
            self.start(index, items)
        self.root.after(180, self._refresh_queue_view)


    def _remove_queue_item(self, index):
        if self.sock:
            self.cmd("playlist-remove", index)
            self.root.after(180, self._refresh_queue_view)


    def _clear_queue(self):
        if self.sock:
            self.cmd("playlist-clear")
            self.root.after(180, self._refresh_queue_view)


    def new(self):
        name = simpledialog.askstring("New playlist", "Playlist name:", parent=self.root)
        name = (name or "").strip().replace("/", "-")
        if name:
            folder = os.path.join(LIB, name)
            os.makedirs(folder, exist_ok=True)
            self.open(folder)


    def add(self):
        folder = filedialog.askdirectory(title="Choose a folder of songs", mustexist=True)
        if not folder:
            return
        if not songs_in(folder):
            messagebox.showinfo("No songs found", "That folder has no audio files. Choose another.")
        elif folder not in self.data["playlists"]:
            self.data["playlists"].append(folder)
            self.save()
            self.library()


    def remove(self, folder):
        own = os.path.dirname(folder) == LIB
        if own and messagebox.askyesno("Delete playlist", "Delete this playlist and its downloaded song files?"):
            shutil.rmtree(folder, ignore_errors=True)
        elif not own and messagebox.askyesno("Remove playlist", "Remove this playlist from Tunes? Your files are kept."):
            self.data["playlists"].remove(folder)
            self.save()
        else:
            return
        self.library()


    def add_songs(self):
        if not self.view:
            return
        files = filedialog.askopenfilenames(
            title="Choose songs", filetypes=[("Audio and video", " ".join("*" + e for e in EXTS))])
        for f in files:
            shutil.copy2(f, self.view)
        if files:
            self.open(self.view)


    def rename_playlist(self, folder):
        current = self.playlist_display_name(folder)
        new_name = simpledialog.askstring("Rename playlist", "New playlist name:", initialvalue=current, parent=self.root)
        new_name = (new_name or "").strip()
        if not new_name or new_name == current:
            return
        own = os.path.dirname(os.path.abspath(folder)) == os.path.abspath(LIB)
        if own:
            safe = re.sub(r'[\\/:*?"<>|]', "-", new_name).strip()
            if not safe:
                messagebox.showerror("Invalid name", "Choose a name with valid folder characters.")
                return
            dest = os.path.join(LIB, safe)
            if os.path.exists(dest) and os.path.abspath(dest) != os.path.abspath(folder):
                messagebox.showerror("Name already exists", f"A playlist named '{safe}' already exists.")
                return
            try:
                os.rename(folder, dest)
            except OSError as e:
                messagebox.showerror("Could not rename", str(e))
                return
            # Migrate metadata mappings so lyrics, genres, and albums remain linked.
            old_prefix = os.path.abspath(folder) + os.sep
            new_prefix = os.path.abspath(dest) + os.sep
            for map_key in ("lyrics", "track_genres"):
                src_map = self.data.get(map_key, {})
                updated = {}
                for k, v in src_map.items():
                    ak = os.path.abspath(k)
                    updated[new_prefix + ak[len(old_prefix):] if ak.startswith(old_prefix) else k] = v
                self.data[map_key] = updated
            if folder in self.data.get("albums", {}):
                self.data["albums"].pop(folder, None)
                self.data["albums"][dest] = safe
            if folder in self.data.get("playlists", []):
                self.data["playlists"] = [dest if p == folder else p for p in self.data["playlists"]]
            self.data.get("playlist_names", {}).pop(folder, None)
            self._lib_cache = (0.0, [])
            self.save()
            if self.view == folder:
                self.view = dest
                self.open(dest)
            elif self.screen == "library":
                self.library("playlists")
            elif self.screen == "home":
                self.home()
        else:
            self.data.setdefault("playlist_names", {})[folder] = new_name
            self.save()
            if self.view == folder:
                self.open(folder)
            elif self.screen == "library":
                self.library("playlists")
            elif self.screen == "home":
                self.home()


    def _folder_options(self):
        folder = self.view
        menu = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT, activebackground=ACCENT, activeforeground=ON)
        menu.add_command(label="Back to library", command=self.library)
        menu.add_command(label="Rename playlist…", command=lambda: self.rename_playlist(folder))
        menu.add_command(label="Open folder in file manager", command=lambda: self._open_folder(folder))
        if os.path.dirname(folder) == LIB:
            menu.add_command(label="Delete playlist…", command=lambda: self.remove(folder))
        else:
            menu.add_command(label="Remove from library…", command=lambda: self.remove(folder))
        menu.tk_popup(self.root.winfo_pointerx(), self.root.winfo_pointery())


    @staticmethod
    def _open_folder(folder):
        try:
            subprocess.Popen(["xdg-open", folder], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            pass


    def _filter_tracks(self, q):
        filtered = [s for s in self.songs if not q or q in track_label(s)[0].lower() or q in track_label(s)[1].lower()]
        if hasattr(self, "track_container"):
            self._render_track_rows(filtered)


    def _track_popup(self, path, event=None):
        menu = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT, activebackground=ACCENT, activeforeground=ON)
        menu.add_command(label="Play now", command=lambda: self.play_path(path))
        menu.add_command(label="Add to queue", command=lambda: self._append_to_queue(path))
        menu.add_command(label="Genre stack…", command=lambda: self.assign_genre_dialog(path))
        menu.add_command(label="Lyrics / sync", command=lambda: self.lyrics_editor(path))
        menu.add_command(label="Open containing folder", command=lambda: self._open_folder(os.path.dirname(path)))
        menu.add_separator()
        menu.add_command(label="Delete file…", command=lambda: self._delete_track(path))
        menu.tk_popup(event.x_root, event.y_root) if event else menu.tk_popup(self.root.winfo_pointerx(), self.root.winfo_pointery())


    def _delete_track(self, path):
        if messagebox.askyesno("Delete song", f"Permanently delete:\n{os.path.basename(path)}?"):
            try:
                os.remove(path)
                lrc = os.path.splitext(path)[0] + ".lrc"
                if os.path.exists(lrc):
                    os.remove(lrc)
                if self.screen == "collection" and self.collection_meta:
                    kind, key, title = self.collection_meta
                    self.open_collection(key, kind, title)
                elif self.screen == "library":
                    self.library()
                elif self.view:
                    self.open(self.view)
            except OSError as e:
                messagebox.showerror("Could not delete", str(e))


    def _play_shuffled(self):
        if self.songs:
            self.shuffle = True
            self.data["shuffle"] = True
            self.paint_toggles()
            self.save()
            self.start(random.randrange(len(self.songs)))


    def _hydrate_import_ui(self):
        st = self.import_state
        if hasattr(self, "import_bar") and self.import_bar.winfo_exists():
            self.import_bar.set(st.get("progress", 0.0))
        if hasattr(self, "import_status") and self.import_status.winfo_exists():
            self.import_status.config(text=st.get("status", "Ready"))
        box = getattr(self, "import_log", None)
        if box and box.winfo_exists():
            box.config(state="normal")
            box.delete("1.0", "end")
            if st.get("logs"):
                box.insert("end", "\n".join(st["logs"]) + "\n")
                box.see("end")
            box.config(state="disabled")


    def _set_import_progress(self, frac, status=None):
        frac = max(0.0, min(1.0, float(frac)))
        self.import_state["progress"] = frac
        if status is not None:
            self.import_state["status"] = status
        bar = getattr(self, "import_bar", None)
        if bar is not None:
            try:
                if bar.winfo_exists():
                    bar.set(frac)
            except tk.TclError:
                pass
        lbl = getattr(self, "import_status", None)
        if status is not None and lbl is not None:
            try:
                if lbl.winfo_exists():
                    lbl.config(text=status)
            except tk.TclError:
                pass
        self._update_import_nav_badge()


    def _update_import_nav_badge(self):
        btn = self.nav.get("import")
        if not btn:
            return
        try:
            if btn.winfo_exists():
                if self.import_jobs:
                    pct = round(self.import_state.get("progress", 0.0) * 100)
                    btn.config(text=f"⇩   Import ({pct}%)")
                else:
                    btn.config(text="⇩   Import music")
        except tk.TclError:
            pass


    def _reset_import_progress(self):
        self._import_reset_after = None
        if self.import_jobs:
            return
        self.import_state["active"] = False
        self._set_import_progress(0.0, "Ready")


    def _ilog(self, line):
        clean = line.rstrip()
        if clean:
            self.import_state["logs"].append(clean)
            if len(self.import_state["logs"]) > 400:
                del self.import_state["logs"][:100]
        box = getattr(self, "import_log", None)
        if not box or not box.winfo_exists():
            return
        box.config(state="normal")
        box.insert("end", clean + "\n")
        if int(box.index("end-1c").split(".")[0]) > 400:
            box.delete("1.0", "100.0")
        box.see("end")
        box.config(state="disabled")


    def start_import(self, kind):
        if self.screen != "import":
            self.import_page()
        entry = {"spotify": self.sp_entry, "album": self.album_entry}.get(kind, self.yt_entry)
        link = entry.get().strip()
        if entry.cget("fg") == DIM or not link.startswith("http"):
            self._ilog("Paste a link beginning with https://")
            return
        if kind == "spotify" and "spotify.com" not in link:
            self._ilog("Paste a Spotify link in the Spotify card, or use YouTube / Album above.")
            return
        if link in self.import_jobs:
            self._ilog("That link is already downloading.")
            return
        self.import_jobs.add(link)
        self.import_meta[link] = kind
        try:
            self.import_before[link] = {os.path.join(LIB, n) for n in os.listdir(LIB) if os.path.isdir(os.path.join(LIB, n))}
        except OSError:
            self.import_before[link] = set()
        if self._import_reset_after:
            try:
                self.root.after_cancel(self._import_reset_after)
            except Exception:
                pass
            self._import_reset_after = None
        self.import_state["active"] = True
        self._set_import_progress(0.0, "Importing…")
        threading.Thread(target=self._prepare_and_run_import, args=(kind, link), daemon=True).start()


    def _spotify_oembed_title(self, link, fallback="Music"):
        try:
            u = "https://open.spotify.com/oembed?url=" + urllib.parse.quote(link, safe="")
            req = urllib.request.Request(u, headers={"User-Agent": "TunesEnhanced/1.0"})
            with urllib.request.urlopen(req, timeout=8) as r:
                title = json.loads(r.read().decode("utf-8")).get("title")
            if title:
                return re.sub(r"[\\/:*?\"<>|]", "-", title).strip() or fallback
        except Exception:
            pass
        return fallback


    def _pre_register_folder(self, folder, title, is_album=False):
        self._lib_cache = (0.0, [])
        if is_album:
            self.data["albums"][folder] = title
            self.save()


    def _prepare_and_run_import(self, kind, link):
        spotify_url = "spotify.com" in link
        spotify_spotdl = spotify_url and kind in ("spotify", "album") and bool(shutil.which("spotdl"))
        needed = ("ffmpeg",) if spotify_spotdl else ("yt-dlp", "ffmpeg")
        missing = [t for t in needed if not shutil.which(t)]
        if missing:
            msg = "Missing required tools: " + ", ".join(missing) + ". Open Guide for install commands."
            self.root.after(0, self._import_finished, link, False, msg)
            return

        if spotify_url:
            if spotify_spotdl:
                fallback = "Album" if kind == "album" else "Spotify playlist"
                title = self._spotify_oembed_title(link, fallback)
                folder = os.path.join(LIB, title)
                os.makedirs(folder, exist_ok=True)
                out_tpl = os.path.join(folder, "{artists} - {title}.{output-ext}")
                cmd = ["spotdl", "download", link, "--format", "mp3", "--output", out_tpl]
                self.root.after(0, self._pre_register_folder, folder, title, kind == "album")
                self.root.after(0, self._ilog, "Downloading matched MP3s with spotdl…")
                self.root.after(0, self._spawn_import, link, cmd, kind)
                return
            m = re.search(r"(?:playlist|album|track)/([A-Za-z0-9]+)", link)
            if not m:
                self.root.after(0, self._import_finished, link, False, "Could not find a Spotify ID in that link.")
                return
            sp_type, sp_id = m.group(0).split("/")[0], m.group(1)
            try:
                tracks, title = self._spotify_public_tracks(sp_type, sp_id)
            except Exception as e:
                self.root.after(0, self._import_finished, link, False,
                                f"Could not read Spotify track metadata ({e}). Install spotdl and retry.")
                return
            if not tracks:
                self.root.after(0, self._import_finished, link, False, "Spotify returned no public tracks. Try spotdl.")
                return
            safe_title = re.sub(r"[\\/:*?\"<>|]", "-", title).strip() or "Spotify Import"
            dest = os.path.join(LIB, safe_title)
            os.makedirs(dest, exist_ok=True)
            self.root.after(0, self._pre_register_folder, dest, safe_title, kind == "album")
            self.root.after(0, self._ilog, f"Matching {len(tracks)} tracks and converting to MP3…")
            urls = [f"ytsearch1:{artist} - {track} audio" for track, artist in tracks]
            cmd = ["yt-dlp", "--yes-playlist", "-x", "--audio-format", "mp3", "--audio-quality", "0",
                   "--embed-metadata", "--embed-thumbnail", "--convert-thumbnails", "jpg", "--no-overwrites",
                   "--ignore-errors", "--newline", "-o",
                   os.path.join(dest, "%(autonumber)03d - %(title)s.%(ext)s")] + urls
            if not shutil.which("deno"):
                self.root.after(0, self._ilog, "Warning: deno is not on PATH; YouTube matching may fail.")
            self.root.after(0, self._spawn_import, link, cmd, kind)
        else:
            if not shutil.which("deno"):
                self.root.after(0, self._ilog, "Warning: deno is not on PATH; YouTube downloads may fail.")
            folder_part = "%(playlist_title|Album)s" if kind == "album" else "%(playlist_title|Singles)s"
            name_part = "%(playlist_index|0)02d - %(title)s.%(ext)s" if kind == "album" else "%(playlist_index|0)03d - %(title)s.%(ext)s"
            cmd = ["yt-dlp", "--yes-playlist", "-x", "--audio-format", "mp3", "--audio-quality", "0",
                   "--embed-metadata", "--embed-thumbnail", "--convert-thumbnails", "jpg", "--no-overwrites",
                   "--ignore-errors", "--newline", "-o", os.path.join(LIB, folder_part, name_part), link]
            self.root.after(0, self._spawn_import, link, cmd, kind)


    def _register_finished_album(self, link):
        self.data["albums"] = self.data.get("albums", {})
        try:
            now_dirs = {os.path.join(LIB, n) for n in os.listdir(LIB) if os.path.isdir(os.path.join(LIB, n))}
        except OSError:
            now_dirs = set()
        new_dirs = now_dirs - self.import_before.get(link, set())
        targets = sorted(new_dirs)
        if not targets:
            # Existing album folder refreshed: pick the folder most recently modified by its downloads.
            dirs = [d for d in now_dirs if not os.path.basename(d).lower() in ("albums",)]
            dirs.sort(key=lambda d: os.path.getmtime(d) if os.path.exists(d) else 0, reverse=True)
            targets = dirs[:1]
        for folder in targets:
            self.data["albums"][folder] = os.path.basename(folder)
        if targets:
            self.save()
        if self.screen == "library" and self.library_tab == "albums":
            self.library("albums")


    def _spotify_public_tracks(self, sp_type, sp_id):
        """Read public open.spotify.com embed bootstrap JSON without credentials."""
        url = f"https://open.spotify.com/embed/{sp_type}/{sp_id}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) TunesEnhanced/1.0",
                                                   "Accept-Language": "en-US,en;q=0.8"})
        with urllib.request.urlopen(req, timeout=20) as r:
            html = r.read().decode("utf-8", "replace")
        raw_json = None
        m = re.search(r'<script[^>]*id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
        if m:
            raw_json = m.group(1)
        else:
            # Newer embeds stream JSON in script tags; pull the object containing trackList.
            for sm in re.finditer(r'<script[^>]*>(.*?)</script>', html, re.S):
                body = sm.group(1)
                if "trackList" in body and "{" in body:
                    start = body.find("{")
                    try:
                        obj, _ = json.JSONDecoder().raw_decode(body[start:])
                        raw_json = json.dumps(obj)
                        break
                    except ValueError:
                        pass
        if not raw_json:
            raise ValueError("public embed metadata unavailable")
        root_obj = json.loads(raw_json)
        tracks, title = [], "Spotify Import"

        def walk(node):
            nonlocal title
            if isinstance(node, dict):
                if node.get("title") and isinstance(node.get("title"), str) and "trackList" not in node:
                    # Entity title if present.
                    pass
                if isinstance(node.get("trackList"), list) and node.get("name"):
                    title = node.get("name") or title
                for key in ("trackList", "tracks"):
                    val = node.get(key)
                    if isinstance(val, list) and val and isinstance(val[0], dict):
                        for item in val[:500]:
                            tr = item.get("track", item)
                            t = tr.get("title") or tr.get("name")
                            artists = tr.get("artists") or []
                            if isinstance(artists, list):
                                names = [a.get("name", "") if isinstance(a, dict) else str(a) for a in artists]
                            else:
                                names = [str(tr.get("artist", ""))]
                            artist = ", ".join(n for n in names if n) or str(tr.get("subtitle") or tr.get("artist") or "")
                            if t and (t, artist) not in tracks:
                                tracks.append((t, artist))
                for v in node.values():
                    walk(v)
            elif isinstance(node, list):
                for v in node:
                    walk(v)
        walk(root_obj)
        # Playlist title fallback from JSON name fields near entity.
        if title == "Spotify Import":
            tm = re.search(r'"name"\s*:\s*"([^"]{2,80})"', raw_json)
            if tm:
                title = tm.group(1)
        return tracks, title


    def _spawn_import(self, link, cmd, kind):
        if self.screen != "import" or not hasattr(self, "import_log"):
            # Job continues safely even if user changed tab; use headless output reader.
            pass
        self._ilog("$ " + " ".join(cmd[:8]) + (" …" if len(cmd) > 8 else ""))
        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
        except OSError as e:
            self._import_finished(link, False, f"Could not start downloader: {e}")
            return
        expected = sum(1 for part in cmd if str(part).startswith("ytsearch1:")) or 0
        st = {"proc": proc, "buf": b"", "t0": time.time(), "n": 0, "m": expected, "done_lines": 0}
        self.data.setdefault("_active_procs", {})
        self.import_procs = getattr(self, "import_procs", {})
        self.import_procs[link] = st

        def read(f, _mask):
            try:
                data = os.read(f.fileno(), 4096)
            except OSError:
                data = b""
            if data:
                *lines, st["buf"] = (st["buf"] + data).split(b"\n")
                for raw in lines:
                    line = raw.decode("utf-8", "replace").strip()
                    if not line:
                        continue
                    if "%" not in line or "100%" in line or "[spotdl]" in line.lower() or "Downloaded" in line:
                        self._ilog(line[:260])
                    m = re.search(r"Downloading item (\d+) of (\d+)", line)
                    if m:
                        st["n"], st["m"] = int(m[1]), int(m[2])
                    if line.startswith("[download] Destination:"):
                        st["done_lines"] += 1
                        st["n"] = max(st["n"], st["done_lines"])
                    m2 = re.search(r"\[download\]\s+([\d.]+)%", line)
                    if m2:
                        total = st["m"] or max(1, len(cmd) - 15)
                        frac = ((max(1, st["n"] or 1) - 1) + float(m2[1]) / 100) / max(1, total)
                        pct = round(max(0.0, min(1.0, frac)) * 100)
                        self._set_import_progress(frac, f"Importing… {pct}%")
                return
            try:
                self.root.deletefilehandler(f)
            except Exception:
                pass
            code = proc.wait()
            self.import_procs.pop(link, None)
            self._import_finished(link, code == 0, f"Finished with code {code} in {self.clock(time.time() - st['t0'])}.")

        self.root.createfilehandler(proc.stdout, tk.READABLE, read)


    def _import_finished(self, link, ok, message):
        self.import_jobs.discard(link)
        kind = self.import_meta.pop(link, None)
        self._lib_cache = (0.0, [])
        if ok and kind == "album":
            self._register_finished_album(link)
        self._ilog(("✓ " if ok else "✕ ") + message)
        if not self.import_jobs:
            status_msg = "Import complete — playlist is ready" if ok else message
            self._set_import_progress(1.0 if ok else 0.0, status_msg)
            self._import_reset_after = self.root.after(3000, self._reset_import_progress)


    def cancel_imports(self):
        import signal
        for link, st in list(getattr(self, "import_procs", {}).items()):
            try:
                os.killpg(os.getpgid(st["proc"].pid), signal.SIGTERM)
            except Exception:
                try:
                    st["proc"].terminate()
                except Exception:
                    pass
        self._ilog("Stop requested for active downloads.")


    def load_lyrics(self, path):
        if not path:
            return ""
        lrc = os.path.splitext(path)[0] + ".lrc"
        if os.path.isfile(lrc):
            try:
                with open(lrc, encoding="utf-8") as f:
                    return f.read()
            except OSError:
                pass
        return (self.data.get("lyrics") or {}).get(path, "")


    def save_lyrics(self, path, text):
        self.data.setdefault("lyrics", {})[path] = text
        parsed = parse_lyrics(text)
        if parsed and parsed[0][0] is not None:
            lrc = os.path.splitext(path)[0] + ".lrc"
            try:
                with open(lrc, "w", encoding="utf-8") as f:
                    f.write(text.strip() + "\n")
            except OSError:
                pass  # The config backup still keeps the lyrics.
        self.save()
        self.lyric_track = None  # Force lyric pane reload.


    def _pick_lyrics_song(self):
        all_songs = []
        for f in self.playlists():
            all_songs.extend(songs_in(f))
        if not all_songs:
            messagebox.showinfo("Library is empty", "Download or add a playlist first.")
            return
        win = tk.Toplevel(self.root, bg=BG)
        win.title("Choose a song's lyrics")
        win.geometry("560x560")
        box = tk.Listbox(win, bg=PANEL, fg=TEXT, selectbackground=ACCENT, selectforeground=ON,
                         relief="flat", font=(FONT, 10), highlightthickness=0)
        box.pack(fill="both", expand=True, padx=14, pady=14)
        names = [track_label(s)[0] + "  —  " + track_label(s)[1] for s in all_songs]
        box.insert("end", *names)
        def choose(_=None):
            sel = box.curselection()
            if sel:
                chosen = all_songs[sel[0]]
                win.destroy()
                # Display lyrics for a chosen library song even if it is not currently playing.
                self.preview_lyrics_path = chosen
                if self.screen != "lyrics":
                    self.show_lyrics()
                self.lyric_track = None
                self._load_lyric_view(force_path=chosen)
        box.bind("<Double-Button-1>", choose)
        GlassButton(win, "Show lyrics", choose, 10, bg=ACCENT).pack(pady=(0, 12))


    def _lyric_path(self):
        return getattr(self, "preview_lyrics_path", None) or self.state.get("path")


    def _load_lyric_view(self, force_path=None):
        path = force_path or self._lyric_path()
        if not hasattr(self, "lyric_text") or not self.lyric_text.winfo_exists():
            return
        self.lyric_track = (path, self.load_lyrics(path))
        text = self.lyric_track[1]
        self.current_lyrics = parse_lyrics(text)
        self.lyric_text.delete("1.0", "end")
        self.lyric_text.tag_remove("active", "1.0", "end")
        self.lyric_line_tags = []
        if not text.strip():
            self.lyric_text.insert("end", "No lyrics yet.")
            self.lyric_text.config(fg=DIM)
            return
        self.lyric_text.config(fg=TEXT)
        for i, (stamp, line) in enumerate(self.current_lyrics):
            tag = f"line_{i}"
            self.lyric_text.tag_configure(tag, foreground=DIM if stamp is not None else TEXT)
            start = self.lyric_text.index("end-1c")
            self.lyric_text.insert("end", line + "\n", tag)
            if stamp is not None:
                self.lyric_text.tag_bind(tag, "<Button-1>", lambda e, t=stamp: self._seek_to_lyric(t))
            self.lyric_line_tags.append(tag)
        self.lyric_active = -1


    def _seek_to_lyric(self, stamp):
        # Only seek the running song when we are displaying its lyrics.
        if self._lyric_path() == self.state.get("path"):
            self.cmd("seek", stamp, "absolute")
            self.cmd("set_property", "pause", False)


    def _update_lyrics(self):
        if self.screen != "lyrics" or not hasattr(self, "lyric_text") or not self.lyric_text.winfo_exists():
            return
        path = self._lyric_path()
        key = (path, self.load_lyrics(path))
        if key != getattr(self, "lyric_track", None):
            self.lyric_title.config(text=track_label(path)[0] if path else "No song selected")
            self.lyric_sub.config(text=track_label(path)[1] if path else "Select a track")
            self._load_lyric_view()
        if path != self.state.get("path"):
            return
        pos = float(self.state.get("time-pos") or 0)
        active = -1
        for i, (stamp, _) in enumerate(self.current_lyrics):
            if stamp is not None and stamp <= pos + 0.08:
                active = i
        if active != self.lyric_active:
            self.lyric_active = active
            self.lyric_text.tag_remove("active", "1.0", "end")
            for i, tag in enumerate(getattr(self, "lyric_line_tags", [])):
                fg = (ACCENT if i == active else (TEXT if i < active else DIM)) if self.current_lyrics[i][0] is not None else TEXT
                self.lyric_text.tag_configure(tag, foreground=fg)
            if active >= 0:
                self.lyric_text.tag_add("active", f"{active + 1}.0", f"{active + 1}.end")
                self.lyric_text.see(f"{active + 1}.0")


    def nbar(self):
        return int(self.data.get("vis_bars", 32))


    def set_vis_bars(self, n):
        n = max(8, min(64, int(n)))
        self.data["vis_bars"] = n
        self.analyzer.set_bars(n)          # same worker, same analyzer, zero new processes
        for attr in ("_np_vis", "_lyr_vis"):
            canvas = getattr(self, attr, None)
            if canvas is not None:
                try:
                    if canvas.winfo_exists():
                        canvas.nbars = n
                except tk.TclError:
                    pass
        self.save()
        if self.screen == "now":
            self.now_playing()             # rebuilds canvas only; audio analysis continues


    def toggle_visualizer(self):
        self.data["visualizer"] = not bool(self.data.get("visualizer", True))
        enabled = self.data["visualizer"]
        for attr in ("mini_vis", "_np_vis", "_lyr_vis"):
            canvas = getattr(self, attr, None)
            if canvas is not None:
                try:
                    if canvas.winfo_exists():
                        canvas.enabled = enabled
                        if not enabled:
                            canvas.draw()
                except tk.TclError:
                    pass
        if enabled and self.state.get("path"):
            self.analyzer.start(self.state["path"], float(self.state.get("time-pos") or 0))
        elif not enabled:
            self.analyzer.close()          # immediately signals and terminates ffmpeg, never waits
        self.save()


    def _update_np_lyrics(self):
        if self.screen != "now" or not hasattr(self, "np_lyric_labels"):
            return
        if not self.np_lyric_labels or not self.np_lyric_labels[0].winfo_exists():
            return
        path = self.state.get("path")
        raw = self.load_lyrics(path)
        lines = parse_lyrics(raw)
        pos = float(self.state.get("time-pos") or 0)
        active = -1
        for i, (st, _) in enumerate(lines):
            if st is not None and st <= pos + .08:
                active = i
        for j, lbl in enumerate(self.np_lyric_labels):
            idx = (active if active >= 0 else 0) + j - 2
            if 0 <= idx < len(lines):
                lbl.config(text=lines[idx][1][:90], fg=ACCENT if idx == active else DIM,
                           font=(FONT, 12 if idx == active else 10, "bold" if idx == active else "normal"))
            elif not lines and j == 2:
                lbl.config(text="No lyrics yet — click Edit to add some.", fg=DIM, font=(FONT, 10))
            else:
                lbl.config(text="")


    def _set_tile(self, mode):
        self.data["tile"] = mode
        self.save()
        self.settings()


    def restyle(self):
        screen, view = self.screen, self.view
        apply_theme(self.data)
        self.build()
        self._update_import_nav_badge()
        dispatch = {"home": self.home, "library": self.library, "import": self.import_page,
                    "lyrics": self.show_lyrics, "now": self.now_playing, "queue": self.show_queue,
                    "settings": self.settings, "usage": self.usage}
        if screen == "playlist" and view:
            self.open(view)
        elif screen == "collection" and self.collection_meta:
            kind, key, title = self.collection_meta
            self.open_collection(key, kind, title)
        else:
            dispatch.get(screen, self.home)()
        if self.state:
            for k in ("pause", "duration", "metadata", "path"):
                if k in self.state:
                    self.update(k, self.state[k])


    def install(self, name):
        user_cmds = {
            "yt-dlp": "mkdir -p ~/.local/bin && curl -fL https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_linux -o ~/.local/bin/yt-dlp && chmod +x ~/.local/bin/yt-dlp",
            "deno": "curl -fsSL https://deno.land/install.sh | sh -s -- -y",
            "spotdl": ("python3 -m pip install --user --break-system-packages spotdl || "
                       "(command -v pipx >/dev/null && pipx install spotdl) || pipx install spotdl"),
        }
        pw = None
        if name in user_cmds:
            cmd = user_cmds[name]
        else:
            pm = next((p for p in ("pacman", "dnf", "apt") if shutil.which(p)), None)
            if not pm:
                return messagebox.showinfo("Install", f"Install {name} with your package manager.")
            inner = {"pacman": "pacman -S --noconfirm --needed ", "dnf": "dnf install -y ", "apt": "apt install -y "}[pm] + name
            if pm == "dnf" and name == "ffmpeg":
                inner += " || dnf install -y ffmpeg-free"
            pw = simpledialog.askstring("Administrator password", f"Enter your sudo password to install {name}:",
                                        show="*", parent=self.root)
            if pw is None:
                return
            import shlex
            cmd = f"sudo -S -p '' sh -c {shlex.quote(inner)}"
        win = tk.Toplevel(self.root, bg=BG, padx=14, pady=12)
        win.title(f"Installing {name}")
        win.geometry("680x380")
        win.transient(self.root)
        tk.Label(win, text=f"Installing {name}", font=(FONT, 14, "bold"), bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 8))
        box = tk.Text(win, font=("monospace", 9), bg=PANEL, fg=DIM, relief="flat", wrap="word",
                      highlightthickness=1, highlightbackground=BORDER, padx=10, pady=8)
        box.pack(fill="both", expand=True)
        try:
            proc = subprocess.Popen(["sh", "-c", cmd], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT)
        except OSError as e:
            box.insert("end", str(e))
            return
        if pw is not None:
            proc.stdin.write(pw.encode() + b"\n")
        proc.stdin.close()

        def read(f, _mask):
            try:
                data = os.read(f.fileno(), 4096)
            except OSError:
                data = b""
            if data:
                try:
                    box.insert("end", data.decode("utf-8", "replace"))
                    box.see("end")
                except tk.TclError:
                    pass
                return
            try:
                self.root.deletefilehandler(f)
            except Exception:
                pass
            box.insert("end", f"\nFinished with code {proc.wait()}.\nRestart TunesEnhanced if a new binary is not yet detected.\n")
            if self.screen == "settings" and win.winfo_exists():
                win.after(1500, self.settings)
        self.root.createfilehandler(proc.stdout, tk.READABLE, read)


    def start(self, index, queue=None):
        self.stop()
        self.queue = list(queue if queue is not None else self.songs)
        if not self.queue or index < 0 or index >= len(self.queue) or not shutil.which("mpv"):
            if not shutil.which("mpv"):
                messagebox.showerror("mpv not found", "Install mpv, then try again. See Settings or Guide.")
            return
        self.root.update_idletasks()
        args = ["mpv", "--no-terminal", "--audio-display=no",
                f"--input-ipc-server={self.ipc}", f"--volume={self.data['volume']}",
                "--loop-playlist=inf", f"--loop-file={'inf' if self.loop else 'no'}",
                "--cache=no", "--demuxer-max-bytes=8MiB", "--demuxer-max-back-bytes=1MiB",
                f"--playlist-start={index}"]
        if self.vid.winfo_ismapped():
            args += ["--vo=gpu", "--gpu-context=x11egl", "--hwdec=auto-safe", f"--wid={self.vid.winfo_id()}"]
        else:
            args += ["--no-video"]
        args += ["--", *self.queue]
        try:
            self.proc = subprocess.Popen(args)
        except FileNotFoundError:
            messagebox.showerror("mpv not found", "Install mpv, then try again.")
            return
        self.connect(self.proc, self.shuffle)


    def connect(self, proc, shuffle, tries=100):
        if proc is not self.proc or proc.poll() is not None:
            return
        s = socket.socket(socket.AF_UNIX)
        try:
            s.connect(self.ipc)
        except OSError:
            s.close()
            if tries:
                self.root.after(50, self.connect, proc, shuffle, tries - 1)
            return
        self.sock = s
        self.root.createfilehandler(s, tk.READABLE, self.read)
        for i, prop in enumerate(("path", "metadata", "pause", "duration", "playlist"), 1):
            self.cmd("observe_property", i, prop)
        if shuffle:
            self.cmd("playlist-shuffle")


    def cmd(self, *args):
        if self.sock:
            try:
                msg = {"command": args, "request_id": 9 if args[-1] == "time-pos" else 0}
                self.sock.sendall((json.dumps(msg) + "\n").encode())
            except OSError:
                self.stop()


    def read(self, *_):
        try:
            chunk = self.sock.recv(65536)
        except OSError:
            chunk = b""
        if not chunk:
            return self.stop()
        *lines, self.buf = (self.buf + chunk).split(b"\n")
        for line in lines:
            try:
                msg = json.loads(line.decode("utf-8", "replace"))
            except ValueError:
                continue
            if msg.get("event") == "property-change":
                self.update(msg.get("name"), msg.get("data"))
            elif msg.get("request_id") == 9 and msg.get("error") == "success" and msg.get("data") is not None:
                pos = msg["data"]
                self.state["time-pos"] = pos
                dur = self.state.get("duration") or 0
                self.now.config(text=self.clock(pos))
                self.seek.set(pos / dur if dur else 0)


    def update(self, name, value):
        if value is None and name == "pause":
            return
        self.state[name] = value
        if name == "pause":
            self.play_btn.config(text="▶" if value else "❚❚")
        elif name == "duration":
            self.total.config(text=self.clock(value or 0))
        elif name == "playlist":
            self._refresh_queue_later()
        elif name in ("path", "metadata"):
            path = self.state.get("path")
            if not path:
                return
            tags = {k.lower(): v for k, v in (self.state.get("metadata") or {}).items()}
            title = tags.get("title") or track_label(path)[0]
            subtitle = "  ·  ".join(tags[k] for k in ("artist", "album") if tags.get(k)) or track_label(path)[1]
            self.title.config(text=title[:48])
            self.sub.config(text=subtitle[:70])
            self.root.title(f"{title} — TunesEnhanced")
            if name == "path":
                self.cover_image = None
                self.art.set_track(path, None)
                self.request_cover(path, 50, lambda img, p=path: self._set_cover_label(self.art, img, p, True))
                if self.data.get("visualizer", True):
                    self.analyzer.start(path, float(self.state.get("time-pos") or 0))
                self.lyric_track = None
                self.preview_lyrics_path = None
                self._refresh_queue_later()
                self.highlight()
                self._refresh_now_art()
            else:
                if hasattr(self, "np_title") and self.np_title.winfo_exists():
                    self.np_title.config(text=title)
                    self.np_sub.config(text=subtitle)


    def stop(self):
        self.analyzer.close()
        if self.sock:
            try:
                self.root.deletefilehandler(self.sock)
            except Exception:
                pass
            try:
                self.sock.close()
            except OSError:
                pass
        if self.proc:
            proc = self.proc
            try:
                proc.terminate()
                # Never block Tk waiting for mpv to exit.
                threading.Thread(target=self._reap_process, args=(proc,), daemon=True).start()
            except OSError:
                pass
        self.sock = self.proc = None
        self.state, self.buf = {}, b""
        if os.path.exists(self.ipc):
            try:
                os.remove(self.ipc)
            except OSError:
                pass
        if hasattr(self, "play_btn"):
            self.play_btn.config(text="▶")


    @staticmethod
    def _reap_process(proc):
        try:
            proc.wait(timeout=1.0)
        except subprocess.TimeoutExpired:
            try:
                proc.kill()
            except OSError:
                pass


    def play_all(self):
        if self.songs:
            self.start(random.randrange(len(self.songs)) if self.shuffle else 0)


    def play_library(self):
        queue = self.library_songs(force=True)
        if not queue:
            messagebox.showinfo("Library is empty", "Import a playlist or add a folder first.")
            return
        self.view, self.songs = os.path.dirname(queue[0]), queue
        self.start(random.randrange(len(queue)) if self.shuffle else 0, queue)


    def play_path(self, path):
        if path in self.songs:
            self.start(self.songs.index(path))
            return
        folder_songs = songs_in(os.path.dirname(path))
        self.view, self.songs = os.path.dirname(path), folder_songs
        self.start(folder_songs.index(path), folder_songs)


    def pick(self, _=None):
        if self.listbox:
            sel = self.listbox.curselection()
            if sel:
                self.start(sel[0])


    def toggle(self):
        if self.sock:
            self.cmd("cycle", "pause")
        elif self.view:
            self.play_all()
        elif self.songs:
            self.play_all()


    def toggle_shuffle(self):
        self.shuffle = self.data["shuffle"] = not self.shuffle
        self.cmd("playlist-shuffle" if self.shuffle else "playlist-unshuffle")
        self.paint_toggles()
        self.save()


    def toggle_loop(self):
        self.loop = not self.loop
        self.cmd("set_property", "loop-file", "inf" if self.loop else "no")
        self.paint_toggles()


    def paint_toggles(self):
        for b, on in ((getattr(self, "shuf_btn", None), self.shuffle),
                      (getattr(self, "loop_btn", None), self.loop)):
            if b:
                b.config(fg=ACCENT if on else DIM)


    def set_volume(self, v):
        self.data["volume"] = round(v * 100)
        self.cmd("set_property", "volume", self.data["volume"])
        self.save()


    @staticmethod
    def clock(s):
        m, s = divmod(int(max(0, s or 0)), 60)
        return f"{m}:{s:02d}"


    def tick(self):
        if self._closed:
            return
        self._drain_covers()
        if self.proc and self.proc.poll() is not None:
            self.stop()
        elif self.proc and self.root.state() != "iconic":
            if not self.state.get("pause") or self.screen == "lyrics":
                self.cmd("get_property", "time-pos")
        if self.screen == "lyrics":
            self._update_lyrics()
        if self.screen == "now":
            self._update_np_lyrics()
        if self.data.get("visualizer", True) and self.root.state() != "iconic":
            for attr in ("mini_vis", "_np_vis", "_lyr_vis"):
                canvas = getattr(self, attr, None)
                if canvas is not None:
                    try:
                        if canvas.winfo_exists() and canvas.winfo_ismapped():
                            canvas.draw()
                    except tk.TclError:
                        pass
        self.root.after(80, self.tick)


    def save(self):
        try:
            os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
            clean = {k: v for k, v in self.data.items() if not k.startswith("_")}
            tmp = CONFIG + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(clean, f, indent=2)
            os.replace(tmp, CONFIG)
        except (OSError, TypeError, ValueError):
            # Atomic replacement prevents a failed write from truncating a good config.
            pass


    def quit(self):
        self._closed = True
        self.cancel_imports()
        self.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)
        self.root.destroy()


if __name__ == "__main__":
    if sys.platform == "win32":
        sys.exit("TunesEnhanced needs Linux (or another Unix system with mpv IPC).")
    app = tk.Tk(className="TunesEnhanced")
    Player(app)
    app.mainloop()
