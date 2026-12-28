#!/bin/sh
set -eu
cd "$(dirname "$0")"
bin="$HOME/.local/bin/lift-speed"
apps="$HOME/.local/share/applications"
auto="$HOME/.config/autostart"
mkdir -p "$(dirname "$bin")" "$apps" "$auto"
install -m755 lift-speed.py "$bin"
entry() {
cat <<EOF
[Desktop Entry]
Type=Application
Name=$1
Exec="$bin" $2
Icon=input-mouse
Terminal=false
Categories=Settings;Utility;
Keywords=Logitech;Lift;G502;Mouse;Speed;
EOF
}
entry "Lift Speed" "" > "$apps/lift-speed.desktop"
entry "Lift Speed Default" "--watch" > "$auto/lift-speed.desktop"
nohup "$bin" --watch </dev/null >/dev/null 2>&1 &
