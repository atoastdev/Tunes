#!/usr/bin/env bash
# Installer for SimpleTunes and TunesEnhanced.
#   ./install.sh               install everything
#   ./install.sh --skip-deps   skip system packages, yt-dlp and deno
#   ./install.sh --uninstall   remove binaries and shortcuts (music and settings are kept)
set -euo pipefail

APP_DIR="$HOME/TunesApp"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="$HOME/.local/bin"
MENU_DIR="$HOME/.local/share/applications"
DESKTOP_DIR="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
APPS=("simpletunes:SimpleTunes" "tunesenhanced:TunesEnhanced")

say()  { printf '\033[1;36m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31mxx\033[0m %s\n' "$*" >&2; exit 1; }

[ "$(id -u)" -ne 0 ] || die "Run this as your normal user, not root. It asks for sudo when needed."

uninstall() {
  for entry in "${APPS[@]}"; do
    id="${entry%%:*}"
    rm -f "$APP_DIR/$id" "$BIN_DIR/$id" "$MENU_DIR/$id.desktop" "$DESKTOP_DIR/$id.desktop"
  done
  rm -rf "$APP_DIR/.venv"
  rmdir "$APP_DIR" 2>/dev/null || true
  say "Removed. Your music (~/Music/SimpleTunes) and settings (~/.config/tunes) were kept."
  exit 0
}

install_packages() {
  say "Installing system packages (sudo password needed)"
  if command -v pacman >/dev/null; then
    sudo pacman -S --needed --noconfirm mpv ffmpeg tk python curl unzip
  elif command -v dnf >/dev/null; then
    sudo dnf install -y mpv python3 python3-pip python3-tkinter curl unzip
    sudo dnf install -y ffmpeg || {
      warn "Full ffmpeg needs RPM Fusion. Installing ffmpeg-free; it can't make MP3s or play most mp4 video."
      sudo dnf install -y ffmpeg-free
    }
  elif command -v apt >/dev/null; then
    sudo apt update
    sudo apt install -y mpv ffmpeg python3 python3-pip python3-venv python3-tk curl unzip
  else
    warn "Unsupported package manager. Install mpv, ffmpeg, Python 3 with Tk, curl and unzip yourself."
  fi
}

install_ytdlp() {
  if command -v yt-dlp >/dev/null; then
    say "yt-dlp already installed, skipping"
    return
  fi
  say "Downloading yt-dlp to $BIN_DIR"
  mkdir -p "$BIN_DIR"
  curl -fL --progress-bar https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_linux \
    -o "$BIN_DIR/yt-dlp"
  chmod +x "$BIN_DIR/yt-dlp"
}

install_deno() {
  if command -v deno >/dev/null || [ -x "$HOME/.deno/bin/deno" ]; then
    say "deno already installed, skipping"
    return
  fi
  say "Installing deno (needed by yt-dlp for YouTube; may add a line to your shell profile)"
  curl -fsSL https://deno.land/install.sh | sh -s -- -y
}

get_pyinstaller() {
  if command -v pyinstaller >/dev/null; then
    PYI=(pyinstaller)
  elif [ -x "$APP_DIR/.venv/bin/pyinstaller" ]; then
    PYI=("$APP_DIR/.venv/bin/pyinstaller")
  else
    say "Installing PyInstaller into $APP_DIR/.venv"
    python3 -m venv "$APP_DIR/.venv"
    "$APP_DIR/.venv/bin/pip" install --quiet --upgrade pip pyinstaller
    PYI=("$APP_DIR/.venv/bin/pyinstaller")
  fi
}

build_app() {
  local id="$1"
  [ -f "$SRC_DIR/$id.py" ] || die "Missing $SRC_DIR/$id.py"
  say "Compiling $id"
  "${PYI[@]}" --onefile --noconfirm --clean --log-level WARN --name "$id" \
    --distpath "$APP_DIR" --workpath "$TMP/$id" --specpath "$TMP" "$SRC_DIR/$id.py"
  ln -sf "$APP_DIR/$id" "$BIN_DIR/$id"
}

make_shortcut() {
  local id="$1" name="$2"
  mkdir -p "$MENU_DIR"
  cat > "$MENU_DIR/$id.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=$name
Comment=A minimal music player for mpv
Exec="$APP_DIR/$id"
Icon=multimedia-audio-player
Terminal=false
Categories=AudioVideo;Audio;Player;
EOF
  if [ -d "$DESKTOP_DIR" ]; then
    cp "$MENU_DIR/$id.desktop" "$DESKTOP_DIR/$id.desktop"
    chmod +x "$DESKTOP_DIR/$id.desktop"
    gio set "$DESKTOP_DIR/$id.desktop" metadata::trusted true 2>/dev/null || true
  fi
}

SKIP_DEPS=0
for arg in "$@"; do
  case "$arg" in
    --uninstall) uninstall ;;
    --skip-deps) SKIP_DEPS=1 ;;
    -h|--help) sed -n '2,5p' "$0"; exit 0 ;;
    *) die "Unknown option: $arg" ;;
  esac
done

mkdir -p "$APP_DIR" "$BIN_DIR"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

if [ "$SKIP_DEPS" -eq 0 ]; then
  install_packages
  install_ytdlp
  install_deno
fi

command -v python3 >/dev/null || die "python3 not found."
python3 -c "import tkinter" 2>/dev/null || die "Python's Tk module is missing (python3-tk / python3-tkinter / tk)."
get_pyinstaller

for entry in "${APPS[@]}"; do
  id="${entry%%:*}"
  name="${entry#*:}"
  build_app "$id"
  make_shortcut "$id" "$name"
done

say "Done. Binaries are in $APP_DIR"
say "Find SimpleTunes and TunesEnhanced in your app menu or on your desktop."
case ":$PATH:" in *":$BIN_DIR:"*) ;; *) warn "$BIN_DIR is not on your PATH, so the terminal commands won't work until you add it." ;; esac
