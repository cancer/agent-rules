新規導入の手順 0〜7 を終えた直後の状態である。開始時に safety-net.yml は無く、今回の実行で main 向け workflow を作成した。

- (a): test / coverage の末尾の除外、test:e2e、devDependency、.gitignore は条件を満たす。scripts.mutation が無く、.gitignore に .mutator/ も無い。
- (b): npm test は exit 0。JSON は {"testResults":[{"name":"test/unit.test.ts"}]} である。
- (c): on.push.branches は ["main"] である。
