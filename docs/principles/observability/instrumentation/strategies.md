# Instrumentation strategies

Approaches for deciding what to instrument. This page is about instrumentation only. For reading the telemetry, see [analysis/strategies.md](../analysis/strategies.md). For what logs, metrics, and traces are and how to combine them, see [telemetry.md](telemetry.md).

## Auto and custom instrumentation

| Type | Covers | Limit |
|---|---|---|
| Auto | Broad, common operations: HTTP requests, database queries, calls to external vendors | Breadth only. It shows technical operations, not business ones. It is the skeleton. |
| Custom | Business operations: service layers, cron jobs, router logic | Needs deliberate design. It is the muscle on the skeleton. |

Start with what auto-instrumentation gives. Custom work is mostly about deciding what to take from that large volume and what business meaning to add. Add custom telemetry only for a gap that auto-instrumentation cannot show, such as a call that never returns, or a business outcome that is not a span.

Use OpenTelemetry APIs and libraries, so the backend can change without re-instrumenting.

## Keep improving it

Instrumentation is not finished at release. It improves like a feature, as understanding of user experience, performance, and incidents grows. Make a decision at each of these moments:

| Moment | Decision |
|---|---|
| New feature | Which crucial aspects of the feature to instrument |
| PR review | Whether the level of instrumentation is sufficient |
| Incident resolution | Which gaps the analysis found, and what to add so the next case is faster |

AI agents are well suited to the toil in this work, both for broad strategy and for specific telemetry changes.

## What to instrument first

Set priority by the feature and the cost of its failure.

- **Critical functions.** Instrument thoroughly, and first, the services that decide the core business operations of the product. Which ones are critical depends on the use case.
- **Error codes.** Collect application error codes from the service layer and business logic, with the context needed to diagnose the *why* behind an internal state. Classify each code in two ways:
  - Impact: temporary or permanent.
  - Actionable: controlled by the user, or by the development team.
- **Names and templates.** Design attribute names, naming conventions, and templates as part of this work. See [attributes.md](attributes.md).

## Cost and sampling

Cost has two parts. The obvious part is storage, memory, compute, bills, and labor. The hidden part is confusing data or disjointed backend storage, which delays finding an incident.

Judge telemetry on two dimensions:

- **Coverage of attributes.** Do not discard essential context.
- **Scaling.** Configure the amount of instrumentation for the user base and the product use case.

Decide on sampling where the data is emitted:

| When | Benefit | Risk | Examples |
|---|---|---|---|
| Before emission | Efficient on resources | Can miss anomalies and long tails during an incident, which may hit users hardest | Metrics, head-based sampling |
| After emission | Complete data | More volume to process | Tail-based sampling, which decides after seeing the whole trace or log record |

Prefer after-emission sampling for traces where the backend supports it, so errors and slow cases are kept.

## Jobs and pipelines

Not everything is a request. Pick the shape first, then the approach. Do not apply the cron job steps to a pipeline unchanged. In particular, a cron job should not use a heartbeat.

| Shape | Approach | Detail |
|---|---|---|
| Scheduled job that runs, finishes, and exits (cron job) | Service-layer events from the feature's code logic, then run-level records | [Cron jobs](#cron-jobs) |
| Streaming pipeline | A timeline of traces, with metric exemplars | [Pipelines](#pipelines) |
| Asynchronous or long-running work | Producer and consumer traces, or one wide event plus a heartbeat | [Pipelines](#pipelines) |
| CI/CD workflow, one-off admin script | Final record, plus who, what, and target for admin actions | [Other runs](#other-runs) |

## Cron jobs

Instrument where the code logic decides, not where infrastructure runs it. What matters depends on the feature and its workflow.

1. **Start from the feature's workflow.** Write down its steps and what a correct outcome means for each. Which steps matter depends on the feature and the cost of its failure.
2. **Instrument the service layer first.** Set boundaries from the feature design. A boundary is a unit of work with a meaningful outcome, for example one unit per client, per request, or per step. Rank boundaries by how much observability matters for them, starting with the critical functions. Emit one wide event per boundary, with an outcome and a reason (and an error code where one applies). Do not let a skip or a caught error pass without an event.
3. **Then cover the components the service depends on:** database, cache, message bus, external calls. Cover each only where it can explain a service-layer outcome. Use what auto-instrumentation already gives. Add only what it cannot show, such as a call that never returns, or pool acquire and release.
4. **Treat orchestration signals as context.** Pod, scheduler, and container fields can serve as correlation identifiers when the platform already supplies them. They do not replace service-layer events.
5. **Name each addition by the question it answers.** Note what would make you add more later.

Run-level records come out of the same boundaries. Do not design them separately:

- **Summary.** The per-boundary outcomes add up to one summary record at the end of the run: counts of ok, skipped, and failed, plus the identifiers that were not ok. A clean exit does not prove the work was correct, so the summary must show skips. A run with no summary crashed, hung, or is still going.
- **Evidence for a run that may not finish.** If the job has a deadline, the same boundaries tell you what to capture: which units are in flight and which dependency they wait on. Emit that once, shortly before the deadline, and only if the run is still going. Prefer this to a heartbeat, which adds a line to every healthy run.

## Pipelines

A pipeline is a chain of stages, and how it is built decides how to observe it. These are overview notes; detailed instructions are to be added. The service-layer first rule from the cron job steps still applies: define stage boundaries from the design, then cover the dependencies.

- **Streaming pipelines** (ETL, event-driven business, large-scale analytics). Show a timeline of traces in a stream-like way, not one trace with a root and child spans. Use metric exemplars to link a job's success or failure to a sample trace. Keep the attributes on those metrics low in cardinality.
- **Scatter-and-gather work.** Put all necessary attributes on each scattered child span. Let the root span, which represents the main request, collect the context from a summarizing span that rolls the children up.
- **Long-running or partly long-running work.** Either trace it as scatter-and-gather with producer and consumer traces, or hold one in-memory wide event that gathers the whole context and emit a heartbeat now and then. A heartbeat is worth its cost here, since a run can stay healthy for a long time without a final record. Treat a missing heartbeat as the signal.
- **Serverless.** A stateless SDK sets attributes and emits raw events to a separate collection layer (a stateful SDK and an OTel collector). Plan the infrastructure change this needs.
- **Kernel level.** Where you need observability inside the kernel, eBPF can capture it without interrupting or crashing the process.

## Other runs

- **CI/CD workflows:** one final record per run with outcome and duration, and a record per step so failing steps can be ranked.
- **Admin scripts:** record who (as a stable reference), what, and against which target.
