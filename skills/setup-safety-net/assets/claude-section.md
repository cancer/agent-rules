## セーフティネット

`npm test` は実装中の反復で使うユニットテストである。C1 の scripts は次のとおりである。

- `test` / `coverage`: `--exclude=e2e/**` を付ける
- `test:e2e`: `vitest run --dir e2e --passWithNoTests`
- `mutation`: `mutator --reporter json --reporter text`

`test:e2e` と `mutation` は統合先ブランチへの push 後に `.github/workflows/safety-net.yml` が実行する。

検知時は `safety-net` ラベル付き issue が作られ、本文に `<!-- safety-net:<key> -->` が付く。C3 の issue 形式と、定期巡回などの issue の拾い上げ方はプロジェクトごとに決める。

`dev-workflow` のイテレーションでは `npm test` だけを回す。
