# Analysis strategies

Approaches for answering the questions observability exists for. Each describes the idea, when to use it, and where it misleads. The tool you use to run them does not matter.

## Baselines: what is normal?

A number means little without a reference. A baseline is the usual behavior of a feature at the usual time.

- Compare like with like: the same hour of day and day of week, since traffic has daily and weekly rhythm.
- Use several weeks of history, and not more than your retention allows.
- Track volume, error rate, and latency percentiles (p50, p95, p99) together. Averages hide the slow tail.
- Require a minimum volume. A 100% error rate over two requests is not a finding.
- Rebuild baselines after real changes in behavior, or they will flag the new normal forever.

## Anomaly detection: what is unusual now?

Three complementary approaches:

1. **Period comparison.** Compare the current window with the same window one week earlier. Simple, explainable, immune to weekly seasonality.
2. **Statistical decomposition.** Model trend and seasonality, then flag points far from expectation. Needs enough history and a sensible sensitivity, or it will be noisy.
3. **New-thing detection.** Flag things that did not exist before: a new exception type, a new error code, a dependency that was never called. Cheap and often the earliest signal of a bad release.

Alert on rates and ratios, not raw counts. Report an anomaly with its expected value and its volume.

## BubbleUp: what is different about the bad cases?

Split the data into a bad group (failed or slow) and a healthy group. For every attribute value, compare its share of the bad group with its share of the healthy group. Large positive differences point at the attribute that explains the problem: a build, a region, a client, a flag, a model version.

- It needs wide events with many attributes. Thin records give it nothing to work with.
- Exclude identifiers with huge cardinality; they produce noise and cost.
- It shows association, not cause. Treat the top results as hypotheses to confirm, for example by comparing one attribute's failure rate directly.
- Keep the window short and the bad group large enough to be meaningful.

## Feature touchpoints: what does this feature touch?

For one feature, answer: which services handle it, which dependencies it calls, which exceptions it raises, how many distinct users and sessions it reaches, and what users do before and after it. This sets the scope of a change or an incident and shows where to look. Define "feature" once and tag it on every record.

## Release checks: did the release change anything?

Compare a window before the release with a window after it, at the same time of day and with similar traffic.

- Error rate, latency percentiles, and volume per feature.
- New exception types and new failing dependencies.
- For AI features: cost, token usage, and quality or evaluation scores by model and prompt version.
- Mark the release on the timeline so that any change can be attributed to it.
- Report "inconclusive" when traffic is too low or the windows are not comparable. Do not guess.

## Jobs, pipelines, and admin scripts

Not everything is a request. Scheduled jobs, CI/CD workflows, and one-off administrative scripts need the same treatment, shaped differently. For how to instrument them, see [instrumentation/strategies.md](../instrumentation/strategies.md).

- A run with no final record crashed, hung, or is still going; report it as such. A run with a final record can still be partly wrong, so read its skipped and failed counts.
- Learn each job's normal rhythm and alert on a missed run, not only on errors. A job that stops running logs nothing.
- For CI/CD, track failure rate and duration per workflow, and rank failing steps.
- For admin actions, review actions outside business hours.

## Diffing two windows

When BubbleUp has no clear bad group, compare a window under suspicion with a healthy one of the same length, ideally the same time one week earlier. Rank attribute values by the change in their share of traffic. New values (a build, a pod, a tenant mix) and vanished ones are the first hypotheses.

## Investigation flow

1. Is something wrong? Compare against the baseline and check for anomalies.
2. Where? Break it down by service and feature; check touchpoints.
3. What is different? Run BubbleUp on failing against healthy.
4. Confirm. Pull a few full traces by correlation identifier and read them end to end.
5. Record what you learned: update the baseline, the alert, or the instrumentation so the next case is faster.
