## セーフティネット

`npm test` は実装中の反復で使うユニットテストである。E2E と mutation の npm scripts は次のとおりである。

- `test` / `coverage`: `--exclude=e2e/**` を付ける
- `test:e2e`: `vitest run --dir e2e --passWithNoTests`
- `mutation`: `mutator --reporter json --reporter text`

`test:e2e` と `mutation` は統合先ブランチへの push 後に `.github/workflows/safety-net.yml` が実行する。

検知時は `safety-net` ラベル付き issue が作られる。タイトルは `safety-net: <短縮SHA> で不具合を検知（mutation <n> / E2E <m>）` とする。本文にはブランチ・SHA・run URL、E2E の key・テスト名・メッセージ抜粋、mutation の key・ファイル:行・mutatorName・replacement・kind・gap、再現手順（`npm run test:e2e`、`npx mutator --only <key>`）、各 key の `<!-- safety-net:<key> -->` を含める。定期巡回などの issue の拾い上げ方はプロジェクトごとに決める。

`dev-workflow` のイテレーションでは `npm test` だけを回す。
