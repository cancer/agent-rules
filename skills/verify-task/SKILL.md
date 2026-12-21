---
name: verify-task
description: Jev の回答を機械集約し、計画の命題（p*）を満たしているかを検証する。品質レビューはしない。サブエージェントの作業を受け取った場面で使う。原則ベースの品質レビューは code-review の領分
argument-hint: <指示内容> <worktreeパスまたはブランチ名> [base]
allowed-tools: Bash, Read, Glob, Grep
user-invocable: false
---

ワーカーの成果物が計画の命題（p*）を満たしているかを検証する。品質レビューは行わない。

## 引数

$ARGUMENTS

引数から以下を特定する：
- **指示内容**: ワーカーに何を依頼したか
- **worktreeパスまたはブランチ名**: ワーカーの作業場所
- **base**（任意）: 比較基準のコミットまたはブランチ。省略時は `git merge-base <デフォルトブランチ> HEAD`

**このスキルはどのモデルで実行するかを判断しない。** 実行エンジンと推論量の選択は呼び出し側の責務である（`dev-workflow` は `delegate-to-codex` 経由でこのスキルを Codex に実行させる）。ここに書くのは手順だけとする。

## 判定対象

判定するのは、`propositions.json` に記録された各 p* が差分で満たされているかだけである。`propositions.json` が無い場合は、命題を作らず、判定不能として止める。挙動の確認は E2E、テストの保証は `test-review` の領分である。

**機械的チェック（lint / 型検査 / テスト実行）はこのスキルの範囲外である。** 呼び出し側が実行する。結果が渡されても判定材料にしない。

## 前提条件

- Jev API キーが macOS キーチェーンに `typesafe-api-key` として登録されていること。登録する場合は `security add-generic-password -a "$USER" -s typesafe-api-key -w '<キー>'` を使う
- Jev API へのネットワーク接続が必要

## 検証手順

引数を正規化し、以下の3段階を1回の実行で行う。最終レポートは日本語で出力する。

### 1. 準備

1. `references/prepare.md` を読み、その手順に従う
2. 作業ディレクトリは対象 worktree 直下の `.claude/verify-task/` に固定する（無ければ作る。`mktemp` は使わない）。場所を固定するのは、周回をまたいで同じ命題を使い続けるためである
3. 指示内容・worktree パスまたはブランチ・base を引数から確定する。base は呼び出し側の指定を使い、指定が無ければ `git merge-base <デフォルトブランチ> HEAD` で決める
4. `propositions.json` が作業ディレクトリにあることを確認する。無い場合は最終レポートに次の理由を記録して判定不能で止め、ファイルを作らない：`propositions.json が無い。命題は呼び出し側が計画の完了条件から書く`
5. 対象 worktree と base が確定したら、各 p* の判定に必要な差分ハンクを `git diff <base>...HEAD` から抜粋し、`state.txt` に記録する
6. `questions.json` と `rules.json` は `propositions.json` の各 p* をそのまま写して作る。新しい質問や rule は追加しない

### 2. 回答

次を実行し、標準出力を `answers.json` に保存する。

```bash
python3 <スキルのディレクトリ>/scripts/judge.py --state-file <作業ディレクトリ>/state.txt --questions-file <作業ディレクトリ>/questions.json --log <作業ディレクトリ>/judge-log.jsonl > <作業ディレクトリ>/answers.json
```

`judge.py` が失敗した場合（キーが読めない、ネットワークに接続できない、API エラーなど）は自分で判定しない。そこで止まり、判定を「判定不能」として、エラー出力をそのままレポートに載せる。

### 3. 集約

次を実行する。

```bash
python3 <スキルのディレクトリ>/scripts/decide.py --questions <作業ディレクトリ>/questions.json --rules <作業ディレクトリ>/rules.json --answers <作業ディレクトリ>/answers.json --out <作業ディレクトリ>/verdict.json
```

最終判定は `verdict.json` の `verdict` に従う。実行者は Jev の回答や `decide.py` の結果を上書きしない。回答が誤りだと考える場合は、レポートの該当箇所に「Jev の回答: ○○。実行者の所見: △△」と併記する。

`decide.py` が INVALID（終了コード 2）を返した場合は、`invalid` の内容に従って準備段階のファイルの不整合（質問 ID の不一致、質問型と `fail_if` の不一致など）を直し、回答と集約を1回だけやり直す。それでも INVALID なら「判定不能」として内容を報告する。

「判定不能」は PASS ではない。呼び出し側が FAIL と同様に扱えるよう、判定欄に `判定不能（理由）` と書く。

## 出力形式

以下の見出しとチェック項目を使う。各 p* の行には、質問 ID、`statement`、Jev の回答を添える。回答は noul の値、または choice の選択肢とその確率を示す。

```text
指示内容: <正規化した指示>
worktree パスまたはブランチ名: <正規化した値>
base: <使用した値と決め方>

## 検証結果

### 計画の命題（p*）
- <ID>: <statement> — Jev の回答: <noul の値、または choice の選択肢と確率>

### 判定
PASS / FAIL / 判定不能（理由）
```

PASS は `verdict.json` の `verdict` が PASS の場合に限る。FAIL は同ファイルの `verdict` が FAIL の場合に限る。

## 実行方針

- **1回の実行で検証を完了させる**こと
- 検証ループや複数回の呼び出しは禁止

## 注意

- 現在の作業ディレクトリや対象 worktree で検証可能な範囲を前提とする
- ファイルの修正や問題の修正は行わない。検証レポートのみを出力する。書いてよいのは `.claude/verify-task/` 配下だけである
- 既存の `propositions.json` は書き換えない。命題が指示と合わなくなったと考えた場合は、レポートの冒頭にその旨を書く。消して作り直すかは呼び出し側が決める
- **`test-review` との境界**: テストの保証は `test-review`、挙動の確認は E2E の領分
