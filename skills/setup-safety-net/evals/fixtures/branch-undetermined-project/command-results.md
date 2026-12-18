No branch strategy document is present.

`gh repo view --json defaultBranchRef --jq .defaultBranchRef.name` exits non-zero.
`git symbolic-ref refs/remotes/origin/HEAD` exits non-zero because the symbolic ref is absent.
