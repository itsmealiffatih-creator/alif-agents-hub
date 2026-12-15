#!/usr/bin/env bash
# Installs and symlinks alif-agents-hub into Antigravity (and optionally Claude Code / ~/.agents)
# Works on macOS, Linux, WSL, and GitHub Codespaces (as a dotfiles installer).
# Usage:
#   ./install.sh                  # Antigravity only
#   ./install.sh --all-platforms  # Antigravity + Claude Code + ~/.agents

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGY_DIR="$HOME/.gemini/config"
BACKUP_DIR="$HOME/.agents-backup-$(date +%Y%m%d-%H%M%S)"
ALL_PLATFORMS=false

for arg in "$@"; do
  case "$arg" in
    --all-platforms) ALL_PLATFORMS=true ;;
  esac
done

link_item() {
  local src="$1"
  local dst="$2"
  if [ -L "$dst" ]; then
    rm -f "$dst"
  elif [ -e "$dst" ]; then
    mkdir -p "$BACKUP_DIR"
    mv "$dst" "$BACKUP_DIR/$(basename "$dst")"
    echo "  [backup] Existing $dst -> $BACKUP_DIR/$(basename "$dst")"
  fi
  ln -s "$src" "$dst"
  echo "  [link]   $dst -> $src"
}

echo "=== Installing alif-agents-hub (Antigravity) ==="
mkdir -p "$AGY_DIR/agents" "$AGY_DIR/plugins" "$AGY_DIR/skills"

for f in "$REPO_ROOT"/agents/*.md; do
  [ -e "$f" ] || continue
  link_item "$f" "$AGY_DIR/agents/$(basename "$f")"
done

for d in "$REPO_ROOT"/plugins/*/; do
  [ -d "$d" ] || continue
  name="$(basename "$d")"
  link_item "${d%/}" "$AGY_DIR/plugins/$name"
done

for d in "$REPO_ROOT"/skills/*/; do
  [ -d "$d" ] || continue
  name="$(basename "$d")"
  link_item "${d%/}" "$AGY_DIR/skills/$name"
done

if [ ! -f "$AGY_DIR/mcp_config.json" ] && [ -f "$REPO_ROOT/mcp_config.template.json" ]; then
  cp "$REPO_ROOT/mcp_config.template.json" "$AGY_DIR/mcp_config.json"
  echo "  [init]   Created $AGY_DIR/mcp_config.json from template"
fi

if [ "$ALL_PLATFORMS" = true ]; then
  echo ""
  echo "=== Linking Cross-Platform Targets (Claude Code & ~/.agents) ==="
  mkdir -p "$HOME/.claude/agents" "$HOME/.claude/skills" "$HOME/.agents/skills"

  for f in "$REPO_ROOT"/agents/*.md; do
    [ -e "$f" ] || continue
    link_item "$f" "$HOME/.claude/agents/$(basename "$f")"
  done

  for d in "$REPO_ROOT"/skills/*/; do
    [ -d "$d" ] || continue
    name="$(basename "$d")"
    link_item "${d%/}" "$HOME/.claude/skills/$name"
    link_item "${d%/}" "$HOME/.agents/skills/$name"
  done
fi

echo ""
echo "Done! Run 'git pull' inside $REPO_ROOT anytime to sync updates."
