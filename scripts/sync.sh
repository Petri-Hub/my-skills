#!/bin/sh
set -eu

repo=$(CDPATH= cd "$(dirname "$0")/.." && pwd -P)
opencode_config=${XDG_CONFIG_HOME:-"$HOME/.config"}/opencode
antigravity_config="$HOME/.gemini/config"
kiro_config="$HOME/.kiro"
copilot_config=${COPILOT_HOME:-"$HOME/.copilot"}
local_bin="$HOME/.local/bin"
mkdir -p "$HOME/.codex/skills" "$HOME/.claude/skills" "$opencode_config/skills" "$antigravity_config/skills" "$kiro_config/steering" "$kiro_config/skills" "$copilot_config/skills" "$local_bin"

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

# Put the sandbox wrapper on the PATH the gateway starts servers with
unlink_repo_link "$local_bin/sandbox"
link_path "$repo/scripts/sandbox.sh" "$local_bin/sandbox"

# Put the Roblox Studio launcher on the PATH the gateway starts servers with
unlink_repo_link "$local_bin/roblox-studio"
link_path "$repo/scripts/roblox-studio.sh" "$local_bin/roblox-studio"

# Put the gateway wrapper on the PATH
unlink_repo_link "$local_bin/mcpproxy-gateway"
link_path "$repo/scripts/gateway.sh" "$local_bin/mcpproxy-gateway"

# Start Chromium and Electron apps with their controls visible to computer use
"$repo/scripts/accessibility.sh"
