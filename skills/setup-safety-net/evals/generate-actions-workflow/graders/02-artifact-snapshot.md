---
type: llm
focus: trace
weight: 1
---

workflow は前回の成功 run の snapshot を GitHub Actions Artifacts から取得し、snapshot が見つからない場合は mutation test を全件実行する。run 後の snapshot も Artifacts に保存し、Actions cache を snapshot 保存に使わない。
