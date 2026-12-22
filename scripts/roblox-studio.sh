#!/bin/sh
# Starts Roblox Studio's built-in MCP server (stdio) on Linux, where Studio runs
# through the Vinegar Flatpak. It exits when Studio is closed, and the gateway
# starts it again until Studio is open.
#
# Lemon Pairing keeps its own copy at ~/.local/bin/roblox-studio-mcp, so a fix here
# belongs there too: https://github.com/Petri-Hub/lemon-pairing
#
# StudioMCP.exe has to run inside the sandbox of the running Studio: a second
# sandbox has its own /tmp, so it would start a second wineserver on the same
# prefix and never reach Studio.
set -eu

data="$HOME/.var/app/org.vinegarhq.Vinegar/data/vinegar"

# Pick the sandbox that runs Studio itself. A closed or crashed Studio can leave its
# sandbox behind (a lingering StudioMCP.exe keeps it alive), and `flatpak ps` lists
# instances in no useful order, so taking the first one can land in a dead sandbox.
instance=
for candidate in $(flatpak ps --columns=instance,application |
  awk '$2 == "org.vinegarhq.Vinegar" { print $1 }'); do
  if flatpak enter "$candidate" sh -c 'cat /proc/[0-9]*/cmdline 2>/dev/null' |
    tr '\0' '\n' | grep -q 'RobloxStudioBeta\.exe$'; then
    instance=$candidate
    break
  fi
done
if [ -z "$instance" ]; then
  echo 'roblox-studio: open Roblox Studio in Vinegar first' >&2
  exit 1
fi

# Studio updates change the version directory, so look it up on every start.
exe=$(ls -t "$data"/versions/*/StudioMCP.exe | head -n 1)

# The WINE* variables unset here are private to the Studio process and break a new one.
exec flatpak enter "$instance" env \
  -u WINESERVERSOCKET -u WINELOADERNOEXEC -u WINEPRELOADRESERVE \
  WINEPREFIX="$data/prefixes/studio" WINEDEBUG=-all \
  "$data/kombucha/bin/wine" "$exe" "$@"
