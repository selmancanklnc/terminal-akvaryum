#!/bin/sh
# terminal-akvaryum kurulumu (macOS ve Linux)
#   curl -fsSL https://raw.githubusercontent.com/selmancanklnc/terminal-akvaryum/main/kur.sh | sh
set -eu

REPO="selmancanklnc/terminal-akvaryum"

bilgi() { printf '\033[36m→\033[0m %s\n' "$*"; }

if ! command -v uv >/dev/null 2>&1; then
  bilgi "uv (Python paket yöneticisi) kuruluyor…"
  curl -LsSf https://astral.sh/uv/install.sh | sh
  PATH="$HOME/.local/bin:$PATH"
  export PATH
fi

# Prefer the released wheel: no git needed. Fall back to the main branch.
URL=$(curl -fsSL "https://api.github.com/repos/$REPO/releases/latest" 2>/dev/null \
  | grep -o '"browser_download_url": *"[^"]*\.whl"' | head -n 1 | sed 's/.*"\(https[^"]*\)"$/\1/') || URL=""
if [ -z "$URL" ]; then
  URL="git+https://github.com/$REPO"
fi

bilgi "terminal-akvaryum kuruluyor…"
uv tool install --force "terminal-akvaryum @ $URL"
uv tool update-shell >/dev/null 2>&1 || true

printf '\n\033[32m✓\033[0m Kurulum tamam. Yeni bir terminal aç ve şunu yaz:\n\n    terminal-akvaryum\n\n'
printf 'Yardım: terminal-akvaryum -h   ·   Kaldırmak: terminal-akvaryum kaldir\n'
