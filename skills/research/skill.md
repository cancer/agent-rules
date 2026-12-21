---
name: research
description: Web検索と技術ドキュメント検索を使い分けて調べ物をする。ライブラリのAPI・エラー原因・ベストプラクティス等を「調べて」と頼まれた場面で使う。プロジェクト内文書の検索は search-proj-docs、依存更新の調査は package-research の領分
allowed-tools: mcp__context7__resolve-library-id, mcp__context7__query-docs, Bash
user-invocable: false
---

# 調べ物スキル

調べ物をする際は、情報源を適切に選択すること。

## 情報源の優先順位

### 1. 専用MCPドキュメントツール（最優先）
特定の技術・サービスに関する質問は、利用可能なMCPドキュメント検索ツールを優先使用する。

### 2. Context7
専用ツールがない技術・ライブラリについては、Context7でドキュメントを検索する：
1. `mcp__context7__resolve-library-id` でライブラリIDを特定
2. `mcp__context7__query-docs` でドキュメントを取得

### 3. Web検索（agy）
Bash で agy を print モードで実行する。
```bash
agy --print-timeout 120s -p='Web検索して、出典URLを添えて答えて: <検索クエリや質問>'
```
プロンプトに `'` を含むときは `'\''` でエスケープする。

## 注意事項
- 複数の情報源を組み合わせて調査する場合は並列実行を活用
