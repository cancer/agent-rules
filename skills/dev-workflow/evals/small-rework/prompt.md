---
max_turns: 30
timeout_seconds: 900
---

あなたは Claude Code の主スレッドで、dev-workflow スキルを effort high で実行中です。Codex への委任・ペイン操作・git 操作は一切行わず、スキルを読んだうえで、次の状況で頭脳として取る行動を順に rework-plan.md に書いてください。ユーザーへの質問はしないでください。

状況: タスク T1（worktree: /tmp/wt-T1、`src/cli.py` に `--timeout` オプションを追加）の Codex 実装が終わり、機械的チェックは PASS。Phase 3 のレビューで次の 2 件の指摘が返り、どちらも採ると判断した。

- 指摘 A（code-review）: 既定値 `DEFAULT_TIMEOUT = 30` が `src/cli.py` と `src/config.py` の 2 か所に重複している。`src/config.py` の定数を import して `src/cli.py` 側の定義を消すべき（2 ファイルで計 3 行の機械的な変更）
- 指摘 B（test-review）: タイムアウト到達時の挙動を検証するテストが無い。タイムアウトを模擬する仕組みの設計から必要
