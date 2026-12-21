#!/bin/sh
# Starts the MCPProxy gateway with the credentials from its environment file.
#
# The gateway writes to its own configuration, including an API key, so it gets a
# private copy of mcps/mcp.json instead of a link into this public repository. The
# copy is replaced on every start: change a server in the repository, then restart.
#
# The environment file lives outside the repository and is meant to be owner-only.
# Copy .env.example there and fill it in.
set -eu
umask 077

repo=$(CDPATH= cd "$(dirname "$(readlink -f "$0")")/.." && pwd -P)
home="$HOME/.mcpproxy"
env_file=${MCPPROXY_ENV_FILE:-"$home/env"}

if [ ! -r "$env_file" ]; then
  printf 'gateway: cannot read %s (copy .env.example there and fill it in)\n' "$env_file" >&2
  exit 1
fi

set -a
. "$env_file"
set +a

cp "$repo/mcps/mcp.json" "$home/mcp_config.json"

# Versions change on purpose, through the upgrade-mcps skill.
export MCPPROXY_DISABLE_AUTO_UPDATE=true

exec mcpproxy serve "$@"
