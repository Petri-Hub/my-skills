#!/bin/sh
set -eu

repo=$(CDPATH= cd "$(dirname "$0")/.." && pwd -P)
opencode_config=${XDG_CONFIG_HOME:-"$HOME/.config"}/opencode
antigravity_config="$HOME/.gemini/config"
kiro_config="$HOME/.kiro"
copilot_config=${COPILOT_HOME:-"$HOME/.copilot"}
gateway_config=${XDG_CONFIG_HOME:-"$HOME/.config"}/1mcp
local_bin="$HOME/.local/bin"
systemd_user=${XDG_CONFIG_HOME:-"$HOME/.config"}/systemd/user
mkdir -p "$HOME/.codex/skills" "$HOME/.claude/skills" "$opencode_config/skills" "$antigravity_config/skills" "$kiro_config/steering" "$kiro_config/skills" "$copilot_config/skills" "$gateway_config" "$local_bin" "$systemd_user"

# Remove the links this repository created, so a skill that moved or was deleted
# heals on the next run instead of leaving a dead link behind.
unlink_repo_link() {
  [ -L "$1" ] || return 0

  case "$(readlink "$1")" in
    "$repo" | "$repo"/*) rm -f "$1" ;;
  esac
}

link_path() {
  if [ -e "$2" ] || [ -L "$2" ]; then
    printf 'Cannot link %s: path already exists\n' "$2" >&2
    return 1
  fi

  ln -s "$1" "$2"
}

for dir in "$HOME/.codex/skills" "$HOME/.claude/skills" "$opencode_config/skills" "$antigravity_config/skills" "$kiro_config/skills" "$copilot_config/skills"; do
  for link in "$dir"/*; do
    unlink_repo_link "$link"
  done
done

for file in "$HOME/.codex/AGENTS.md" "$HOME/.claude/CLAUDE.md" "$opencode_config/AGENTS.md" "$antigravity_config/AGENTS.md"; do
  unlink_repo_link "$file"
  link_path "$repo/instructions/AGENTS.md" "$file"
done

for skill_dir in "$repo"/skills/*/; do
  [ -f "${skill_dir}SKILL.md" ] || continue
  skill=$(basename "$skill_dir")

  for skills_dir in "$HOME/.codex/skills" "$HOME/.claude/skills" "$opencode_config/skills" "$antigravity_config/skills" "$kiro_config/skills" "$copilot_config/skills"; do
    link_path "$skill_dir" "$skills_dir/$skill"
  done
done

# Link AGENTS.md to Kiro steering directory
unlink_repo_link "$kiro_config/steering/AGENTS.md"
link_path "$repo/instructions/AGENTS.md" "$kiro_config/steering/AGENTS.md"

# Link the MCP server definitions to where the 1MCP gateway reads them
unlink_repo_link "$gateway_config/mcp.json"
link_path "$repo/mcps/mcp.json" "$gateway_config/mcp.json"

# Put the sandbox wrapper on the PATH the gateway starts servers with
unlink_repo_link "$local_bin/sandbox"
link_path "$repo/scripts/sandbox.sh" "$local_bin/sandbox"

# Link the gateway wrapper and its service, so systemd can start the gateway
unlink_repo_link "$local_bin/1mcp-gateway"
link_path "$repo/scripts/gateway.sh" "$local_bin/1mcp-gateway"
unlink_repo_link "$systemd_user/1mcp.service"
link_path "$repo/mcps/1mcp.service" "$systemd_user/1mcp.service"

if command -v systemctl >/dev/null; then
  systemctl --user daemon-reload || true
fi
