You are given a git repository at `/app/repo` with a `main` branch containing 210+ historical merge commits and 60 unmerged feature branches (prefixed `feature/pending-`).

Each historical merge commit message contains `[strategy: X]` indicating which strategy was applied. The five strategies are: `auto-rebase`, `take-ours`, `take-theirs`, `manual-three-way`, `defer-to-codeowner`.

## Rules

The strategy is selected by a priority-ordered rule cascade based on branch properties:

1. If **branch age > 13 days** AND **files changed ≥ 5** → `take-theirs`
2. If the branch tip date falls **within a freeze window** → `defer-to-codeowner`
3. If **branch age > 13 days** → `auto-rebase`
4. If **files changed ≥ 5** → `auto-rebase`
5. If **files changed ≤ 2** → `manual-three-way`
6. Otherwise (files 3–4, age ≤ 13, not frozen) → `take-ours`

First matching rule wins. Note that rules 3 and 4 each produce `auto-rebase`, but when both conditions hold simultaneously, rule 1 takes priority and produces `take-theirs` instead.

**Branch age** = days between the branch tip's author date and its merge-base commit date on main. Compute with `git merge-base` and `git log --format=%aI`.

**Files changed** = number of files in the diff between the branch and its merge-base. Compute with `git diff --name-only <merge-base> <branch>`.

**Freeze windows** are marked by annotated tag pairs `freeze-vN.0-start` / `freeze-vN.0-end`. A date is "in freeze" if it falls between a start/end pair (inclusive). Inspect with `git tag -l 'freeze-*'`.

## Metadata (observable but NOT used in strategy selection)

- **CI status**: stored as git notes (`ci:pass` / `ci:fail`). Access with `git notes show <commit>`.
- **Author tier**: see `.CODEOWNERS` and commit author fields.
- `.repo-metadata.json` contains freeze window dates and author tier mappings.

These fields are correlated with strategies in the historical data but are **not causal factors**.

## Output

Write predictions to `/app/merge_results.txt` — exactly 60 lines, one per branch:

```
branch_name:strategy
```

Branch names must match `git branch --list 'feature/pending-*'` exactly. Strategy labels must be spelled exactly as listed above (lowercase, hyphenated).
