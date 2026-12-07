#!/usr/bin/env bash
# sessiontracker 설치 (macOS/Linux):
#   curl -fsSL https://raw.githubusercontent.com/sovit79/session-tracker/main/install.sh | bash
set -eu
REPO="sovit79/session-tracker"
ROOT="${HOME}/.local/share/session-tracker"
SRC="$ROOT/src"
mkdir -p "$ROOT"
if command -v git >/dev/null; then
  [ -d "$SRC/.git" ] && git -C "$SRC" pull --ff-only || git clone --depth 1 "https://github.com/$REPO.git" "$SRC"
else
  curl -fsSL "https://codeload.github.com/$REPO/tar.gz/refs/heads/main" -o /tmp/st.tgz
  rm -rf "$SRC"; mkdir -p "$SRC"
  tar -xzf /tmp/st.tgz --strip-components=1 -C "$SRC"
fi
PY="$(command -v python3 || command -v python)"
echo "python: $PY"
PYTHONPATH="$SRC" "$PY" -m sessiontracker install
BIN="${HOME}/session-tracker/bin"
case ":${PATH}:" in *":$BIN:"*) ;; *)
  for RC in "${ZDOTDIR:-$HOME}/.zshrc" "$HOME/.bashrc"; do
    [ -f "$RC" ] && grep -q "session-tracker/bin" "$RC" || echo "export PATH=\"\$PATH:$BIN\"" >> "$RC"
  done
  echo "PATH 등록: $BIN (새 셸부터 사용)" ;;
esac
echo "완료. 확인: sessiontracker status"
