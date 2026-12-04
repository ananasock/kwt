#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
packages=(
  'xvfb=2:21.1.12-1ubuntu1.9'
  'xauth=1:1.1.2-1build1'
  'python3-pil=10.2.0-1ubuntu1.5'
  'python3-numpy=1:1.26.4+ds-6ubuntu1'
)
missing=()
for spec in "${packages[@]}"; do
  installed=$(dpkg-query -W -f='${Status}=${Version}' "${spec%%=*}" 2>/dev/null || true)
  [[ $installed == "install ok installed=${spec#*=}" ]] || missing+=("$spec")
done
if (( ${#missing[@]} )); then
  . /etc/os-release
  [[ $ID == ubuntu && $VERSION_CODENAME == noble ]] || { echo 'Render setup requires Ubuntu Noble.' >&2; exit 1; }
  cache="$PWD/work/render-deps"
  mkdir -p "$cache"/{lists,archives}/partial
  cat >"$cache/ubuntu.list" <<'EOF'
deb [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://archive.ubuntu.com/ubuntu noble main universe
deb [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://archive.ubuntu.com/ubuntu noble-updates main universe
EOF
  # Xvfb invokes /usr/bin/xkbcomp by absolute path; use the project's sandbox package database.
  apt_opts=(-o "Dir::Etc::sourcelist=$cache/ubuntu.list" -o Dir::Etc::sourceparts=-
            -o "Dir::State::lists=$cache/lists" -o "Dir::Cache::archives=$cache/archives"
            -o Acquire::Languages=none)
  apt-get "${apt_opts[@]}" update
  DEBIAN_FRONTEND=noninteractive apt-get "${apt_opts[@]}" -y --no-remove --no-install-recommends install "${missing[@]}"
fi
python3 -c 'import numpy; from PIL import Image'
xvfb-run -a true
