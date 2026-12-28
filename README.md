# Lift Speed

A live GTK speed slider for comparing a Logitech Lift with a wired G502 HERO on Ubuntu X11. The 3× mark comes from one pair of equal-distance drags, about 3,044 G502 counts to 1,016 Lift counts. It is an estimate for this setup. The slider changes desktop pointer scaling without writing hardware DPI.

## Install

On Ubuntu with an Xorg session, install dependencies with `sudo apt install python3-gi gir1.2-gtk-3.0 xinput coreutils`. Run `./install.sh` as your desktop user. Search for **Lift Speed** in the application menu.

The login helper checks Linux input device listings. It sets 3× at login and when the receiver reappears. Drag from 0.5× to 5.5× to experiment. Closing the window keeps your choice until login or reconnection. Original selects 1×. Undo returns to the value at window opening.

The target is a single Logitech USB Receiver Mouse with USB ID 046d:c548. Scaling applies to all mice sharing that pointer. The wired G502 is separate. This tool skips ambiguous matches and requires X11. Games using raw input may ignore scaling.

## Remove

Delete `~/.config/autostart/lift-speed.desktop`, `~/.local/share/applications/lift-speed.desktop` and `~/.local/bin/lift-speed`, then sign out and back in.
