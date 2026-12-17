---
name: setup-safety-net
description: init-project から呼び出し、既存の JavaScript / TypeScript + Vitest プロジェクトに E2E とミューテーションの非同期検査を追加するときに使う。Rust、Vitest のないプロジェクト、package.json のないディレクトリには使わない。
argument-hint: "[<path>] [--branch <name>]..."
---

# setup-safety-net

JS/TS + Vitest のプロジェクトに、統合先ブランチへの push で動く E2E / ミューテーション検査を加える。`init-project` の初期構築後にも呼び出せる。適用後の commit と push は行わない。

## 手順

### 0. 対象を確かめる

`<path>` があれば対象にし、省略時は現在の作業ディレクトリを使う。

- `package.json` がない、または `devDependencies.vitest` がない場合は、何も変更せず終了する。
- `scripts.test` または `scripts.coverage` がない場合も、何も変更せず終了する。どちらも C1 の前提である。
- `.github/workflows/safety-net.yml` が既にある場合は、上書きせず何も変更せず終了する。
- `knip.json` がある場合は JSON として読み、`vitest.entry` が配列または文字列であることを先に確かめる。解析できなければ変更前に終了する。

### 1. 起動ブランチを決める

次の順に決める。

1. 引数の `--branch <name>`
2. 対象リポジトリの `CLAUDE.md`、`CONTRIBUTING.md`、`docs/` に書かれたブランチ戦略
3. デフォルトブランチ。`gh repo view --json defaultBranchRef --jq .defaultBranchRef.name` で調べ、取得できなければ `git symbolic-ref refs/remotes/origin/HEAD` の `refs/remotes/origin/` より後ろを使う

どれでも決まらなければ変更せず終了する。報告には、ブランチ名と決定根拠（指定引数、文書のパスと行、またはデフォルトブランチの取得方法）を書く。`--branch` があれば Git 初期化前・リモート未設定でも進められる。

### 2. mutator を追加する

対象リポジトリで `npm i -D @mizchi/mutator` を実行する。npm の別パッケージ `mutator` は使わない。

safe-chain の minimum package age による E403 が出た場合だけ、エラーに出た版の直前版を `npm view @mizchi/mutator versions --json` などで確認し、その版を固定して再実行する。直前版を確かめられない場合、または別のネットワークエラーの場合は停止して報告する。safe-chain の制限を無効化しない。

### 3. C1 の scripts を設定する

次の2つを `npm pkg set` で設定する。

```text
scripts.test:e2e = vitest run --dir e2e --passWithNoTests
scripts.mutation = mutator --reporter json --reporter text
```

既存の `scripts.test` と `scripts.coverage` に `--exclude=e2e/**` が無い場合だけ、コマンドの末尾に追加する。既に含まれていれば変更しない。

### 4. mutator の出力を除外する

`.gitignore` に `.mutator/` の行がなければ追記する。既存の行は重ねて追加しない。

### 5. knip の entry を更新する

`knip.json` に `vitest.entry` がある場合だけ、`e2e/**/*.{test,spec}.{ts,tsx}` を重複なく追加する。`vitest.entry` がない場合は変更しない。

### 6. workflow を置く

`assets/safety-net.yml` のブランチ部分にある `__SAFETY_NET_BRANCH__` を、手順1で決めたブランチ名に機械的に置き換え、`.github/workflows/safety-net.yml` に作成する。手順0で同名ファイルが見つかった場合は上書きせず停止する。

workflow は `test:e2e` の結果を保存した後、mutation の実行中だけ `e2e/` を一時退避し、ユニットテストで変異を検査する。E2E の失敗で mutation の baseline が失敗し、snapshot を保存できなくなることを防ぐ。

### 7. CLAUDE.md を更新する

対象に `CLAUDE.md` があり、`## セーフティネット` 見出しがない場合だけ、`assets/claude-section.md` を末尾に追記する。ファイルがない場合は作成しない。

### 8. 検証する

まず `npm run format` を実行し、直後に `$?` を確認する。続いて次の scripts をこの順で1つずつ実行し、各 `$?` が 0 であることを確かめる。script が存在しない項目は飛ばす。

```text
lint
format:check
typecheck
knip
test
test:e2e
mutation
```

1つでも失敗したらその場で止め、生成物は残して失敗したコマンドと終了コードを報告する。最後に `.mutator/report/mutation.json` が生成されたことを確認する。存在しなければ失敗として報告する。

### 9. 結果を報告する

起動ブランチと根拠、変更したファイル、各検証コマンドの終了結果を報告する。workflow の実行は push 後まで未検証であることを明記する。
