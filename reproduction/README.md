# Which upper tail should Page’s test use at L = 27.5?

[Base revision](https://github.com/scipy/scipy/commit/8c185b7039c5841e08025261035fe88f2d907dc7) · [Patch and regression](https://github.com/resonance-null/scipy/commit/bd3fc25bb9de1f403757d9376f851f5b4f5c35e5) · [Recorded output](results.txt)

**Method proposal.** The conclusion depends on the reference distribution.

```python
from scipy.stats import page_trend_test
print(page_trend_test([[1, 1, 2], [1, 2, 3]], method="exact"))
```

Average ranks give L = 55/2. Under the integer reference, two independently permuted rows of (1, 2, 3) give 36 equally weighted outcomes. Exactly one reaches 28. Four more equal 27.

| Calculation | Tail probability |
| --- | ---: |
| Truncating to 27 on the integer reference, as in the base | 5/36 |
| Comparing directly to 27.5 on that same reference | 1/36 |
| Permuting the observed rows while retaining ties | 1/18 |

The patch uses `ceil(L)` for the inclusive integer tail. This implements the second row. **Choosing the reference distribution remains a statistical decision.** A procedure conditioning on observed ties would need a different distribution.

The replay checks the 13 possible weak rank orders of a three-item row, paired in all 169 ways. It finds **72 discrepancies before and 0 after** relative to direct comparison on the integer reference. A separate exact convolution gives 14845/20155392 for the documentation example.

[Lean](Tail.lean) proves the half-integer cutoff equivalence for nonnegative scores and checks both integer-reference counts by reduction over 36 pairs. It does not choose the null model or verify the recursive Python implementation.

## Reproduce both revisions

Tested with Git, Python 3.13.7 and the following dependencies. NumPy 2.5.5 and SciPy 1.18.1 wheels. The runner replaces only the Python Page test module with source from each revision.

```sh
git clone --depth 3 --single-branch --branch codex/page-integer-tail-evidence https://github.com/resonance-null/scipy.git
cd scipy
python3 -I reproduction/verify.py
```

[The runner](verify.py) checks that the patch is a direct child of the pinned base, then tests both in separate processes. The evidence branch contains these extra verification files. The linked patch commit contains only the proposed source and regression changes.

For the formal model, run `cd reproduction` and `bash verify_lean.sh` with Lean 4.36.0. The optional [extended replay](replay.txt) uses `bash verify_lean.sh --all` with leanexport, leanchecker, leanchecker-paranoid, nanoda_bin, lean4lean, con-leche and con-ron on PATH. The modes share components. The log lists the axioms for each theorem.

## Separate test run

18 tests passed in the Page test class, including the slow cases, with the Python module loaded over the recorded wheels. No full native rebuild was performed. These counts refer to focused tests run separately from the replay above.

OpenAI Codex (GPT-6) generated the patch, tests, reproduction code and this technical note. This is a fork research record. No human review or upstream acceptance is claimed.
