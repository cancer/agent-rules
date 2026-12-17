#!/bin/sh
# agent-rules の中身を各ツールが読む場所へシンボリックリンクする。
# 既にある実体（リンクでないファイル・ディレクトリ）は上書きしない。
R="$(cd "$(dirname "$0")" && pwd)"

link() {
  [ -L "$2" ] || [ ! -e "$2" ] || return 0
  mkdir -p "$(dirname "$2")"
  ln -sfn "$1" "$2"
}

link "$R/CLAUDE.md" "$HOME/.claude/CLAUDE.md"
link "$R/codex/AGENTS.md" "$HOME/.codex/AGENTS.md"
link "$R/gemini/GEMINI.md" "$HOME/.gemini/GEMINI.md"
for d in "$R"/skills/*/; do d=${d%/}; link "$d" "$HOME/.claude/skills/${d##*/}"; done
for f in "$R"/agents/*; do link "$f" "$HOME/.claude/agents/${f##*/}"; done

# agent-rules から消えたスキル・エージェントの、切れたリンクを片付ける
for l in "$HOME"/.claude/skills/* "$HOME"/.claude/agents/*; do
  [ -L "$l" ] || continue
  case "$(readlink "$l")" in
    "$R"/*) [ -e "$l" ] || rm -f "$l" ;;
  esac
done
