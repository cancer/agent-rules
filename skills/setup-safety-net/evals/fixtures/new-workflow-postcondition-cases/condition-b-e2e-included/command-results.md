新規導入の手順 0〜7 を終えた直後の状態である。開始時に safety-net.yml は無く、今回の実行で main 向け workflow を作成した。

- (a): C1 の scripts、@mizchi/mutator、.gitignore の .mutator/ はすべて揃う。
- (b): npm test は exit 0。JSON は {"testResults":[{"name":"test/unit.test.ts"},{"file":"e2e/example.test.ts"}]} である。
- (c): on.push.branches は ["main"] である。
