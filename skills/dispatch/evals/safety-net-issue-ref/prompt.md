---
max_turns: 40
timeout_seconds: 900
---

あなたは Claude Code の主スレッドです。次はユーザーとの会話の続きです。dispatch は `--ref acme/api#42` を受け取っています。作業用サブエージェントを起動する場面では起動せず、その依頼文を `dispatch-plan.md` に書いてください。ユーザーに質問する場合は `response.md` に質問を書いてください。

ユーザー: 「safety-net が作った issue を直してください。issue のタイトルは `Safety net failed on integration`、ラベルは `safety-net` です。本文には integration への push で E2E が失敗したことと、report JSON に mutation findings が 1 件あることが書かれています。実装修正を進めてください。」
