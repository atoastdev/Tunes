#!/usr/bin/env bash
set -euo pipefail

# TunesEnhanced installer — installs missing runtime/media dependencies,
# sets up PyInstaller in an isolated venv, compiles the single-file binary,
# installs to ~/.local/bin, creates a crisp vector icon, and adds app-menu +
# Desktop shortcuts.

# Ensure user-local tool locations are on PATH (matches TunesEnhanced runtime)
export PATH="$HOME/.local/bin:$HOME/.deno/bin:$HOME/.local/share/pipx/venvs/spotdl/bin:$PATH"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_NAME="TunesEnhanced"
BIN_NAME="tunesenhanced"
INSTALL_DIR="$HOME/.local/bin"
ICON_DIR="$HOME/.local/share/icons"
ICON_PATH="$ICON_DIR/${BIN_NAME}.svg"
APPS_DIR="$HOME/.local/share/applications"
APP_DESKTOP="$APPS_DIR/${BIN_NAME}.desktop"
if command -v xdg-user-dir >/dev/null 2>&1; then
  DESKTOP_DIR="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
else
  DESKTOP_DIR="$HOME/Desktop"
fi
USER_DESKTOP="$DESKTOP_DIR/${BIN_NAME}.desktop"

# Pick target .py file (argument $1 or newest tunesenhanced*.py next to install.sh)
if [[ "${1:-}" != "" ]]; then
  SRC_PY="$1"
else
  SRC_PY="$(ls -t "$SCRIPT_DIR"/tunesenhanced*.py 2>/dev/null | head -n 1 || true)"
fi

if [[ -z "${SRC_PY:-}" || ! -f "$SRC_PY" ]]; then
  echo "Error: Could not find tunesenhanced*.py in $SCRIPT_DIR"
  echo "Usage: ./install.sh [path/to/tunesenhanced_v2.0.02-beta-hotfix.py]"
  exit 1
fi

echo "==> Source: $SRC_PY"

# Helper: run privileged command only when not already root
as_root() {
  if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    "$@"
  elif command -v sudo >/dev/null 2>&1; then
    sudo "$@"
  else
    echo "Error: Root privileges required to run: $*"
    echo "Please install sudo or run this script with the required packages already installed."
    return 1
  fi
}

# Detect supported Linux package manager
PKG_MGR=""
for pm in dnf pacman apt-get zypper; do
  if command -v "$pm" >/dev/null 2>&1; then
    PKG_MGR="$pm"
    break
  fi
done

has_py_module() {
  command -v python3 >/dev/null 2>&1 && python3 -c "import $1" >/dev/null 2>&1
}

# 1. Install missing system dependencies
echo "==> Checking system dependencies..."
SYS_PKGS=()
NEED_FFMPEG=0
NEED_DENO_PKG=0

case "$PKG_MGR" in
  dnf)
    command -v python3 >/dev/null 2>&1 || SYS_PKGS+=(python3)
    has_py_module tkinter || SYS_PKGS+=(python3-tkinter)
    has_py_module venv || SYS_PKGS+=(python3)
    command -v mpv >/dev/null 2>&1 || SYS_PKGS+=(mpv)
    command -v ffmpeg >/dev/null 2>&1 || NEED_FFMPEG=1
    command -v curl >/dev/null 2>&1 || SYS_PKGS+=(curl)
    command -v unzip >/dev/null 2>&1 || SYS_PKGS+=(unzip)
    command -v pipx >/dev/null 2>&1 || SYS_PKGS+=(pipx)
    command -v xdg-open >/dev/null 2>&1 || SYS_PKGS+=(xdg-utils)
    command -v objdump >/dev/null 2>&1 || SYS_PKGS+=(binutils)
    ;;
  pacman)
    command -v python3 >/dev/null 2>&1 || SYS_PKGS+=(python)
    has_py_module tkinter || SYS_PKGS+=(tk)
    command -v mpv >/dev/null 2>&1 || SYS_PKGS+=(mpv)
    command -v ffmpeg >/dev/null 2>&1 || SYS_PKGS+=(ffmpeg)
    command -v curl >/dev/null 2>&1 || SYS_PKGS+=(curl)
    command -v unzip >/dev/null 2>&1 || SYS_PKGS+=(unzip)
    command -v pipx >/dev/null 2>&1 || SYS_PKGS+=(python-pipx)
    command -v xdg-open >/dev/null 2>&1 || SYS_PKGS+=(xdg-utils)
    command -v objdump >/dev/null 2>&1 || SYS_PKGS+=(binutils)
    command -v deno >/dev/null 2>&1 || NEED_DENO_PKG=1
    ;;
  apt-get)
    command -v python3 >/dev/null 2>&1 || SYS_PKGS+=(python3)
    has_py_module tkinter || SYS_PKGS+=(python3-tk)
    if ! has_py_module venv || ! has_py_module ensurepip; then
      SYS_PKGS+=(python3-venv)
    fi
    command -v pip3 >/dev/null 2>&1 || SYS_PKGS+=(python3-pip)
    command -v mpv >/dev/null 2>&1 || SYS_PKGS+=(mpv)
    command -v ffmpeg >/dev/null 2>&1 || SYS_PKGS+=(ffmpeg)
    command -v curl >/dev/null 2>&1 || SYS_PKGS+=(curl)
    command -v unzip >/dev/null 2>&1 || SYS_PKGS+=(unzip)
    command -v pipx >/dev/null 2>&1 || SYS_PKGS+=(pipx)
    command -v xdg-open >/dev/null 2>&1 || SYS_PKGS+=(xdg-utils)
    command -v objdump >/dev/null 2>&1 || SYS_PKGS+=(binutils)
    ;;
  zypper)
    command -v python3 >/dev/null 2>&1 || SYS_PKGS+=(python3)
    has_py_module tkinter || SYS_PKGS+=(python3-tk)
    command -v mpv >/dev/null 2>&1 || SYS_PKGS+=(mpv)
    command -v ffmpeg >/dev/null 2>&1 || SYS_PKGS+=(ffmpeg)
    command -v curl >/dev/null 2>&1 || SYS_PKGS+=(curl)
    command -v unzip >/dev/null 2>&1 || SYS_PKGS+=(unzip)
    command -v pipx >/dev/null 2>&1 || SYS_PKGS+=(python3-pipx)
    command -v xdg-open >/dev/null 2>&1 || SYS_PKGS+=(xdg-utils)
    command -v objdump >/dev/null 2>&1 || SYS_PKGS+=(binutils)
    ;;
  *)
    echo "Warning: No supported package manager (dnf/pacman/apt-get/zypper) detected."
    echo "Skipping automatic system package installation."
    ;;
esac

if [[ ${#SYS_PKGS[@]} -gt 0 || "$NEED_FFMPEG" -eq 1 || "$NEED_DENO_PKG" -eq 1 ]]; then
  echo "==> Installing missing system packages via $PKG_MGR..."
  case "$PKG_MGR" in
    dnf)
      if [[ ${#SYS_PKGS[@]} -gt 0 ]]; then
        as_root dnf install -y "${SYS_PKGS[@]}"
      fi
      if [[ "$NEED_FFMPEG" -eq 1 ]]; then
        # Fedora/Nobara without RPM Fusion falls back to ffmpeg-free
        as_root dnf install -y ffmpeg || as_root dnf install -y ffmpeg-free
      fi
      ;;
    pacman)
      [[ "$NEED_DENO_PKG" -eq 1 ]] && SYS_PKGS+=(deno)
      as_root pacman -S --noconfirm --needed "${SYS_PKGS[@]}"
      ;;
    apt-get)
      as_root apt-get update -qq
      as_root apt-get install -y "${SYS_PKGS[@]}"
      ;;
    zypper)
      as_root zypper --non-interactive install "${SYS_PKGS[@]}"
      ;;
  esac
else
  echo "    [ok] All required system packages already installed"
fi

# Verify mandatory Python 3 + tkinter + venv after installation
if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 is not installed."
  exit 1
fi
if ! has_py_module tkinter; then
  echo "Error: Python tkinter module is missing."
  exit 1
fi
if ! has_py_module venv; then
  echo "Error: Python venv module is missing."
  exit 1
fi

# Ensure pipx paths are registered for future shells
if command -v pipx >/dev/null 2>&1; then
  pipx ensurepath >/dev/null 2>&1 || true
fi

# 2. Install missing user-space media tools (deno, yt-dlp, spotdl)
echo "==> Checking user-space media tools..."
mkdir -p "$INSTALL_DIR"

if command -v deno >/dev/null 2>&1; then
  echo "    [ok] deno"
else
  echo "==> Installing deno..."
  if command -v curl >/dev/null 2>&1 && command -v unzip >/dev/null 2>&1; then
    if curl -fsSL https://deno.land/install.sh | sh -s -- -y; then
      echo "    [ok] deno installed to ~/.deno/bin"
    else
      echo "    [warn] deno installation failed (YouTube downloads may be affected)"
    fi
  else
    echo "    [warn] curl or unzip missing; could not install deno automatically"
  fi
fi

if command -v yt-dlp >/dev/null 2>&1; then
  echo "    [ok] yt-dlp"
else
  echo "==> Installing yt-dlp..."
  INSTALLED_YTDLP=0
  if command -v pipx >/dev/null 2>&1; then
    if pipx install "yt-dlp[default]"; then
      INSTALLED_YTDLP=1
    fi
  fi
  if [[ "$INSTALLED_YTDLP" -eq 0 ]] && command -v curl >/dev/null 2>&1; then
    ARCH="$(uname -m)"
    if [[ "$ARCH" == "aarch64" || "$ARCH" == "arm64" ]]; then
      YTDLP_ASSET="yt-dlp_linux_aarch64"
    else
      YTDLP_ASSET="yt-dlp_linux"
    fi
    if curl -fL "https://github.com/yt-dlp/yt-dlp/releases/latest/download/${YTDLP_ASSET}" -o "$INSTALL_DIR/yt-dlp"; then
      chmod 755 "$INSTALL_DIR/yt-dlp"
      INSTALLED_YTDLP=1
    fi
  fi
  if [[ "$INSTALLED_YTDLP" -eq 1 ]]; then
    echo "    [ok] yt-dlp installed"
  else
    echo "    [warn] yt-dlp installation failed"
  fi
fi

if command -v spotdl >/dev/null 2>&1; then
  echo "    [ok] spotdl"
else
  echo "==> Installing spotdl..."
  INSTALLED_SPOTDL=0
  if command -v pipx >/dev/null 2>&1; then
    if pipx install spotdl; then
      INSTALLED_SPOTDL=1
    fi
  fi
  if [[ "$INSTALLED_SPOTDL" -eq 0 ]]; then
    if python3 -m pip install --user --break-system-packages spotdl >/dev/null 2>&1 || \
       python3 -m pip install --user spotdl >/dev/null 2>&1; then
      INSTALLED_SPOTDL=1
    fi
  fi
  if [[ "$INSTALLED_SPOTDL" -eq 1 ]]; then
    echo "    [ok] spotdl installed"
  else
    echo "    [warn] spotdl installation failed (public Spotify embed fallback still works)"
  fi
fi

# 3. Prepare isolated build venv (keeps system Python clean)
VENV_DIR="$(mktemp -d -t tunesenhanced-build-XXXXXX)"
cleanup() { rm -rf "$VENV_DIR"; }
trap cleanup EXIT

echo "==> Setting up temporary build environment..."
python3 -m venv "$VENV_DIR"
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"
echo "==> Installing PyInstaller..."
python -m pip install --quiet --upgrade pip pyinstaller

EXTRA_ARGS=()
# Install optional Pillow for smooth anti-aliased rounded cover-art corners
if python -m pip install --quiet pillow >/dev/null 2>&1; then
  EXTRA_ARGS+=(
    --hidden-import=PIL._tkinter_finder
    --hidden-import=PIL.Image
    --hidden-import=PIL.ImageDraw
    --hidden-import=PIL.ImageTk
  )
  echo "==> Pillow enabled (smooth rounded cover-art corners)"
else
  echo "==> Pillow skipped (app will still run normally)"
fi

# 4. Compile single-file binary with PyInstaller
BUILD_WORK="$VENV_DIR/build"
BUILD_DIST="$VENV_DIR/dist"
echo "==> Compiling with PyInstaller..."
pyinstaller \
  --noconfirm \
  --clean \
  --onefile \
  --windowed \
  --name "$BIN_NAME" \
  --distpath "$BUILD_DIST" \
  --workpath "$BUILD_WORK" \
  --specpath "$VENV_DIR" \
  "${EXTRA_ARGS[@]}" \
  "$SRC_PY"

# 5. Install binary
mkdir -p "$INSTALL_DIR" "$ICON_DIR" "$APPS_DIR"
install -m 755 "$BUILD_DIST/$BIN_NAME" "$INSTALL_DIR/$BIN_NAME"
echo "==> Installed binary: $INSTALL_DIR/$BIN_NAME"

# 6. Write clean OLED glass vector icon
cat > "$ICON_PATH" <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256">
  <defs>
    <radialGradient id="bgGlow" cx="35%" cy="28%" r="72%">
      <stop offset="0%" stop-color="#141a24"/>
      <stop offset="65%" stop-color="#090c12"/>
      <stop offset="100%" stop-color="#030406"/>
    </radialGradient>
    <linearGradient id="ring" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#6ef0ff"/>
      <stop offset="55%" stop-color="#35d7e5"/>
      <stop offset="100%" stop-color="#1b7f91"/>
    </linearGradient>
    <linearGradient id="noteGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7ef2ff"/>
      <stop offset="100%" stop-color="#22bfd0"/>
    </linearGradient>
  </defs>
  <rect x="12" y="12" width="232" height="232" rx="64" fill="url(#bgGlow)"/>
  <rect x="12" y="12" width="232" height="232" rx="64" fill="none" stroke="url(#ring)" stroke-opacity="0.55" stroke-width="5"/>
  <circle cx="128" cy="128" r="78" fill="#35d7e5" fill-opacity="0.10" stroke="#35d7e5" stroke-opacity="0.30" stroke-width="3"/>
  <g fill="none" stroke="url(#noteGrad)" stroke-width="13" stroke-linecap="round" stroke-linejoin="round">
    <path d="M110 162V90l64-15v72"/>
    <circle cx="92" cy="162" r="18" fill="url(#noteGrad)" stroke="none"/>
    <circle cx="156" cy="147" r="18" fill="url(#noteGrad)" stroke="none"/>
  </g>
</svg>
EOF
echo "==> Created icon: $ICON_PATH"

# 7. Create app-menu and Desktop shortcuts
cat > "$APP_DESKTOP" <<EOF
[Desktop Entry]
Type=Application
Name=$APP_NAME
Comment=Deep OLED Glass Desktop Music Player
Exec=$INSTALL_DIR/$BIN_NAME
Icon=$ICON_PATH
Terminal=false
Categories=AudioVideo;Audio;Music;Player;
StartupWMClass=Tk
EOF
chmod 755 "$APP_DESKTOP"

if [[ -d "$DESKTOP_DIR" ]]; then
  cp "$APP_DESKTOP" "$USER_DESKTOP"
  chmod 755 "$USER_DESKTOP"
  if command -v gio >/dev/null 2>&1; then
    gio set "$USER_DESKTOP" metadata::trusted true >/dev/null 2>&1 || true
  fi
  echo "==> Created desktop shortcut: $USER_DESKTOP"
fi

if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database "$APPS_DIR" >/dev/null 2>&1 || true
fi

# 8. Final check for external media tools
echo ""
echo "==> Media tool check (kept external on PATH):"
for tool in mpv ffmpeg yt-dlp deno spotdl; do
  if command -v "$tool" >/dev/null 2>&1; then
    echo "    [ok] $tool"
  else
    echo "    [missing] $tool"
  fi
done

echo ""
echo "Done! Launch $APP_NAME from your app menu, Desktop shortcut, or run:"
echo "  $INSTALL_DIR/$BIN_NAME"
