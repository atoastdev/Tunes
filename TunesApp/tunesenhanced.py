#!/usr/bin/env python3
"""Tunes: a tiny GUI for mpv. Needs mpv, Tk; ffmpeg for cover art."""
import json, os, random, re, shutil, socket, subprocess, sys, tempfile, time
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

CONFIG = os.path.expanduser("~/.config/tunes/library.json")
VIDEO = (".mp4", ".mkv", ".webm", ".mov")
EXTS = (".mp3", ".ogg", ".oga", ".opus", ".wav", ".flac", ".m4a", ".aac", ".wma", ".aiff") + VIDEO
LIB = os.path.expanduser("~/Music/SimpleTunes")
USAGE = """WHAT EACH FEATURE NEEDS
  Playing music and video    mpv
  Cover art, MP3 conversion  ffmpeg
  YouTube Music import       yt-dlp + ffmpeg + deno
  Running the .py file       Python 3 with Tk (the binary already has it)

ARCH / CACHYOS
  sudo pacman -S mpv ffmpeg tk deno pipx
  pipx install "yt-dlp[default]"

FEDORA / ULTRAMARINE / NOBARA
  sudo dnf install mpv python3-tkinter pipx
  pipx install "yt-dlp[default]"
  Fedora's ffmpeg-free can't make MP3s or play most mp4 video. Enable RPM Fusion, then:
  sudo dnf swap ffmpeg-free ffmpeg --allowerasing
  (Nobara already ships the full ffmpeg.)
  If deno isn't in your repos:  curl -fsSL https://deno.land/install.sh | sh

DEBIAN / UBUNTU
  sudo apt install mpv ffmpeg python3-tk pipx
  pipx install "yt-dlp[default]"
  curl -fsSL https://deno.land/install.sh | sh

WHY DENO
  YouTube now needs a JavaScript runtime for downloads. yt-dlp uses deno by default,
  and the "[default]" part installs the helper script it needs.
  After installing, run: pipx ensurepath

IF YOUTUBE DOWNLOADS FAIL
  YouTube changes often. Update yt-dlp first:  pipx upgrade yt-dlp
  Then check:  deno --version

WHERE THINGS LIVE
  Playlists and downloads  ~/Music/SimpleTunes/<playlist name>/
  Settings                 ~/.config/tunes/library.json

TIPS
  Each folder in ~/Music/SimpleTunes is a playlist. Right-click a tile to delete it.
  Playlists with .mp4, .mkv, .webm or .mov files show a video pane (needs X11 or XWayland).
  Space pauses, left and right arrows skip 5 seconds.
"""
os.environ["PATH"] += ":" + ":".join(os.path.expanduser(d) for d in ("~/.local/bin", "~/.deno/bin"))
VERSION = "v1 alpha"
THEMES = {"Dark": dict(BG="#0e1116", SIDE="#0a0c10", PANEL="#171b22", HOVER="#242b36", TEXT="#eef2f7", DIM="#8b97a6"),
          "Light": dict(BG="#f5f6f8", SIDE="#e9ecf1", PANEL="#ffffff", HOVER="#dde2ea", TEXT="#161a20", DIM="#66727f")}
ACCENTS = {"Teal": "#2fc4a8", "Blue": "#4c8dff", "Violet": "#9072f5", "Rose": "#ef5f8f", "Amber": "#f2a63a"}


def apply_theme(d):
    g = globals()
    g.update(THEMES.get(d.get("theme"), THEMES["Dark"]))
    g["ACCENT"] = ACCENTS.get(d.get("accent"), ACCENTS["Teal"])
    r, gr, b = (int(g["ACCENT"][i:i + 2], 16) for i in (1, 3, 5))
    g["ON"] = "#0b1014" if 0.299 * r + 0.587 * gr + 0.114 * b > 140 else "#ffffff"


apply_theme({})
FONT = "Inter"  # Tk falls back to the system font if missing


def songs_in(folder):
    found = []
    for root, dirs, files in os.walk(folder):
        dirs.sort(key=str.lower)
        found += [os.path.join(root, f) for f in sorted(files, key=str.lower)
                  if f.lower().endswith(EXTS)]
    return found


def cover(path, size):
    """Embedded art, else cover/folder image, scaled by ffmpeg. None if absent."""
    if not path or not shutil.which("ffmpeg"):
        return None
    folder = os.path.dirname(path)
    images = [os.path.join(folder, n + e) for n in ("cover", "folder", "Cover", "Folder")
              for e in (".jpg", ".png")]
    for src in [path] + [i for i in images if os.path.isfile(i)]:
        try:
            out = subprocess.run(
                ["ffmpeg", "-v", "quiet", "-i", src, "-an", "-frames:v", "1", "-vf",
                 f"scale={size}:{size}:force_original_aspect_ratio=increase,crop={size}:{size}",
                 "-f", "image2pipe", "-vcodec", "png", "-"],
                capture_output=True, timeout=3).stdout
            if out:
                return tk.PhotoImage(data=out)
        except (subprocess.TimeoutExpired, tk.TclError):
            pass
    return None


def rr(c, x1, y1, x2, y2, r, **kw):
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2, x2 - r, y2,
           x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return c.create_polygon(pts, smooth=True, **kw)


class Btn(tk.Canvas):
    def __init__(self, parent, text, command, size=13, bg=None, w=0, anchor="center", **_):
        super().__init__(parent, bd=0, highlightthickness=0, bg=parent["bg"], cursor="hand2")
        self._t, self._cmd, self._st, self._hot = text, command, "normal", False
        self._fill = bg or PANEL
        self._fg = ON if self._fill == ACCENT else TEXT
        self._font, self._mw, self._anchor = (FONT, size), w, anchor
        self.bind("<Enter>", lambda e: self.hover(True))
        self.bind("<Leave>", lambda e: self.hover(False))
        self.bind("<Button-1>", lambda e: self._cmd and self._st == "normal" and self._cmd())
        self.draw()

    def hover(self, on):
        self._hot = on
        self.draw()

    def configure(self, **kw):
        for k, a in (("text", "_t"), ("fg", "_fg"), ("state", "_st"), ("command", "_cmd")):
            if k in kw:
                setattr(self, a, kw.pop(k))
        self.draw()
    config = configure

    def draw(self):
        self.delete("all")
        t = self.create_text(0, 0, text=self._t, font=self._font,
                             fill=DIM if self._st == "disabled" else self._fg)
        x1, y1, x2, y2 = self.bbox(t)
        W, H = max(self._mw, x2 - x1 + 28), y2 - y1 + 14
        tk.Canvas.configure(self, width=W, height=H)
        fill = HOVER if self._hot and self._fill in (PANEL, BG, SIDE) else self._fill
        rr(self, 1, 1, W - 1, H - 1, H // 2, fill=fill, outline=fill)
        center = self._anchor == "center"
        self.itemconfig(t, anchor="center" if center else "w")
        self.coords(t, W / 2 if center else 16, H / 2)
        self.tag_raise(t)


def button(parent, text, command, size=13, **kw):
    return Btn(parent, text, command, size, **kw)


class Tile(tk.Canvas):
    def __init__(self, parent, title, sub, art, command, size, glyph="♫", dashed=False):
        W, H = size + 24, size + 70
        super().__init__(parent, width=W, height=H, bd=0, highlightthickness=0,
                         bg=parent["bg"], cursor="hand2")
        self.art = art
        kw = {"fill": BG, "outline": DIM, "dash": (4, 4)} if dashed else {"fill": PANEL, "outline": PANEL}
        self.base = kw["outline"]
        self.card = rr(self, 1, 1, W - 1, H - 1, 18, **kw)
        rr(self, 12, 12, W - 12, size + 12, 12, fill=HOVER, outline=HOVER)
        if art:
            self.create_image(W // 2, 12 + size // 2, image=art)
        else:
            self.create_text(W // 2, 12 + size // 2, text=glyph, font=(FONT, 34), fill=DIM)
        self.create_text(14, size + 32, text=title[:26], anchor="w", font=(FONT, 11, "bold"), fill=TEXT)
        self.create_text(14, size + 52, text=sub, anchor="w", font=(FONT, 9), fill=DIM)
        self.bind("<Button-1>", lambda e: command())
        self.bind("<Enter>", lambda e: self.itemconfig(self.card, outline=ACCENT))
        self.bind("<Leave>", lambda e: self.itemconfig(self.card, outline=self.base))


class Bar(tk.Canvas):
    """Thin draggable slider; calls on_set(fraction) on release."""
    def __init__(self, parent, on_set, **kw):
        super().__init__(parent, height=18, bg=PANEL, highlightthickness=0, cursor="hand2", **kw)
        self.value, self.drag, self.on_set = 0.0, False, on_set
        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Button-1>", self.move)
        self.bind("<B1-Motion>", self.move)
        self.bind("<ButtonRelease-1>", self.release)

    def move(self, e):
        self.drag = True
        self.value = min(1, max(0, (e.x - 7) / max(1, self.winfo_width() - 14)))
        self.draw()

    def release(self, _):
        self.drag = False
        self.on_set(self.value)

    def set(self, value):
        if not self.drag:
            self.value = min(1, max(0, value))
            self.draw()

    def draw(self):
        self.delete("all")
        w = self.winfo_width() - 7
        x = 7 + (w - 7) * self.value
        self.create_line(7, 9, w, 9, fill=HOVER, width=4, capstyle="round")
        self.create_line(7, 9, x, 9, fill=ACCENT, width=4, capstyle="round")
        self.create_oval(x - 6, 3, x + 6, 15, fill=TEXT, width=0)


class Player:
    def __init__(self, root):
        self.root = root
        self.proc = self.sock = None
        self.tmp = tempfile.mkdtemp(prefix="tunes-")
        self.ipc = os.path.join(self.tmp, "mpv.sock")
        self.data = {"playlists": [], "volume": 80, "shuffle": False, "theme": "Dark", "accent": "Teal", "tile": "Roomy"}
        try:
            with open(CONFIG) as f:
                self.data.update(json.load(f))
        except (OSError, ValueError):
            pass
        self.shuffle, self.loop = self.data["shuffle"], False
        apply_theme(self.data)
        self.screen = ""
        self.state, self.buf, self.songs, self.view, self.images = {}, b"", [], None, []

        root.title("TunesEnhanced")
        root.geometry("1000x720")
        root.minsize(860, 600)
        root.configure(bg=BG)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.build()
        root.bind("<space>", lambda e: self.toggle())
        root.bind("<Left>", lambda e: self.cmd("seek", -5))
        root.bind("<Right>", lambda e: self.cmd("seek", 5))
        self.home()
        self.tick()

    # ---------- screens ----------
    def clear(self):
        for child in self.main.winfo_children():
            child.destroy()
        self.listbox, self.images = None, []
        self.screen = ""
        self.mark("Playlists")

    def header(self, title, back=False):
        head = tk.Frame(self.main, bg=BG)
        head.pack(fill="x", padx=20, pady=(16, 10))
        if back:
            button(head, "Back", self.home, 11).pack(side="left", padx=(0, 12))
        tk.Label(head, text=title, font=(FONT, 24, "bold"), bg=BG, fg=TEXT).pack(side="left")
        return head

    def home(self):
        self.clear()
        self.view = None
        self.header("Playlists")
        self.vid.pack_forget()
        tsz = 120 if self.data["tile"] == "Compact" else 168
        canvas = tk.Canvas(self.main, bg=BG, highlightthickness=0)
        canvas.pack(fill="both", expand=True, padx=14)
        grid = tk.Frame(canvas, bg=BG)
        canvas.create_window(0, 0, window=grid, anchor="nw")
        tiles = []
        for folder in self.playlists():
            songs = songs_in(folder)
            art = cover(songs[0], tsz) if songs else None
            self.images.append(art)
            name = os.path.basename(folder) or folder
            tile = Tile(grid, name, f"{len(songs)} songs", art, lambda f=folder: self.open(f), tsz)
            tile.bind("<Button-3>", lambda e, f=folder: self.remove(f))
            tiles.append(tile)
        label = "+ Add folder" if tiles else "+ Add your first playlist"
        tiles.append(Tile(grid, label, "", None, self.add, tsz, "+", True))

        def layout(e):
            cols = max(1, e.width // (tsz + 34))
            for i, t in enumerate(tiles):
                t.grid(row=i // cols, column=i % cols, padx=8, pady=8)
        canvas.bind("<Configure>", layout)
        grid.bind("<Configure>", lambda e: canvas.config(scrollregion=(0, 0, e.width, e.height)))
        for w in [canvas, grid] + tiles:
            w.bind("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
            w.bind("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

    def playlists(self):
        os.makedirs(LIB, exist_ok=True)
        own = sorted((e.path for e in os.scandir(LIB) if e.is_dir()), key=str.lower)
        return own + [p for p in self.data["playlists"] if p not in own]

    def new(self):
        name = simpledialog.askstring("New playlist", "Playlist name:", parent=self.root)
        name = (name or "").strip().replace("/", "-")
        if name:
            folder = os.path.join(LIB, name)
            os.makedirs(folder, exist_ok=True)
            self.open(folder)

    def add_songs(self):
        files = filedialog.askopenfilenames(
            title="Choose songs", filetypes=[("Audio and video", " ".join("*" + e for e in EXTS))])
        for f in files:
            shutil.copy2(f, self.view)
        if files:
            self.open(self.view)

    def usage(self):
        self.clear()
        self.view = None
        self.vid.pack_forget()
        self.header("Usage info")
        self.screen = "usage"
        self.mark("Usage info")
        box = tk.Text(self.main, font=("monospace", 10), bg=PANEL, fg=TEXT, relief="flat",
                      wrap="word", padx=14, pady=10, highlightthickness=0, cursor="arrow")
        box.pack(fill="both", expand=True, padx=20, pady=(0, 12))
        box.insert("1.0", USAGE)
        box.config(state="disabled")

    def yt(self):
        win = tk.Toplevel(self.root, bg=BG, padx=18, pady=14)
        win.title("Add YouTube Music playlist")
        win.geometry("660x460")
        win.transient(self.root)
        tk.Label(win, text="YouTube Music playlist link", font=(FONT, 11), bg=BG, fg=DIM,
                 anchor="w").pack(fill="x")
        row = tk.Frame(win, bg=BG)
        row.pack(fill="x", pady=(4, 12))
        url = tk.Entry(row, font=(FONT, 11), bg=PANEL, fg=TEXT, insertbackground=TEXT,
                       relief="flat", highlightthickness=1, highlightbackground=HOVER,
                       highlightcolor=ACCENT)
        url.pack(side="left", fill="x", expand=True, ipady=6)
        url.focus_set()
        go = button(row, "Download", None, 11, bg=ACCENT)
        go.pack(side="left", padx=(8, 0))
        bar = Bar(win, None)
        for ev in ("<Button-1>", "<B1-Motion>", "<ButtonRelease-1>"):
            bar.unbind(ev)
        bar.config(cursor="")
        bar.pack(fill="x")
        status = tk.Label(win, text="Paste a link, then press Download.", font=(FONT, 10),
                          bg=BG, fg=DIM, anchor="w")
        status.pack(fill="x", pady=(6, 8))
        logbox = tk.Text(win, font=("monospace", 9), bg=PANEL, fg=DIM, relief="flat", wrap="word",
                         height=10, state="disabled", highlightthickness=0, padx=8, pady=6)
        logbox.pack(fill="both", expand=True)
        st = {"proc": None, "t0": 0, "n": 1, "m": 1, "buf": b""}

        def log(line):
            logbox.config(state="normal")
            logbox.insert("end", line + "\n")
            if int(logbox.index("end-1c").split(".")[0]) > 2000:
                logbox.delete("1.0", "500.0")
            logbox.see("end")
            logbox.config(state="disabled")

        def elapsed():
            return self.clock(time.time() - st["t0"])

        def clock():
            if st["proc"]:
                status.config(text=f"Elapsed {elapsed()}    Track {st['n']} of {st['m']}")
                win.after(1000, clock)

        def read(f, mask):
            data = os.read(f.fileno(), 4096)
            if data:
                *lines, st["buf"] = (st["buf"] + data).split(b"\n")
                for raw in lines:
                    line = raw.decode("utf-8", "replace").strip()
                    if not line:
                        continue
                    if "%" not in line or "100%" in line:
                        log(line)
                    if m := re.search(r"Downloading item (\d+) of (\d+)", line):
                        st["n"], st["m"] = int(m[1]), int(m[2])
                    elif m := re.search(r"\[download\]\s+([\d.]+)%", line):
                        bar.set((st["n"] - 1 + float(m[1]) / 100) / st["m"])
                return
            self.root.deletefilehandler(f)
            code = st["proc"].wait()
            st["proc"] = None
            go.config(state="normal")
            if code == 0:
                bar.set(1)
                status.config(text=f"Done in {elapsed()}. Your playlist is on the home screen.")
                log("Finished.")
            else:
                status.config(text=f"Stopped after {elapsed()}. See the log.")
                log(f"yt-dlp exited with code {code}. Some tracks may have failed.")
            if self.view is None:
                self.home()

        def start(*_):
            link = url.get().strip()
            if not link.startswith("http"):
                return log("Paste a playlist link that starts with https://")
            missing = [t for t in ("yt-dlp", "ffmpeg") if not shutil.which(t)]
            if missing:
                return log(f"Missing: {', '.join(missing)}. Open Usage info for install commands.")
            if not shutil.which("deno"):
                log("Warning: deno not found. YouTube downloads may fail. See Usage info.")
            os.makedirs(LIB, exist_ok=True)
            cmd = ["yt-dlp", "--yes-playlist", "-x", "--audio-format", "mp3", "--audio-quality", "0",
                   "--embed-metadata", "--embed-thumbnail", "--convert-thumbnails", "jpg",
                   "--no-overwrites", "--ignore-errors", "--newline", "-o",
                   os.path.join(LIB, "%(playlist_title|Singles)s",
                                "%(playlist_index|0)03d - %(title)s.%(ext)s"), link]
            log("$ " + " ".join(cmd))
            st.update(t0=time.time(), n=1, m=1, buf=b"")
            st["proc"] = proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            go.config(state="disabled")
            bar.set(0)
            self.root.createfilehandler(proc.stdout, tk.READABLE, read)
            clock()

        def close():
            if st["proc"]:
                self.root.deletefilehandler(st["proc"].stdout)
                st["proc"].terminate()
                st["proc"] = None
            win.destroy()

        go.config(command=start)
        url.bind("<Return>", start)
        win.protocol("WM_DELETE_WINDOW", close)

    def settings(self):
        self.clear()
        self.screen = "settings"
        self.mark("Settings")
        self.vid.pack_forget()
        self.header("Settings")
        page = tk.Frame(self.main, bg=BG)
        page.pack(fill="both", expand=True, padx=24)

        def row(title, section=None):
            if section:
                tk.Label(page, text=section, font=(FONT, 12, "bold"), bg=BG, fg=DIM,
                         anchor="w").pack(fill="x", pady=(14, 4))
            r = tk.Frame(page, bg=PANEL, padx=14, pady=7)
            r.pack(fill="x", pady=2)
            tk.Label(r, text=title, font=(FONT, 11), bg=PANEL, fg=TEXT).pack(side="left")
            return r

        def choose(key, value):
            self.data[key] = value
            self.save()
            self.restyle()

        for key, label, opts, sec in (("theme", "Theme", THEMES, "Appearance"),
                                      ("tile", "Playlist tiles", ("Compact", "Roomy"), None)):
            r = row(label, sec)
            for o in reversed(list(opts)):
                button(r, o, lambda o=o, k=key: choose(k, o), 11,
                       bg=ACCENT if self.data[key] == o else HOVER).pack(side="right", padx=3)
        r = row("Accent colour")
        for n, c in reversed(list(ACCENTS.items())):
            sw = tk.Canvas(r, width=26, height=26, bg=PANEL, highlightthickness=0, cursor="hand2")
            sw.create_oval(3, 3, 23, 23, fill=c, width=2, outline=TEXT if self.data["accent"] == n else c)
            sw.bind("<Button-1>", lambda e, n=n: choose("accent", n))
            sw.pack(side="right", padx=3)
        for i, name in enumerate(("mpv", "ffmpeg", "yt-dlp", "deno")):
            r = row(name, "Dependencies" if i == 0 else None)
            if shutil.which(name):
                tk.Label(r, text="Installed", font=(FONT, 10), bg=PANEL, fg=ACCENT).pack(side="right")
            else:
                button(r, f"Download {name}", lambda n=name: self.install(n), 10,
                       bg=ACCENT).pack(side="right")
        r = row("TunesEnhanced", "About")
        tk.Label(r, text=VERSION, font=(FONT, 11), bg=PANEL, fg=DIM).pack(side="right")

    def install(self, name):
        user = {"yt-dlp": "mkdir -p ~/.local/bin && curl -fL https://github.com/yt-dlp/yt-dlp/releases/"
                          "latest/download/yt-dlp_linux -o ~/.local/bin/yt-dlp && chmod +x ~/.local/bin/yt-dlp",
                "deno": "curl -fsSL https://deno.land/install.sh | sh -s -- -y"}
        pw = None
        if name in user:
            cmd = user[name]
        else:
            pm = next((p for p in ("pacman", "dnf", "apt") if shutil.which(p)), None)
            if not pm:
                return messagebox.showinfo("Install", f"Install {name} with your package manager.")
            inner = {"pacman": "pacman -S --noconfirm --needed ", "dnf": "dnf install -y ",
                     "apt": "apt install -y "}[pm] + name
            if pm == "dnf" and name == "ffmpeg":
                inner += " || dnf install -y ffmpeg-free"
            pw = simpledialog.askstring("Administrator password", f"Enter your sudo password to install {name}:",
                                        show="*", parent=self.root)
            if pw is None:
                return
            cmd = f"sudo -S -p '' sh -c '{inner}'"
        win = tk.Toplevel(self.root, bg=BG, padx=14, pady=12)
        win.title(f"Installing {name}")
        win.geometry("620x320")
        win.transient(self.root)
        box = tk.Text(win, font=("monospace", 9), bg=PANEL, fg=DIM, relief="flat", wrap="word",
                      highlightthickness=0, padx=8, pady=6)
        box.pack(fill="both", expand=True)
        proc = subprocess.Popen(["sh", "-c", cmd], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT)
        if pw is not None:
            proc.stdin.write(pw.encode() + b"\n")
        proc.stdin.close()

        def put(text):
            try:
                box.insert("end", text)
                box.see("end")
            except tk.TclError:
                pass

        def read(f, mask):
            data = os.read(f.fileno(), 4096)
            if data:
                return put(data.decode("utf-8", "replace"))
            self.root.deletefilehandler(f)
            put(f"\nFinished with code {proc.wait()}.\n")
            if self.screen == "settings":
                self.settings()
        self.root.createfilehandler(proc.stdout, tk.READABLE, read)

    def add(self):
        folder = filedialog.askdirectory(title="Choose a folder of songs", mustexist=True)
        if not folder:
            return
        if not songs_in(folder):
            messagebox.showinfo("No songs found", "That folder has no audio files. Choose another.")
        elif folder not in self.data["playlists"]:
            self.data["playlists"].append(folder)
            self.save()
            self.home()

    def remove(self, folder):
        own = os.path.dirname(folder) == LIB
        if own and messagebox.askyesno("Delete playlist", "Delete this playlist and its song files?"):
            shutil.rmtree(folder, ignore_errors=True)
        elif not own and messagebox.askyesno("Remove playlist", "Remove this playlist? Your files are kept."):
            self.data["playlists"].remove(folder)
            self.save()
        else:
            return
        self.home()

    def open(self, folder):
        self.clear()
        self.view, self.songs = folder, songs_in(folder)
        if any(x.lower().endswith(VIDEO) for x in self.songs):
            self.vid.pack(fill="x", before=self.main)
            self.vid.update()
        else:
            self.vid.pack_forget()
        head = self.header((os.path.basename(folder) or folder)[:30], back=True)
        button(head, "▶  Play", self.play_all, 11, bg=ACCENT).pack(side="right")
        if os.path.dirname(folder) == LIB:
            button(head, "Add songs", self.add_songs, 11).pack(side="right", padx=6)
        box = tk.Frame(self.main, bg=BG)
        box.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        self.listbox = tk.Listbox(box, font=(FONT, 11), bg=BG, fg=TEXT, bd=0, activestyle="none",
                                  highlightthickness=0, selectbackground=HOVER,
                                  selectforeground=ACCENT)
        scroll = tk.Scrollbar(box, command=self.listbox.yview, bg=PANEL, troughcolor=BG, bd=0)
        self.listbox.config(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.listbox.pack(fill="both", expand=True)
        self.listbox.insert("end", *[os.path.splitext(os.path.basename(s))[0] for s in self.songs])
        for event in ("<Double-Button-1>", "<Return>"):
            self.listbox.bind(event, self.pick)
        self.highlight()

    def build(self):
        self.build_bar()
        self.side = tk.Frame(self.root, bg=SIDE, width=210)
        self.side.pack(side="left", fill="y")
        self.side.pack_propagate(False)
        tk.Label(self.side, text="TunesEnhanced", font=(FONT, 15, "bold"), bg=SIDE,
                 fg=TEXT).pack(anchor="w", padx=18, pady=(20, 2))
        tk.Label(self.side, text=VERSION, font=(FONT, 9), bg=SIDE, fg=DIM).pack(
            anchor="w", padx=18, pady=(0, 18))
        self.nav = {}
        for name, fn, edge in (("Playlists", self.home, "top"), ("New playlist", self.new, "top"),
                               ("YouTube Music", self.yt, "top"), ("Settings", self.settings, "bottom"),
                               ("Usage info", self.usage, "bottom")):
            self.nav[name] = button(self.side, name, fn, 12, bg=SIDE, w=178, anchor="w")
            self.nav[name].pack(side=edge, padx=16, pady=2)
        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(fill="both", expand=True)
        self.vid = tk.Frame(self.root, bg="black", height=280)
        self.vid.pack_propagate(False)

    def mark(self, name):
        for k, b in self.nav.items():
            b.config(fg=ACCENT if k == name else TEXT)

    def restyle(self):
        apply_theme(self.data)
        for w in self.root.winfo_children():
            w.destroy()
        self.root.configure(bg=BG)
        self.listbox = None
        self.build()
        for k in ("pause", "duration", "path"):
            if k in self.state:
                self.update(k, self.state[k])
        self.settings()

    def build_bar(self):
        bar = tk.Frame(self.root, bg=PANEL, padx=14, pady=10)
        bar.pack(side="bottom", fill="x")
        top = tk.Frame(bar, bg=PANEL)
        top.pack(fill="x")
        self.art = tk.Label(top, text="♫", bg=HOVER, fg=DIM, font=(FONT, 20))
        holder = tk.Frame(top, width=72, height=72, bg=HOVER)
        holder.pack(side="left")
        holder.pack_propagate(False)
        self.art.pack(in_=holder, fill="both", expand=True)
        self.art.lift()
        info = tk.Frame(top, bg=PANEL)
        info.pack(side="left", fill="x", expand=True, padx=12)
        self.title = tk.Label(info, text="Nothing playing", font=(FONT, 12, "bold"),
                              bg=PANEL, fg=TEXT, anchor="w", width=1)
        self.sub = tk.Label(info, font=(FONT, 10), bg=PANEL, fg=DIM, anchor="w", width=1)
        self.title.pack(fill="x")
        self.sub.pack(fill="x")
        controls = tk.Frame(top, bg=PANEL)
        controls.pack(side="right")
        self.shuf_btn = button(controls, "Shuffle", self.toggle_shuffle, 10)
        self.shuf_btn.pack(side="left")
        button(controls, "◀◀", lambda: self.cmd("playlist-prev", "force")).pack(side="left")
        self.play_btn = button(controls, "▶", self.toggle, 16, bg=ACCENT, w=52)
        self.play_btn.config(width=2)
        self.play_btn.pack(side="left", padx=4)
        button(controls, "▶▶", lambda: self.cmd("playlist-next", "force")).pack(side="left")
        self.loop_btn = button(controls, "Loop song", self.toggle_loop, 10)
        self.loop_btn.pack(side="left")
        self.paint_toggles()

        low = tk.Frame(bar, bg=PANEL)
        low.pack(fill="x", pady=(8, 0))
        self.now = tk.Label(low, text="0:00", width=6, bg=PANEL, fg=DIM, font=(FONT, 9))
        self.total = tk.Label(low, text="0:00", width=6, bg=PANEL, fg=DIM, font=(FONT, 9))
        volume = Bar(low, self.set_volume, width=90)
        volume.pack(side="right")
        volume.set(self.data["volume"] / 100)
        tk.Label(low, text="Vol", bg=PANEL, fg=DIM, font=(FONT, 9)).pack(side="right", padx=(10, 2))
        self.now.pack(side="left")
        self.total.pack(side="right")
        self.seek = Bar(low, lambda v: self.cmd("seek", v * 100, "absolute-percent"), width=100)
        self.seek.pack(side="left", fill="x", expand=True)

    # ---------- mpv ----------
    def start(self, index):
        self.stop()
        args = ["mpv", "--no-terminal", "--audio-display=no",
                f"--input-ipc-server={self.ipc}", f"--volume={self.data['volume']}",
                "--loop-playlist=inf", f"--loop-file={'inf' if self.loop else 'no'}",
                "--cache=no", "--demuxer-max-bytes=8MiB", "--demuxer-max-back-bytes=1MiB",
                f"--playlist-start={index}",
                *(["--vo=gpu", "--gpu-context=x11egl", "--hwdec=auto-safe", f"--wid={self.vid.winfo_id()}"]
                  if self.vid.winfo_ismapped() else ["--no-video"]), "--", *self.songs]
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
            msg = json.loads(line.decode("utf-8", "replace"))
            if msg.get("event") == "property-change":
                self.update(msg["name"], msg.get("data"))
            elif msg.get("request_id") == 9 and msg.get("error") == "success":
                pos, dur = msg["data"], self.state.get("duration") or 0
                self.now.config(text=self.clock(pos))
                self.seek.set(pos / dur if dur else 0)

    def update(self, name, value):
        self.state[name] = value
        if name == "pause":
            self.play_btn.config(text="▶" if value else "❚❚")
        elif name == "duration":
            self.total.config(text=self.clock(value or 0))
        elif name in ("path", "metadata"):
            path = self.state.get("path")
            if not path:
                return
            tags = {k.lower(): v for k, v in (self.state.get("metadata") or {}).items()}
            title = tags.get("title") or os.path.splitext(os.path.basename(path))[0]
            self.title.config(text=title)
            self.sub.config(text="  /  ".join(
                tags[k] for k in ("artist", "album", "date") if tags.get(k)))
            self.root.title(f"{title} - TunesEnhanced")
            if name == "path":
                self.cover_image = cover(path, 72)
                self.art.config(image=self.cover_image or "")
                self.highlight()

    def stop(self):
        if self.sock:
            self.root.deletefilehandler(self.sock)
            self.sock.close()
        if self.proc:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        self.sock = self.proc = None
        self.state, self.buf = {}, b""
        if os.path.exists(self.ipc):
            os.remove(self.ipc)
        self.play_btn.config(text="▶")

    # ---------- controls ----------
    def play_all(self):
        if self.songs:
            self.start(random.randrange(len(self.songs)) if self.shuffle else 0)

    def pick(self, _):
        sel = self.listbox.curselection()
        if not sel:
            return
        path = self.songs[sel[0]]
        queue = [e["filename"] for e in self.state.get("playlist") or []]
        if path in queue and len(queue) == len(self.songs):
            self.cmd("playlist-play-index", queue.index(path))
            self.cmd("set_property", "pause", False)
        else:
            self.start(sel[0])

    def highlight(self):
        path = self.state.get("path")
        if self.listbox and path in self.songs:
            i = self.songs.index(path)
            self.listbox.selection_clear(0, "end")
            self.listbox.selection_set(i)
            self.listbox.see(i)

    def toggle(self):
        if self.sock:
            self.cmd("cycle", "pause")
        elif self.view:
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

    # ---------- housekeeping ----------
    @staticmethod
    def clock(s):
        m, s = divmod(int(max(0, s)), 60)
        return f"{m}:{s:02d}"

    def tick(self):
        if self.proc and self.proc.poll() is not None:
            self.stop()
        elif self.root.state() != "iconic" and not self.state.get("pause"):
            self.cmd("get_property", "time-pos")
        self.root.after(500, self.tick)

    def save(self):
        os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
        with open(CONFIG, "w") as f:
            json.dump(self.data, f, indent=2)

    def quit(self):
        self.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)
        self.root.destroy()


if __name__ == "__main__":
    if sys.platform == "win32":
        sys.exit("Tunes needs Linux (or another Unix system).")
    app = tk.Tk(className="Tunes")
    Player(app)
    app.mainloop()
