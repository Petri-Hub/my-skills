#!/bin/sh
set -eu

repo=$(CDPATH= cd "$(dirname "$0")/.." && pwd -P)
config_home=${XDG_CONFIG_HOME:-"$HOME/.config"}
copilot_config=${COPILOT_HOME:-"$HOME/.copilot"}
vibe_config=${VIBE_HOME:-"$HOME/.vibe"}
local_bin="$HOME/.local/bin"
mkdir -p "$local_bin"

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

# Give one agent the instructions, at the file it reads them from, and every skill.
link_agent() {
  instructions_file=$1
  skills_dir=$2
  mkdir -p "$(dirname "$instructions_file")" "$skills_dir"

  unlink_repo_link "$instructions_file"
  link_path "$repo/instructions/AGENTS.md" "$instructions_file"

  for link in "$skills_dir"/*; do
    unlink_repo_link "$link"
  done

  for skill_dir in "$repo"/skills/*/; do
    [ -f "${skill_dir}SKILL.md" ] || continue
    link_path "$skill_dir" "$skills_dir/$(basename "$skill_dir")"
  done
}

link_agent "$HOME/.gemini/config/AGENTS.md" "$HOME/.gemini/config/skills"
link_agent "$HOME/.claude/CLAUDE.md" "$HOME/.claude/skills"
link_agent "$HOME/.codex/AGENTS.md" "$HOME/.codex/skills"
link_agent "$config_home/devin/AGENTS.md" "$config_home/devin/skills"
link_agent "$copilot_config/copilot-instructions.md" "$copilot_config/skills"
link_agent "$config_home/kilo/AGENTS.md" "$HOME/.kilo/skills"
link_agent "$HOME/.kiro/steering/AGENTS.md" "$HOME/.kiro/skills"
link_agent "$vibe_config/AGENTS.md" "$vibe_config/skills"
link_agent "$config_home/opencode/AGENTS.md" "$config_home/opencode/skills"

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
