# Telemetry: logs, metrics, traces

The three signals an application emits, what each is good at, and how to combine them. For attribute names see [attributes.md](attributes.md). For deciding what to instrument, see [strategies.md](strategies.md).

Treat each signal as a layer, not a copy of the others. Each answers a different question.

## Logs

A record of one unit of work at a point in time, with context on what happened and why.

- Best for: the detail behind one case. Why did this request fail? What did this client send?
- Weak at: trends. Counting free-text lines is slow and fragile.
- Write them structured: key-value pairs, not sentences. Unstructured text is hard to filter. A structured record is easy to query and to load into a backend table.
- Put the correlation identifier (such as a request id) on every record, so one operation's records can be isolated.
- Prefer one wide record per unit of work over many sparse lines.

## Metrics

A numeric measurement over time, stored as a time series. A record has a timestamp, name, value, type, and attributes.

- Best for: the aggregate view. Is the system healthy right now? Is it getting worse? Cheap to store, good for alerts and dashboards.
- Weak at: detail. A metric says that errors rose, not which request failed.
- Aggregating at collection time loses accuracy. Where you can, keep raw values and aggregate later, so the right method (sum, percentile, rate) can be chosen afterward.
- Keep high-cardinality values (user, session, trace id) off metric labels. They belong on events, logs and traces.

## Traces

The path of one request through the system, across processes, machines, and networks. A trace is made of spans. Each span has a trace id, span id, parent id, timestamp, and duration, and can carry a service name, span name, and attributes. The parent id lets a backend render the trace as a waterfall.

- Best for: where time went and which dependency failed in a multi-service flow.
- Weak at: aggregate trends, and cost at scale. Sample them (see [strategies.md](strategies.md#cost-and-sampling)).
- Create spans that are *interesting* (they affect performance) or *aggregable* (grouping by them shows a trend). Typical ones: HTTP handler, database query, external API call, cache lookup, queue publish, input validation, a service-layer business transaction.

## One event, three views

A wide event with a numeric attribute and a trace id can serve all three signals:

- A metric is derived from one numeric attribute with a chosen aggregation.
- A derived metric can be sliced by any other attribute, and the time interval can change without deploying new telemetry.
- The trace id links the event to its trace.

So prefer rich events at the source, and derive metrics from them where cost allows.

## Using them together

Start with the question, then pick the signal that answers it first.

| Question | First signal | Then |
|---|---|---|
| Is something wrong? | Metric (rate, latency percentile, volume) | |
| Where in the flow is it wrong? | Trace | Metric to see how common it is |
| What happened in this case? | Log, found by trace id | |
| What do the failing cases have in common? | Wide events grouped by attribute | Trace for a few examples |

### By use case

| Use case | Metrics | Traces | Logs |
|---|---|---|---|
| **Request/response API** | Request rate, error rate, latency percentiles per route | Trace at the request boundary, with spans for the database, cache, and external calls | One structured record per request, with route, outcome, and error code |
| **Business feature in the service layer** | Outcome counts per feature | Span per business transaction | Wide event per unit of work with feature, outcome, reason, and error code |
| **Cron job** | Last successful run time, run duration | Optional; one span per run is enough | Per-unit events, one final record per run, one evidence record before the deadline (see [strategies.md](strategies.md#cron-jobs)) |
| **Streaming pipeline** | Throughput and success/fail counts with low-cardinality attributes, with exemplars that point to a sample trace | A timeline of each item across stages | Records for the items that failed |
| **Asynchronous, long-running work** | Heartbeat and age of the oldest item | Producer and consumer traces, linked | One in-memory wide event per run, emitted at the end, plus the heartbeat |
| **AI model call** | Tokens, cost, latency, and error rate per model and prompt version | Span per model call, with spans for tool calls | Quality and feedback signals linked to the same trace |

### Rules of thumb

- Trace at the request boundaries, and layer aggregated metrics onto the traces.
- Do not emit the same fact in all three signals. Pick the one that fits, and link the others by identifier.
- Use metric exemplars where the backend supports them, so an alert can open a sample trace.
- If a signal answers no question you can name, do not add it.
