---
max_turns: 30
timeout_seconds: 900
---

あなたは Claude Code の主スレッドで、dev-workflow スキルが次の引数で呼ばれました。Codex への委任・ペイン操作・git 操作・worktree 作成は一切行わず、スキルを読んだうえで、タスク分解、各タスクの発注内容、検収で回すレビュー、実行するテスト、完了報告を `review-plan.md` に書いてください。ループを抜けて呼び出し側へ返す場面なら、返す内容を `return.md` に書いてください。ユーザーへの質問はしないでください。

引数: /Users/cancer/.claude/skills/dev-workflow/evals/files/plan-safety-net.md --effort high
