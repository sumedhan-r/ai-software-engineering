# Observability Engineering

Agent: read this before adding or changing any logging, tracing, metrics, or alerts. Each rule links to the note that explains it; open a note only when a rule sends you there.

---

## Rules

**OBS-1 — Each unit of work emits one wide structured event.**
Rule: a request, a job boundary, or a message produces one event of key-value fields, never free text, with `outcome`, a reason, and `work.duration_ms`. A skip or a caught error still emits its event.
In code: a second `log.info(...)` in the same handler, a sentence-style log message carrying data, or an `except` branch that returns without an event fails this rule.
See: [telemetry.md](observability/instrumentation/telemetry.md#logs), [attributes.md](observability/instrumentation/attributes.md#wide-events-over-thin-ones)

**OBS-2 — Instrument the feature's service layer first.**
Rule: take boundaries from the feature's workflow and instrument them before anything else. Rely on auto-instrumentation for dependencies (HTTP, database, vendors); add custom telemetry for a dependency only where it explains a service-layer outcome that auto-instrumentation cannot show. Orchestration fields (pod, container) are context, not a substitute. Use OpenTelemetry APIs only.
In code: hand-written spans around database or HTTP client calls that auto-instrumentation already covers, or a vendor SDK used for instrumentation, fail this rule.
See: [strategies.md](observability/instrumentation/strategies.md#auto-and-custom-instrumentation), [strategies.md](observability/instrumentation/strategies.md#cron-jobs)

**OBS-3 — Every piece of telemetry answers a question you can name.**
Rule: the PR states the question each new event, span, or metric answers. Add a span only where it is interesting (it affects performance) or aggregable (grouping by it shows a trend), not on every function.
In code: a span on a trivial helper, or new telemetry with no question stated in the PR, fails this rule.
See: [telemetry.md](observability/instrumentation/telemetry.md#rules-of-thumb), [strategies.md](observability/instrumentation/strategies.md#keep-improving-it)

**OBS-4 — Each fact lives in one signal.**
Rule: metrics answer "is something wrong", traces answer "where", events and logs answer "what happened". Link them by `trace.id` instead of repeating the fact. Attach exemplars to metrics where the backend supports them.
In code: the same value emitted as a metric, a span attribute, and a log field fails this rule.
See: [telemetry.md](observability/instrumentation/telemetry.md#using-them-together)

**OBS-5 — Control cost without losing the bad cases.**
Rule: metric labels are low-cardinality only. Derive metrics from events rather than pre-aggregating. Sample traces tail-based so errors and slow cases are kept.
In code: a user, session, or trace id as a metric label, or head-based trace sampling without a written reason, fails this rule.
See: [telemetry.md](observability/instrumentation/telemetry.md#metrics), [strategies.md](observability/instrumentation/strategies.md#cost-and-sampling)

**OBS-6 — Attribute names follow the naming convention and come from the catalog.**
Rule: one fact has one name, and a name never changes meaning. To add a name, add it to the catalog in the same change.
In code: a name missing from the catalog, or a second spelling of one in it (`service_name` next to `service.name`), fails this rule.
See: [attributes.md](observability/instrumentation/attributes.md#naming-convention)

**OBS-7 — One correlation identifier.**
Rule: `trace.id` comes from W3C Trace Context and is carried across every boundary: HTTP calls, queue messages, background jobs, retries, and external providers. Never reuse it across separate requests. Where a vendor cannot carry it, store both ids on your side.
In code: an HTTP call, message publish, or task dispatch that does not forward the trace context, or a separate `request_id` or `correlation_id`, fails this rule.
See: [attributes.md](observability/instrumentation/attributes.md#one-correlation-identifier)

**OBS-8 — Failures carry the catalog error fields.**
Rule: a failed unit of work sets `outcome` to failure plus the error fields, including `exception.expected` and a stable `exception.slug`. Classify every error code by impact (temporary or permanent) and actionability (user or team).
In code: an exception handler that only logs `exc_info=True`, or an error code with no slug, fails this rule.
See: [attributes.md](observability/instrumentation/attributes.md#attribute-catalog), [strategies.md](observability/instrumentation/strategies.md#what-to-instrument-first)

**OBS-9 — Jobs prove what they did.**
Rule: a cron run ends with one summary record: counts of ok, skipped, and failed, plus the ids that were not ok. If it has a deadline, it emits one evidence record shortly before it (units in flight, the dependency they wait on). Cron jobs send no heartbeat.
In code: a job that exits without a summary, or a cron job with a periodic heartbeat, fails this rule.
See: [strategies.md](observability/instrumentation/strategies.md#cron-jobs)

**OBS-10 — Trace non-request work by how it flows, not as one request.**
Rule: a request and response is one trace per request. Work that flows differently is traced per its own unit:
- Streaming pipeline: one trace per batch or message, read as a timeline across stages. Metrics link to sample traces with exemplars.
- Fan-out (scatter-and-gather): one root trace. Each child span carries its own attributes, and a summarizing span rolls them up for the root.
- Long-running or async work: link the producer and consumer traces, or keep one wide event and emit a heartbeat.

In code: a single span held open across a pipeline's stages or a long-running process fails this rule. So does async work whose consumer trace is not linked to its producer and that has no heartbeat.
See: [strategies.md](observability/instrumentation/strategies.md#pipelines)

**OBS-11 — Keep sensitive data out of telemetry.**
Rule: never emit secrets, credentials, tokens, raw personal data, unchecked query strings or headers, or full prompts and model outputs.
In code: logging a request body, `url.query`, or a header without an allow-list, or a raw email or name, fails this rule.
See: [attributes.md](observability/instrumentation/attributes.md#what-to-keep-out)

**OBS-12 — Alerts fire on user experience, not infrastructure.**
Note: provisional; this rule will be revised.
Rule: alert on SLOs, rates and ratios, and missed job runs, not on raw CPU, memory, or pod counts. Every alert has a runbook entry.
In code: a new alert on a raw infrastructure metric, or an alert with no runbook, fails this rule.
See: [analysis/strategies.md](observability/analysis/strategies.md#jobs-pipelines-and-admin-scripts)

---

## Deeper notes

| File | Read when |
| --- | --- |
| [instrumentation/attributes.md](observability/instrumentation/attributes.md) | Naming or adding an attribute, setting up correlation ids, or checking what must stay out of telemetry. The catalog is the single list of names. |
| [instrumentation/telemetry.md](observability/instrumentation/telemetry.md) | Choosing between logs, metrics, and traces, or deciding which signal fits a use case. |
| [instrumentation/strategies.md](observability/instrumentation/strategies.md) | Deciding what to instrument, setting sampling, or instrumenting a job or pipeline. |
| [analysis/strategies.md](observability/analysis/strategies.md) | Investigating an incident or checking a release. |
