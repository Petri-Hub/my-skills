#!/usr/bin/env bash
# Runs a command inside a bubblewrap sandbox: a read-only system, an empty home,
# its own process namespace, and only the folders its runtime needs.
#
# Usage: sandbox [--no-net] [--ro PATH] [--rw PATH] PROFILE COMMAND [ARGS...]
#
# PROFILE says which runtime the command needs:
#   node  node and npx (the nvm default version when nvm is installed), plus a writable npm cache
#   uv    uv and uvx, plus writable uv cache and Python folders
#   none  nothing extra; add what it needs with --ro and --rw
set -euo pipefail

die() { printf 'sandbox: %s\n' "$1" >&2; exit 2; }

network=(--share-net)
mounts=()
runtime_path=()

need() { command -v "$1" >/dev/null || die "'$1' is not installed or not on PATH"; }

# Lets mcp.json write ~/folder instead of a path tied to one machine.
expand() {
  case $1 in
    "~") printf '%s' "$HOME" ;;
    "~/"*) printf '%s/%s' "$HOME" "${1#\~/}" ;;
    *) printf '%s' "$1" ;;
  esac
}

share_ro() {
  local path
  path=$(expand "$1")
  [ -e "$path" ] || die "--ro path does not exist: $path"
  mounts+=(--ro-bind "$path" "$path")
}

share_rw() {
  local path
  path=$(expand "$1")
  mkdir -p "$path"
  mounts+=(--bind "$path" "$path")
}

# Prefers the nvm default Node, so the sandbox does not depend on whichever node is first on the PATH.
node_prefix() {
  local nvm_dir=${NVM_DIR:-$HOME/.nvm} wanted dir node
  if [ -r "$nvm_dir/alias/default" ]; then
    wanted=$(<"$nvm_dir/alias/default")
    for dir in "$nvm_dir"/versions/node/v"${wanted#v}"*; do
      [ -x "$dir/bin/node" ] && { printf '%s' "$dir"; return; }
    done
  fi
  need node
  node=$(readlink -f "$(command -v node)")
  printf '%s' "${node%/bin/node}"
}

use_node() {
  local prefix
  prefix=$(node_prefix)
  mkdir -p "$HOME/.npm"
  [ "$prefix" = /usr ] || mounts+=(--ro-bind "$prefix" "$prefix")
  mounts+=(--bind "$HOME/.npm" "$HOME/.npm")
  runtime_path+=("$prefix/bin")
}

use_uv() {
  need uv
  need uvx
  local uv uvx
  uv=$(command -v uv)
  uvx=$(command -v uvx)
  mkdir -p "$HOME/.cache/uv" "$HOME/.local/share/uv"
  mounts+=(--ro-bind "$uv" "$uv" --ro-bind "$uvx" "$uvx")
  mounts+=(--bind "$HOME/.cache/uv" "$HOME/.cache/uv" --bind "$HOME/.local/share/uv" "$HOME/.local/share/uv")
  runtime_path+=("$(dirname "$uv")")
}

need bwrap

while [ $# -gt 0 ]; do
  case $1 in
    --no-net) network=() ;;
    --ro) [ $# -ge 2 ] || die "--ro needs a path"; share_ro "$2"; shift ;;
    --rw) [ $# -ge 2 ] || die "--rw needs a path"; share_rw "$2"; shift ;;
    -*) die "unknown option '$1'" ;;
    *) break ;;
  esac
  shift
done

[ $# -ge 2 ] || die "usage: sandbox [--no-net] [--ro PATH] [--rw PATH] PROFILE COMMAND [ARGS...]"
profile=$1
shift

case $profile in
  node) use_node ;;
  uv) use_uv ;;
  none) ;;
  *) die "unknown profile '$profile' (use node, uv or none)" ;;
esac

runtime_path+=(/usr/bin /bin)
PATH=$(IFS=:; printf '%s' "${runtime_path[*]}")
export PATH

# The system, read-only. /bin, /lib and /lib64 are links into /usr on this layout.
system=(--ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib)
if [ -e /lib64 ]; then
  system+=(--symlink usr/lib64 /lib64)
fi

# Only the config files that DNS and HTTPS need; the rest of /etc does not exist inside.
etc=(
  --ro-bind-try /etc/resolv.conf /etc/resolv.conf
  --ro-bind-try /etc/hosts /etc/hosts
  --ro-bind-try /etc/nsswitch.conf /etc/nsswitch.conf
  --ro-bind-try /etc/ssl /etc/ssl
  --ro-bind-try /etc/ca-certificates /etc/ca-certificates
)

# bwrap applies the options in order: home is emptied first, then the runtime folders are mounted inside it.
exec bwrap \
  "${system[@]}" "${etc[@]}" \
  --proc /proc --dev /dev --tmpfs /tmp --tmpfs "$HOME" \
  "${mounts[@]}" \
  --chdir /tmp \
  --unshare-all "${network[@]}" --die-with-parent --new-session \
  "$@"
