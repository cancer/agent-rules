# herdr コマンドセット

`HERDR_ENV=1` の場合に使います。操作契約と全マルチプレクサ共通の配置規則は、親の `../multiplexer.md` に従います。

操作中は、この委任で作ったタブ ID と、ペイン ID・名前・シェルで測った列数を記録します。既存のタブを名前だけで選んで流用しません。

### open

入力: `name`、`cwd`、省略可能な `tab`（タブ名の接頭辞。既定値は `codex`）。出力: `pane_id`。

まず `herdr pane list` の自分のペイン行から `workspace_id` を取得します。`--workspace` を省くと呼び出し側のワークスペース以外にタブが作られることがあるため、必ず ID を渡します。

新しい委任タブが必要な場合は次を実行します。タブ名は最初が `tab`、次から `<tab>-2`、`<tab>-3` の順です。`tab` を省いた場合は既定値の `codex` を使います。

```sh
herdr tab create --label <tab_name> --cwd <cwd> --workspace <workspace_id> --no-focus
```

応答の `result.root_pane.pane_id` を最初のペイン ID、`result.tab.tab_id` をタブ ID として記録します。`root_pane.pane_id` のペインを `herdr pane rename <pane_id> <name>` で名付けます。最初のペインでは、Codex を起動する前にシェルのプロンプトを確認し、下記の手順で列数を測ります。この値がタブ幅です。ペイン幅とタブ幅を記録してから `open` を返します。

`herdr tab get <tab_id>` の `pane_count` でそのタブのペイン数を確認します。`herdr pane list`、`herdr pane get`、`herdr tab get` には幅がないため、Codex を起動する前に、各ペインのシェルで列数を測ります。シェルのプロンプトで次を入力し、`send-text` の後に 2 秒待ってから Enter を送り、`read(visible)` で結果を読みます。`stty size` の出力は「行数 列数」の順です。出力の 2 つ目の数値を、そのペインの幅として記録します。

```sh
herdr pane send-text <pane_id> 'stty size'
# 2 秒待つ
herdr pane read <pane_id> --source visible
# 入力欄に stty size が見えたことを確認してから Enter を送る
herdr pane send-keys <pane_id> enter
herdr pane read <pane_id> --source visible
```

幅の記録がないペインは分割の anchor に使いません。4 ペイン未満で、分割後の幅が 80 桁以上になる場合だけ `herdr pane split` を使います。2 ペイン目はタブ幅が 160 桁以上なら右、足りなければ下に分割します。3、4 ペイン目は各列の下に分割します。右分割できない幅のタブでは、幅を保った下分割だけを使います。

```sh
herdr pane split <anchor_pane_id> --direction <right|down> --cwd <cwd> --no-focus
```

新しいペイン ID と名前を記録し、`herdr pane rename <pane_id> <name>` を実行します。`herdr pane read <pane_id> --source visible` でシェルのプロンプトを確認してから、上記の手順で列数を測ります。プロンプトを確認できなければ新しいペインを閉じ、タブが空ならそのタブも閉じて停止します。分割後に幅が 80 桁未満だと分かった場合は新しいペインだけを閉じ、次の委任タブを作ります。新しいタブの最初のペインも 80 桁未満なら、そのペインと空になったタブを閉じて停止します。

幅が 160 桁以上なら、3 ペイン目は左列の上段、4 ペイン目は右列の上段を anchor にして下へ分割します。160 桁未満で 1 列に積んだ場合は、3、4 ペイン目を最下段から下へ分割します。

`pane split --current` は使いません。呼び出し側のタブを分割するためです。

### start

入力: `pane_id`、`name`、`argv`。出力: 起動したエージェント。

`argv[0]` が `herdr agent start --help` に記載された `--kind` の対応値に含まれることを確認します。含まれなければエージェントを起動せずに停止し、対応していない kind として報告します。別の kind を推測して割り当てません。

`herdr agent start` の `--kind` には `argv[0]` を渡し、`argv` の 2 つ目以降の引数を `--` の後ろに渡します。

```sh
herdr agent start <name> --kind <argv[0]> --pane <pane_id> --timeout 60000 -- <argv[1...]>
```

分割直後に `agent_pane_busy` が返った場合は、同じペインで 2 秒ほど待って数回まで再試行します。ペインを作り直したり、分割からやり直したりしません。

### send

入力: `pane_id`、改行を含まない `line`。出力: なし。

```sh
herdr pane send-text <pane_id> '<line>'
```

この操作では Enter を送りません。引用符を含む行は、シェルで値が変わらない形に引用して 1 行のまま渡します。入力欄への反映には時間がかかるため、送信後は 2 秒待ち、`herdr pane read <pane_id> --source visible` で行が入力欄に現れたことを確かめます。

### key

入力: `pane_id`、`k`（`enter`、`esc`、`up`、`down`）。出力: なし。

```sh
herdr pane send-keys <pane_id> <enter|esc|up|down>
```

`down` で Claude Code の信頼確認のカーソルが次の選択肢へ移ることを確かめた（2026-12-22 実測）。

`enter` は `send-text` の後に 2 秒待ち、`read(visible)` で行が入力欄に現れたことを確かめてから送ります。送信後にもう一度 `read(visible)` を行い、行が入力欄に残っていないことを確かめます。行が残る場合は送信済みと扱いません。

### read

入力: `pane_id`、`scope`。出力: 画面またはスクロールバックのテキスト。

- `visible`: `herdr agent read <name> --source visible`
- `all`: `herdr agent read <name> --source recent-unwrapped --lines <n>`。スクロールバックがまだ無いペインでは空が返る（herdr 0.7.5、2026-12-21 実測。画面からあふれた後は画面内の行も含めて返る）。空なら `--source visible` の結果を使う

`all` はソフトラップをつないだ状態で取得します。最初の行から最後の行まで入る `n` を指定し、出力が先頭で切れていたら行数を増やして取り直します。

### status

入力: `pane_id`。出力: `idle`、`working`、`blocked`、`unknown`。

```sh
herdr agent get <name>
```

応答の `agent_status` が `idle` または `done` なら `idle`、`blocked` なら `blocked`、作業中を示す状態なら `working` にします。取得できない値は `unknown` です。

### submit_wait

入力: `pane_id`、`name`、改行を含まない `line`、`timeout_ms`。出力: `idle`、`blocked`、`timeout`。

```sh
herdr agent prompt <name> '<line>' --wait --timeout <timeout_ms>
```

応答の `agent_status` が `idle` または `done` なら `idle`、`blocked` なら `blocked` にします。コマンドがタイムアウトした場合は `timeout` を返します。

`agent_prompt_stalled` エラーで即時に返っても、依頼文が Codex に届いて作業が始まっている場合があります。同じ行を再送してはいけません。エラー応答に含まれる状態だけで完了と判定せず、`herdr agent read <name> --source visible` で依頼文または作業中の出力を確認します。届いていれば `herdr agent get <name>` を繰り返し、完了まで待ちます。作業中の状態を確認した後、`agent_status` が `idle` または `done` になれば `idle`、`blocked` なら `blocked` にします。作業中の表示が無いまま `done` が返った場合は、画面に完了結果が出たことも確認できたときだけ `idle` にします。`timeout_ms` までに完了を確認できなければ `timeout` を返します。`read(visible)` で届いたことを確認できない場合も再送せず、`timeout` を返します。

### close

入力: この委任で `open` した `pane_id`。出力: なし。

```sh
herdr pane close <pane_id>
```

自分の記録にあるペイン ID だけを閉じます。閉じた後、`herdr tab get <tab_id>` で自分が作ったタブを確認します。見つからなければ、最後のペインを閉じたときにタブも閉じています。タブが見つかった場合は `pane_count` を確認し、0 のときだけ `herdr tab close <tab_id>` を実行します。
