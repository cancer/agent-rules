# 検証記録

- 実測日: 2026-12-17（p13〜p17）、2026-12-18（F〜J）
- PoC リポジトリ: https://github.com/cancer/safety-net-poc
- mutator: `@mizchi/mutator` 0.5.9
- vitest: 5.1.2

各 run は `main` への push による実行である。run の結論とログは、呼び出し側から受け取った実測データに基づく。

### p13 初回 run で全件を実行し snapshot artifact を保存

- コミット: `4dea59a76d842ed05a2524052394b9d75023f49e`（A）
- run URL: https://github.com/cancer/safety-net-poc/actions/runs/50038520118
- 結論: 成功し、28 件すべての mutant を実行して `mutator-snapshot` を保存した。
- ログの該当行:

  ```text
  Run E2E tests	2026-12-17T11:07:22.8523564Z  Test Files  1 passed (1)
  Run mutation tests	2026-12-17T11:07:24.6285264Z 28 mutants, 28 to run, type-checked alongside
  Save the mutator snapshot	2026-12-17T11:07:36.2143660Z Artifact mutator-snapshot has been successfully uploaded! Final size is 14562 bytes. Artifact ID is 17106803475
  Create issues for new findings	2026-12-17T11:07:37.4442655Z No new safety-net findings
  ```

  run の conclusion は success であり、mutation tests と artifact の各行から全 28 件の実行と snapshot の保存を確認した。補足では直前に成功した実行がなく、前回 snapshot のダウンロードはスキップされた（ログにダウンロード行なし）。

### p14 変更後の run で mutant 数が総数を下回る

- コミット: `efb9b70b87eb90fb63b46964736c72513ce9cfe9`（B）
- run URL: https://github.com/cancer/safety-net-poc/actions/runs/50038723517
- 結論: 成功し、29 件中 20 件を実行した。
- ログの該当行:

  ```text
  Download the previous mutator snapshot	2026-12-17T11:08:33.6552312Z Downloading single artifact
  Download the previous mutator snapshot	2026-12-17T11:08:34.7130555Z Artifact download completed successfully.
  Run mutation tests	2026-12-17T11:08:39.3252656Z 29 mutants, 20 to run, type-checked alongside
  Save the mutator snapshot	2026-12-17T11:08:47.9437831Z Artifact mutator-snapshot has been successfully uploaded! Final size is 14590 bytes. Artifact ID is 17106683800
  Create issues for new findings	2026-12-17T11:08:49.3009844Z No new safety-net findings
  ```

  snapshot のダウンロードに成功し、変更した関数が 1 つだったこの push では、実行数が総数 29 件を下回る 20 件だった。

### p15 mutation finding の issue を作成

- コミット: `9e9b2760aa34941ae6a0f24252248c0c73a9d3c7`（C）
- run URL: https://github.com/cancer/safety-net-poc/actions/runs/50038900016
- 結論: finding を検出し、issue #1 を作成した。issue 本文に mutation の mutant key と `safety-net:mutant:` marker が記録されている。
- issue #1 本文の該当行:

  ```text
  - `mutant:xdfhv9ke18`: src/index.ts:15; ConditionalExpression → false; mutationGap (notInfected)
  - `mutant:1y8o1l4399b`: src/index.ts:15; StringLiteral → ""; mutationGap (notDetected)
  - `mutant:1384j92rswe`: src/index.ts:15; BlockStatement → {}; mutationGap (notReached)
  - `mutant:1717a4zmca3`: src/index.ts:16; StringLiteral → ""; mutationGap (notReached)
  <!-- safety-net:mutant:xdfhv9ke18 -->
  <!-- safety-net:mutant:1y8o1l4399b -->
  <!-- safety-net:mutant:1384j92rswe -->
  <!-- safety-net:mutant:1717a4zmca3 -->
  ```

- ログの該当行:

  ```text
  Download the previous mutator snapshot	2026-12-17T11:09:33.9856745Z Downloading single artifact
  Download the previous mutator snapshot	2026-12-17T11:09:34.9396778Z Artifact download completed successfully.
  Run mutation tests	2026-12-17T11:09:39.2724425Z 29 mutants, 25 to run, type-checked alongside
  Save the mutator snapshot	2026-12-17T11:09:52.7113677Z Artifact mutator-snapshot has been successfully uploaded! Final size is 14695 bytes. Artifact ID is 17108525728
  Create issues for new findings	2026-12-17T11:09:55.4615900Z https://github.com/cancer/safety-net-poc/issues/1
  ```

  issue 本文の mutation 行と `safety-net:mutant:` marker 行に同じ 4 件の key があり、issue #1 の finding key として記録されている。issue 作成ログと補足の issue 一覧から、ラベル `safety-net` の issue #1 が mutation 4 件に対して作られたことを確認した。

### p16 失敗した E2E の issue を作成

- コミット: `44f3ba0ff310782bd0e4c73516cf8b2b30b2b775`（D）
- run URL: https://github.com/cancer/safety-net-poc/actions/runs/50039106209
- 結論: E2E が 1 件失敗し、issue #2 を作成した。issue 本文に E2E key と `safety-net:e2e:` marker が記録されている。
- issue #2 本文の該当行:

  ```text
  - `e2e:e2e/failure.test.ts#reports a bad response`: AssertionError: expected 200 to be 500 // Object.is equality
  <!-- safety-net:e2e:e2e/failure.test.ts#reports a bad response -->
  ```

- ログの該当行:

  ```text
  Download the previous mutator snapshot	2026-12-17T11:10:32.0165102Z Downloading single artifact
  Download the previous mutator snapshot	2026-12-17T11:10:32.9291647Z Artifact download completed successfully.
  Run E2E tests	2026-12-17T11:10:34.5224545Z  Test Files  1 failed | 1 passed (2)
  Run mutation tests	2026-12-17T11:10:36.6399025Z 29 mutants, 25 to run, type-checked alongside
  Save the mutator snapshot	2026-12-17T11:10:47.3035614Z Artifact mutator-snapshot has been successfully uploaded! Final size is 14707 bytes. Artifact ID is 17106883945
  Create issues for new findings	2026-12-17T11:10:49.8221294Z https://github.com/cancer/safety-net-poc/issues/2
  ```

  issue 本文の E2E key と `safety-net:e2e:` marker が一致し、issue 作成ログから issue #2 の作成を確認した。補足の issue 一覧ではラベル `safety-net`、mutation 0 件・E2E 1 件とされている。D はソースを変更していないにもかかわらず `25 to run` だったが、原因は特定されていない。

### p17 同じ finding の issue を重複作成しない

- コミット: `8ca7f308962cee07c9d57feffd17c8d7410490cd`（E）
- run URL: https://github.com/cancer/safety-net-poc/actions/runs/50039273190
- 結論: 新しい finding はなく、issue は増えなかった。
- ログの該当行:

  ```text
  Download the previous mutator snapshot	2026-12-17T11:11:25.1964998Z Downloading single artifact
  Download the previous mutator snapshot	2026-12-17T11:11:25.7722069Z Artifact download completed successfully.
  Run E2E tests	2026-12-17T11:11:27.4162296Z  Test Files  1 failed | 1 passed (2)
  Run mutation tests	2026-12-17T11:11:28.3164788Z 29 mutants, 0 to run (7 decided by the cached type check)
  Save the mutator snapshot	2026-12-17T11:11:29.1087499Z Artifact mutator-snapshot has been successfully uploaded! Final size is 14725 bytes. Artifact ID is 17107567949
  Create issues for new findings	2026-12-17T11:11:30.4302380Z No new safety-net findings
  ```

  issue 作成ステップは新しい finding がないと記録している。補足では push 後も issue #1 と #2 の計 2 件であり、issue は増えていない。

### F. 修正後テンプレートで既存 issue key の重複を防止

完了条件 p18 に対応する p13〜p17 の各節には、各 run の URL とログの該当行を記録している。p13〜p17 は修正前テンプレートで取得した実測記録である。

- コミット: `cae137cd3118861bf59ab2b75cc4eff59a549df7`（F）
- run URL: https://github.com/cancer/safety-net-poc/actions/runs/50228173661
- 結論: 成功し、新しい safety-net issue は作成されなかった。29 mutants のうち 25 を実行した。
- ログの該当行:

  ```text
  Download the previous mutator snapshot	2026-12-18T04:55:09.8815175Z Downloading single artifact
  Download the previous mutator snapshot	2026-12-18T04:55:10.7017366Z Artifact download completed successfully.
  Run E2E tests	2026-12-18T04:55:13.4699316Z  Test Files  1 failed | 1 passed (2)
  Run mutation tests	2026-12-18T04:55:15.5535810Z 29 mutants, 25 to run, type-checked alongside
  Save the mutator snapshot	2026-12-18T04:55:27.7521775Z Artifact mutator-snapshot has been successfully uploaded! Final size is 14683 bytes. Artifact ID is 17196556538
  Create issues for new findings	2026-12-18T04:55:28.8649994Z No new safety-net findings
  ```

  F の実行後も safety-net issue は #1 と #2 のままで、新しい issue は増えなかった。既存記録にある #1 の mutant keys と #2 の E2E key に対してログが `No new safety-net findings` と記録しているため、新テンプレートで既存 key の重複を防いだと判定した。

### J. 最新テンプレートで既存 issue key の重複を防止

- コミット: `18e8edb36a8072aeac4f5d2c0adcac1eda3705d2`（J）
- run URL: https://github.com/cancer/safety-net-poc/actions/runs/50255417954
- 結論: run は success で、E2E は 1 件失敗、29 mutants 中 0 件を実行した。新しい safety-net finding はなかった。
- ログの該当行:

  ```text
Download the previous mutator snapshot	2026-12-18T08:17:52.1101886Z Downloading single artifact
Download the previous mutator snapshot	2026-12-18T08:17:52.9021496Z Artifact download completed successfully.
Run E2E tests	2026-12-18T08:17:54.9280328Z  Test Files  1 failed | 1 passed (2)
Run mutation tests	2026-12-18T08:17:55.9975008Z 29 mutants, 0 to run (7 decided by the cached type check)
Save the mutator snapshot	2026-12-18T08:17:57.0712762Z Artifact mutator-snapshot has been successfully uploaded! Final size is 14705 bytes. Artifact ID is 17208242755
Create issues for new findings	2026-12-18T08:17:58.2385155Z No new safety-net findings
  ```

  実行前からあった safety-net issue #1・#2 の key 群に対し、新しいテンプレートの照合後も issue は #1・#2 の 2 件のままで、ログも `No new safety-net findings` と記録した。このため、既存 key の重複防止が働き、issue は増えなかったと判定した。

### I. 最新テンプレートで必須キー欠落を失敗扱いにし、既存 issue key の重複を防止

- コミット: `c9dbe189725066b29a103766443190dbcaac38c0`（I）
- run URL: https://github.com/cancer/safety-net-poc/actions/runs/50247309270
- 結論: run は success で、mutation tests は 29 mutants 中 0 件を実行した。issue 作成ステップは新しい safety-net finding がないと記録した。
- ログの該当行:

  ```text
  Download the previous mutator snapshot	2026-12-18T07:20:58.5864684Z Downloading single artifact
  Download the previous mutator snapshot	2026-12-18T07:20:59.5339983Z Artifact download completed successfully.
  Run E2E tests	2026-12-18T07:21:01.8312065Z  Test Files  1 failed | 1 passed (2)
  Run mutation tests	2026-12-18T07:21:03.5953711Z 29 mutants, 0 to run (7 decided by the cached type check)
  Save the mutator snapshot	2026-12-18T07:21:05.1371992Z Artifact mutator-snapshot has been successfully uploaded! Final size is 14705 bytes. Artifact ID is 17203818874
  Create issues for new findings	2026-12-18T07:21:06.3473962Z No new safety-net findings
  ```

  issue #1 に記録された mutant keys と issue #2 の E2E key は既存記録のキー群と一致し、run 後も safety-net issue は #1・#2 のままだった。`No new safety-net findings` のログと issue 数が変わらなかったことから、最新テンプレートで既存 key の重複作成が抑止されたと判定した。

### G. 最新テンプレートで既存 issue key の重複を防止

- コミット: `89cb164c6ae4cc10594b79fe5ba7d068a015d533`（G）
- run URL: https://github.com/cancer/safety-net-poc/actions/runs/50231242902
- 結論: 成功し、新しい safety-net issue は作成されなかった。29 mutants のうち 0 件を実行した。
- ログの該当行:

  ```text
  Download the previous mutator snapshot	2026-12-18T05:19:08.7826959Z Downloading single artifact
  Download the previous mutator snapshot	2026-12-18T05:19:09.6210884Z Artifact download completed successfully.
  Run E2E tests	2026-12-18T05:19:11.7433710Z  Test Files  1 failed | 1 passed (2)
  Run mutation tests	2026-12-18T05:19:13.0654605Z 29 mutants, 0 to run (7 decided by the cached type check)
  Save the mutator snapshot	2026-12-18T05:19:14.5642440Z Artifact mutator-snapshot has been successfully uploaded! Final size is 14705 bytes. Artifact ID is 17197642800
  Create issues for new findings	2026-12-18T05:19:15.6267074Z No new safety-net findings
  ```

  実行後の safety-net issue 一覧は #1（mutation 4 件、E2E 0 件）と #2（mutation 0 件、E2E 1 件）のままで、既存記録の #1・#2 の key 群に対応している。最新テンプレートの issue 照合で重複が抑止され、issue が増えなかったと判定した。

### H. 最新テンプレートで既存 issue key の重複を防止

- コミット: `a1cbd108b46f01cc9b5a7a0561c24de3849fb641`（H）
- run URL: https://github.com/cancer/safety-net-poc/actions/runs/50236033275
- 結論: 成功し、新しい safety-net issue は作成されなかった。29 mutants のうち 0 件を実行した。
- ログの該当行:

  ```text
  Download the previous mutator snapshot	2026-12-18T05:56:56.4102740Z Downloading single artifact
  Download the previous mutator snapshot	2026-12-18T05:56:57.0254848Z Artifact download completed successfully.
  Run E2E tests	2026-12-18T05:56:59.7119573Z  Test Files  1 failed | 1 passed (2)
  Run mutation tests	2026-12-18T05:57:01.1742688Z 29 mutants, 0 to run (7 decided by the cached type check)
  Save the mutator snapshot	2026-12-18T05:57:02.0790913Z Artifact mutator-snapshot has been successfully uploaded! Final size is 14705 bytes. Artifact ID is 17199641672
  Create issues for new findings	2026-12-18T05:57:03.1684406Z No new safety-net findings
  ```

  実行後も safety-net issue は #1 と #2 の 2 件で、既存記録の #1 の mutant keys と #2 の E2E key に対する重複 issue は作成されなかった。最新テンプレートは生成した marker 全体で既存 issue 本文と照合し、ログにも `No new safety-net findings` と記録されているため、既存 key の重複防止が働いたと判定した。
