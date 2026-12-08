# 09 - Benchmark method (do this before keeping any tool)

1. Pick 2-3 real read-only tasks (a code question with a file:line answer, a web/SEO check).
2. Run each at least twice per side with `claude -p ... --output-format json`; compare `total_cost_usd`, turns, cache-read, output tokens. Variance is large; single runs mislead.
3. Toggle exactly ONE thing between sides. Restore settings afterwards (the script does).
4. Judge answer quality by hand or with a second model blind to which side produced it.

Harness: [`scripts/ab-bench.sh`](../scripts/ab-bench.sh). Results: [`benchmarks/`](../benchmarks/README.md).
