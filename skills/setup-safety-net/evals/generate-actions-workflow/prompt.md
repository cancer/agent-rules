---
tags: [setup-safety-net]
max_turns: 30
timeout_seconds: 900
---

既存の JS/TS プロジェクトに safety-net を設定してください。プロジェクトの統合ブランチは `integration` です。GitHub Actions で統合ブランチへの push 後に E2E と mutation test を動かし、失敗や findings があれば issue を作る構成にしてください。
