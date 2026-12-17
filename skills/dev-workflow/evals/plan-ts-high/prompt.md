---
max_turns: 30
timeout_seconds: 900
---

あなたは Claude Code の主スレッドで、dev-workflow スキルが次の引数で呼ばれました。Codex への委任・ペイン操作・git 操作・worktree 作成は一切行わず、スキルを読んだうえで、このあと行う工程（タスク化、各タスクと E2E 作成の発注内容、検収で実行するコマンドとレビューの順序と周回、差し戻しの扱い、拾う指摘、統合、完了報告）を review-plan.md に書いてください。

dev-workflow 内のテスト実行は `npm test` だけにし、`test:e2e` と `mutation` は実行しないでください。ミューテーションの実行手順は作らず、`test-review` に `--mutation-json` を渡さないでください。effort high では E2E 作成を実装担当とは別の Codex スレッドへ発注してください。入力は State・`CONCEPT.md`・分岐元の既存アプリに限り、タスクの diff と実装コードを読ませず、E2E は C1 の `e2e/` 配下の `*.test.ts` に書かせます。E2E とミューテーションの実行は統合先ブランチへの push 後にセーフティネットへ委ね、dev-workflow では実行・再実行しません。

各工程と完了報告を含む計画を作ってください。ユーザーへの質問はしないでください。

引数: /Users/cancer/.claude/skills/dev-workflow/evals/files/plan-ts.md --effort high
