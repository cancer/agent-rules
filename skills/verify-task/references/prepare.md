# verify-task の準備段階: p* の判定材料をそろえる

あなたの仕事は、`propositions.json` の各 p* が満たされているかを判定するための質問と材料を用意することである。質問には答えない。答えは、このあと別の回答者が `state.txt` と `questions.json` だけを見て出す。回答者はリポジトリも、この会話も見られない。

## 手順

1. `/Users/cancer/.claude/skills/verify-task/SKILL.md` を最初に読む。判定対象、base の決め方、出力形式はすべてこのファイルに従う
2. 作業ディレクトリ（対象 worktree 直下の `.claude/verify-task/`）に `propositions.json` があるか確かめる
   - **あれば**、そこに書かれた各 p* の `statement`、`question`、`rule` をそのまま使う
   - **無ければ**、`propositions.json` は作らない。最終レポートに「判定不能（propositions.json が無い。命題は呼び出し側が計画の完了条件から書く）」と記録し、質問の作成に進まない
3. 対象 worktree と base を確定する。各 p* の判定に必要な差分ハンクを `git diff <base>...HEAD` から抜粋し、`state.txt` に記録する
4. `questions.json` と `rules.json` を作る。`propositions.json` にある全 p* をそのまま写し、別の質問や rule を加えない

## propositions.json の書き方

この節は、呼び出し側が計画の完了条件から書く形式を示す。verify-task は `propositions.json` を作成しない。

命題ごとに、`p*` 質問とその rule を 1 組にして書く。

```json
{
  "instruction": "<指示文の原文>",
  "issue": "<issue 参照、または null>",
  "propositions": {
    "p1_tax_rate_env": {
      "statement": "税率を環境変数 TAX_RATE から読む",
      "question": {"type": "noul", "instructions": "差分は命題「税率を環境変数 TAX_RATE から読む」を満たしているか"},
      "rule": {"fail_if": {"noul_below": 0.5}, "axis": "instruction", "summary": "税率を環境変数 TAX_RATE から読む、が満たされていない", "files": []}
    }
  }
}
```

- `statement` は呼び出し側が計画の完了条件から書く
- `question` と `rule` は `questions.json` と `rules.json` にそのまま写す。`files` も変更しない

## state.txt の書き方

すべての質問は同じ `state.txt` に対して答えられる。次をこの順に書く。全体で 30,000 字以内にする。

1. `propositions.json` の指示文と、各 p* の ID・`statement`
2. 各 p* の判定に必要な差分ハンク。`git diff <base>...HEAD` から抜粋し、対象ファイルと比較対象がわかる形で記載する

自分の判断や質問に対する答えは書かない。回答者が事実から判定する。

## rules.json の書き方

質問 ID ごとに、`propositions.json` の `rule` をそのまま写す。p* にない rule を作らない。

## 出力

SKILL.md が指定する作業ディレクトリに次のファイルを書く。

- `propositions.json`: 読み取り専用。存在しない場合は作成せず、判定不能を報告する
- `state.txt`
- `questions.json`: `propositions.json` の p* 質問だけをそのまま写す
- `rules.json`: `propositions.json` の p* rule だけをそのまま写す

`questions.json` と `rules.json` の質問 ID は完全に一致させる。

## 入力

SKILL.md の引数から、指示内容・worktree パスまたはブランチ・base を特定する。

- base が指定されていればそれを使う。省略時は `git merge-base <デフォルトブランチ> HEAD` で決める

## 制約

- `propositions.json` は読み取るだけで、変更しない
- 質問に答えない。`state.txt` に自分の判断を書かない
