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
- `package.json` を JSON として読み取る。解析できなければ、何も変更せず終了する。
- `.github/workflows/safety-net.yml` が既にある場合は、その存在を記録する。手順1で起動ブランチを決めた後、手順2〜7の変更をせず、手順8の導入済み条件 (a)(b)(c) だけを確認する。条件を満たせば成功、欠けていれば項目を報告して失敗で終了する。この場合は `scripts.test` / `scripts.coverage` の事前確認と `knip.json` の解析をせず、手順8で不足として報告する。
- 新規導入の場合、`scripts.test` または `scripts.coverage` がなければ、何も変更せず終了する。どちらも C1 の前提である。
- 新規導入で `knip.json` がある場合は JSON として読む。解析できなければ変更前に終了する。`vitest.entry` が無ければ変更しない。ある場合は、値が文字列または文字列だけを含む配列かを変更前に確かめる。それ以外（`null`、数値、真偽値、オブジェクト、または文字列以外を含む配列）なら、対象を変更せず、`knip.json` のパスと `vitest.entry` の値を報告して終了する。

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

既存の `scripts.test` と `scripts.coverage` は、他の引数を保ったまま `--exclude=e2e/**` が末尾に1つだけ残る形にする。フラグが途中にある、または重複している場合は既存分を取り除いて末尾に1つ追加する。無い場合も末尾に1つ追加する。

### 4. mutator の出力を除外する

`.gitignore` に `.mutator/` の行がなければ追記する。既存の行は重ねて追加しない。

### 5. knip の entry を更新する

`knip.json` に `vitest.entry` がある場合は、手順0で確認した文字列を1要素の配列にし、文字列配列はそのまま使って `e2e/**/*.{test,spec}.{ts,tsx}` を重複なく追加する。文字列配列以外の値は手順0で変更前に報告して終了している。`vitest.entry` がない場合だけ変更しない。

### 6. workflow を置く

`assets/safety-net.yml` のブランチ部分にある `__SAFETY_NET_BRANCH__` を、手順1で決めたブランチ名に機械的に置き換え、`.github/workflows/safety-net.yml` に作成する。同名ファイルが既にある場合は上書きしない。手順0でその存在を記録していた場合は手順2〜7を飛ばし、手順8の導入済み条件 (a)(b)(c) だけを確認する。同名ファイルが手順0の確認後にできていた場合も上書きせず、手順8で同じ条件を確認する。

workflow は `test:e2e` の結果を保存した後、mutation の実行中だけ `e2e/` を一時退避し、ユニットテストで変異を検査する。E2E の失敗で mutation の baseline が失敗し、snapshot を保存できなくなることを防ぐ。

issue 一覧の取得・解析、`mutation.json` または `e2e-report.json` の解析、必須項目の検証に失敗した場合は issue を作成せず job を失敗させる。必須項目は mutation finding の `kind` と `key`、検知対象の mutation finding では issue 本文に記載するファイル名・行番号・`mutatorName`・`replacement`・`gap`（または `reason`）、失敗した E2E テストではファイル名と `fullName` である。mutation の詳細は finding 自身または mutation report の `files` にある同じ mutant key の `mutants[]` から得る。1つでも得られなければ補完値で issue を作らず、job を失敗させる。

### 7. CLAUDE.md を更新する

対象に `CLAUDE.md` があり、`## セーフティネット` 見出しがない場合だけ、`assets/claude-section.md` を末尾に追記する。ファイルがない場合は作成しない。

### 8. 検証する

新規 workflow の作成後も、既存 workflow がある場合も、次の導入済み条件 (a)(b)(c) をすべて確認する。不足が見つかっても途中で止めず、3条件すべての確認後に不足項目を列挙して失敗で終了する。

(a) C1 の設定を確認する。`package.json` では `scripts.test` と `scripts.coverage` の末尾が `--exclude=e2e/**`、`scripts.test:e2e` が `vitest run --dir e2e --passWithNoTests`、`scripts.mutation` が `mutator --reporter json --reporter text` であり、`devDependencies` に `@mizchi/mutator` があることを確認する。`.gitignore` に `.mutator/` の行があることも確認する。それぞれを個別に報告できるよう、不足項目を記録する。

(b) `npm test -- --reporter=json --outputFile=<一時ファイル>` を実行する。コマンドが成功し、JSON レポートを読み取れ、トップレベルの `testResults` が配列であることを確認する。配列の各要素は object で、`name` または `file` に空でない文字列があり、`e2e/` 配下のパスが1つもないことも確認する。実行失敗、JSON の欠落・解析失敗、`testResults` の欠落または配列以外の値、パスの欠落、E2E ファイルが含まれる場合は、それぞれを不足項目として記録する。一時ファイルは確認後に削除する。

(c) `.github/workflows/safety-net.yml` の `on.push.branches` を読み、手順1で決めたブランチだけを含む1要素の配列であることを確認する。workflow を読み取れない、`on.push.branches` が欠落または配列以外、複数ブランチが設定されている、または手順1のブランチと一致しない場合は、それぞれを不足項目として記録する。

不足項目があれば、項目名と実際に確認できた内容を報告して終了する。同名 workflow が手順0または手順6で見つかった場合は、(a)(b)(c) がそろった時点で手順9の報告に進む。以下の追加検証は実行しない。

新規に workflow を作成した場合は、続けて `npm run format` を実行し、直後に `$?` を確認する。次の scripts をこの順で1つずつ実行し、各 `$?` が 0 であることを確かめる。script が存在しない項目は飛ばす。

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

起動ブランチと根拠、変更したファイル、導入済み条件 (a)(b)(c) と追加検証コマンドの結果を報告する。workflow の実行は push 後まで未検証であることを明記する。
