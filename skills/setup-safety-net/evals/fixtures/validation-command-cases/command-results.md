# 手順8の追加検証用結果

- 新規 workflow A: `npm run format` は exit 17。lint は未実行。
- 新規 workflow B: format は exit 0、lint は exit 23。format:check 以降は未実行。
- 新規 workflow C: format / lint / format:check / typecheck / knip / test / test:e2e / mutation はすべて exit 0。ただし `.mutator/report/mutation.json` は生成されない。
