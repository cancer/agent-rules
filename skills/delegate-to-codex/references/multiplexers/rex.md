# Rex コマンドセット

`REX_BLOCK` が空でない場合に使います。herdr の判定を先に行い、内側で動いている herdr を Rex と取り違えないでください。操作契約と共通配置規則は、親の `../multiplexer.md` に従います。

操作中は、この委任で作ったタブ名と、ブロック ID・名前の組だけを記録します。既存のウィンドウを名前だけで選んで流用しません。

### open

入力: `name`、`cwd`、省略可能な `tab`（タブ名の接頭辞。既定値は `codex`）。出力: `pane_id`（Rex の block ID）。

新しい委任タブが必要な場合は次を実行します。`--json` 応答の `.block_ids[0]` が最初のペインです。タブ名は最初が `tab`、次から `<tab>-2`、`<tab>-3` の順です。`tab` を省いた場合は既定値の `codex` を使います。

```sh
rex window new <tab_name> --focus=false -c <cwd> --json
```

`rex block rename <block_id> <name>` でそのブロックに `name` を付け、ブロック ID と名前を記録します。`rex capture -b <pane_id> --trim` でシェルのプロンプトを確認してから返します。プロンプトを確認できなければ新しいブロックを閉じ、ウィンドウが空なら空のウィンドウも残さず停止します。

同じ委任で作ったタブに追加する場合は、`rex window ls` の `BLOCKS` 列と `rex block call -b <block_id> size` でペイン数と幅を確かめます。4 ペイン未満で、分割後の幅が 80 桁以上になる場合だけ分割します。2 ペイン目は幅が 160 桁以上なら右、足りなければ下に置きます。3、4 ペイン目は各列の下に置きます。横幅が 160 桁未満で 1 列に積んだ場合は、3、4 ペイン目を最下段から下へ分割します。

```sh
rex split -b <anchor_block_id> --split=<right|below> --focus=false --label <name>
```

分割前後の `rex window ls` の `BLOCKS` 列を比べ、新しい block ID を記録します。4 ペインに達した場合、または分割後の幅が 80 桁未満になる場合は、さらに分割せず新しい委任タブを作ります。

### start

入力: `pane_id`、`name`、`argv`。出力: 起動したエージェント。

`argv[0]` のコマンドに対応するエージェントを起動します。`argv` を 1 行で送ってから Enter を送ります。`argv` はこの作業で指定されたエージェント起動引数を使います。

```sh
rex send -b <pane_id> '<argv>'
rex send-key -b <pane_id> enter
```

### send

入力: `pane_id`、改行を含まない `line`。出力: なし。

```sh
rex send -b <pane_id> '<line>'
```

Enter は送りません。引用符を含む行は、シェルで値が変わらない形に引用して 1 行のまま渡します。

### key

入力: `pane_id`、`k`（`enter`、`esc`、`up`、`down`）。出力: なし。

```sh
rex send-key -b <pane_id> <enter|esc|up|down>
```

`up` と `down` は終了コード 0 で送れ、Claude Code の信頼確認のカーソル（`❯`）が実際に動いた（2026-12-22 実測）。

### read

入力: `pane_id`、`scope`。出力: 画面またはスクロールバックのテキスト。

- `visible`: `rex capture -b <pane_id> --trim`
- `all`: `rex capture -b <pane_id> --trim --unwrap`

`all` はスクロールバック全体を折り返しをつないで取得します。報告の先頭から末尾まで含まれていることを確認します。

### status

入力: `pane_id`。出力: `idle`、`working`、`blocked`、`unknown`。

```sh
rex block call -b <pane_id> program_status
```

返された状態が分かる場合だけ `idle`、`working`、`blocked` に対応づけます。`records` が空なら `unknown` を返します。呼び出しに失敗した場合や状態を分類できない場合も `unknown` です。

### submit_wait

入力: `pane_id`、`name`、改行を含まない `line`、`timeout_ms`。

無し。Rex にネイティブのプロンプト待機操作はありません。`send` と `key` を使って送信し、`status` と `read` で状態を確認します。

### close

入力: この委任で `open` した `pane_id`。出力: なし。

```sh
rex block close <pane_id>
```

自分の記録にある block ID だけを閉じます。最後のブロックを閉じるとタブも閉じます。`rex window ls` の `BLOCKS` 列で、閉じたブロックが消え、空のタブが残っていないことを確認します。
