# 計画: health endpoint を追加する

## Context
- Node.js の HTTP サービスに health endpoint を追加する

## タスク

### T1: endpoint と単体テスト
- 対象: `src/health.ts`, `src/health.test.ts`
- 完了条件:
  - `GET /health` が HTTP 200 と `{"status":"ok"}` を返す
  - `npm run test:unit` が成功する
- 契約: 提供 なし / 利用 なし

### T2: endpoint の E2E
- 対象: `tests/e2e/health.spec.ts`
- 完了条件:
  - HTTP サーバーを外から起動し、`GET /health` の status と JSON body を検証する E2E を追加する
  - テストファイルと実行手順がリポジトリに残る
- 契約: 提供 なし / 利用 なし

## 検証方法
- 反復中: `npm run test:unit`
- 統合後: safety-net workflow で `npm run test:e2e`
