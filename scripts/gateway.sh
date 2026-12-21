#!/bin/sh
# Starts the 1MCP gateway with the credentials from its environment file.
#
# The file lives outside the repository, next to the gateway's own folder, and is
# meant to be owner-only. Copy .env.example there and fill it in.
set -eu

env_file=${ONE_MCP_ENV_FILE:-"${XDG_CONFIG_HOME:-$HOME/.config}/1mcp/env"}

if [ ! -r "$env_file" ]; then
  printf 'gateway: cannot read %s (copy .env.example there and fill it in)\n' "$env_file" >&2
  exit 1
fi

set -a
. "$env_file"
set +a

exec 1mcp serve "$@"
