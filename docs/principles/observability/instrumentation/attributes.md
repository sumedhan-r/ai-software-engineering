# Attributes

What each telemetry record should carry so records from different sources can be joined and sliced the same way. Applies to logs, traces, events, and the telemetry of AI model calls.

## Keep every attribute unique

One meaning, one name. Never emit the same fact under two names, or use one name for two things.

Duplicates make analysis and debugging unreliable. A query on one name misses records that used the other. Two copies of a fact can disagree. One name with two meanings mixes unlike values in a single chart.

- Search this document and the code for an existing attribute before you add one.
- Use catalog names as written. Do not also emit a second spelling, such as `service` next to `service.name`.
- Keep one list of names in source code, and check new names against it in review.
- Do not change a name's meaning or unit. Add a new name and retire the old one.

## Naming convention

- Lowercase, with dots to show hierarchy: `namespace.name`, as in `service.build.id` or `trace.id`.
- An underscore only joins words inside one segment, as in `body_size` or `duration_ms`.
- A measured value ends with its unit, in the same segment: `_ms`, `_sec`, `_mb`, `_usd`. Keep the original value alongside any converted one.
- An attribute that belongs to one feature uses the feature's name as its namespace, as in `greetings.language`.
- A name with no dot is allowed only for a single word with no namespace to put it in (`outcome`, `feature`, `error`).
- HTTP header names keep their own spelling after the prefix, as in `http.request.header.content-type`.

## One correlation identifier

- Every unit of work gets one identifier at its entry point (a request, a job, a message). Use the W3C Trace Context trace id where you can, stored as `trace.id`.
- Propagate it everywhere the work goes: downstream HTTP calls, queue messages, background jobs, retries, and calls to external providers such as AI model APIs.
- Put it on every log line written during that work, as a named field, not inside free text.
- Pick one canonical name and one canonical value per record. If a platform adds its own id, record how the two relate, and never let two ids drift apart.
- Where work crosses a boundary that cannot carry the id (a vendor system), store both ids on your side of the boundary so they can be joined later.

## Attribute catalog

A menu of attributes worth collecting, grouped by what they describe. It is not a checklist. Add a group when a question needs it (see [strategies.md](strategies.md)). The names follow OpenTelemetry conventions where they exist. This catalog is the single list of names. Use each name as written, so a query can group by `service.name` across logs, traces, and events.

`outcome` is not a duplicate of `error` or `exception.*`. Those add detail on failure: the error flag, the type, and the message. Emit them only when something failed. Transport-level results, such as the HTTP status code, keep their own attributes and do not replace `outcome`.

"Usually collected by OTel" means the SDK or auto-instrumentation fills it in. Check before adding it by hand.

### Identity and outcome

| Group | Attributes | Notes |
|---|---|---|
| Correlation | `trace.id`, `span.id`, `session.id` | `session.id` is a user session or conversation. See the correlation identifier section above. |
| Feature | `feature` | The product feature the work belongs to. Define "feature" once. |
| Result | `outcome`, `work.duration_ms` | `outcome` is success, failure, or a defined result code. `work.duration_ms` is the elapsed time of the unit of work. |

### Service and code

| Group | Attributes | Notes |
|---|---|---|
| Service | `service.name`, `service.environment`, `service.team` | `service.team` is the team that manages development. It tells you who to page. |
| Infrastructure | `instance.id`, `instance.cpu_count`, `instance.memory_mb`, `instance.type` | Shows whether a problem follows one instance or a size. |
| Orchestration (usually collected by OTel) | `container.id`, `container.name`, `cluster.name`, `pod.name`, `cloud.zone`, `cloud.region` | Often serves as the run identifier for a job. See [strategies.md](strategies.md#cron-jobs). |
| Build info | `service.version`, `service.build.id`, `service.build.commit`, `service.build.pr_url`, `service.build.deployment.time`, `service.build.deployment.owner`, `service.build.deployment.trigger`, `service.build.deployment.duration_sec` | Lets you tie a change in behavior to one release. |
| Feature flags | One boolean per flag | Lets you compare flag on against flag off. |
| Dependencies | Versions of key dependencies | |

### Request and execution flow

| Group | Attributes | Notes |
|---|---|---|
| HTTP (usually collected by OTel) | `server.address`, `url.path`, `url.scheme`, `url.query`, `http.request.id`, `http.request.method`, `http.request.body_size`, `http.request.header.content-type`, `http.response.status_code`, `http.response.body_size`, `http.response.header.content-type` | Take care with `url.query` (see What to keep out). |
| User agent | `user_agent.original`, `user_agent.device`, `user_agent.os`, `user_agent.browser`, `user_agent.browser_version`, `user_agent.service`, `user_agent.service_version`, `user_agent.app`, `user_agent.app_version` | Shows whether a problem follows a device, browser, or app version. |
| Route | `http.route`, `http.route.param.id`, `http.route.query.sort_dir` | Use the route template, not the raw path, so records group together. |
| Timing | `auth.duration_ms`, `payload_parse.duration_ms`, `sub_operation_a.duration_ms` | One `<step>.duration_ms` per sub-operation. Shows which step is slow without a trace. |
| Async request | `stats.http_requests_count`, `stats.http_requests_duration_ms`, `stats.postgres_query_count`, `stats.postgres_query_duration_ms`, `stats.redis_query_count`, `stats.redis_query_duration_ms`, `stats.vendor_calls_count`, `stats.vendor_calls_duration_ms` | Roll-ups of the calls made during one unit of work, one count and one duration per dependency type. They let the parent record carry what its children did. |
| Error | `error`, `exception.message`, `exception.type`, `exception.stacktrace`, `exception.expected`, `exception.slug` | `exception.expected` separates anticipated failures from bugs. `exception.slug` is a stable short code, safe to group by. Pair with the error code classes in [strategies.md](strategies.md#what-to-instrument-first). |

### User and business context

| Group | Attributes | Notes |
|---|---|---|
| User | `user.id`, `user.type`, `user.auth_method`, `user.team.id`, `user.org.id`, `user.creation_timestamp`, `user.assumed`, `user.assumed_by` | `user.assumed` and `user.assumed_by` show support or admin staff acting as a user. Use references, not raw identity. |
| Rate limit | `ratelimit.limit`, `ratelimit.remaining`, `ratelimit.used`, `ratelimit.reset_at` | Shows who is near a limit before they hit it. |
| Localization | `localization.language_dir`, `localization.country`, `localization.currency` | |

### Feature attributes

Attributes that only one feature emits. Add a row when a feature needs its own names, using the feature name as the namespace.

| Feature | Attributes | Notes |
|---|---|---|
| Greetings | `greetings.language`, `greetings.name_length` | The requested language, and the length of the name rather than the name itself. |
| Demo | `demo.*` | Only for the reference demo endpoints that show the telemetry API. Never copy these names into a real feature. |

### Operational

| Group | Attributes | Notes |
|---|---|---|
| Uptime | `process.uptime_sec`, `process.uptime_sec_log10` | The log 10 value buckets uptime, so you can group by it. It shows problems that appear soon after startup. |
| Process metrics | `metrics.memory_mb`, `metrics.cpu_load`, `metrics.gc_count`, `metrics.gc_pause_time_ms`, `metrics.go_routines_count`, `metrics.event_loop_latency_ms` | A snapshot of the process at the time of the record. Pick the ones for your runtime. |
| Telemetry exporters | `telemetry.exporter.provider`, `telemetry.exporter.count`, `telemetry.exporter.endpoint`, `telemetry.exporter.insecure`, `telemetry.exporter.live_metrics`, `telemetry.exporter.pretty_print` | Written by the telemetry setup itself, so you can see which exporters started. Never log the exporter's full configuration: it holds connection strings and auth headers. |
| Filtering attribute | `main` | A flag for filtering. The source notes do not define it further; define it locally, for example to mark the record that represents the whole unit of work. |

### AI model calls

| Attribute | Meaning |
|---|---|
| `model.provider`, `model.name` | Who served the call and which model |
| `prompt.version` | Version of the prompt or template used |
| `model.tokens.input`, `model.tokens.output`, `model.cost_usd` | Usage and cost of the call |
| `model.finish_reason` | Why generation stopped |
| `model.tool_calls` | Tools the model invoked |
| `eval.score`, `eval.feedback` | Quality signals, linked back to the same trace |

OpenTelemetry's GenAI semantic conventions cover many of these; check their current maturity before adopting them wholesale.

### Choosing from the catalog

- Start from the feature and its questions, then take the groups that answer them. A job needs the service, build, orchestration, timing, and error groups. It has little use for HTTP or user agent.
- Prefer attributes that vary across records. A value that is the same on every record does not help you slice.
- Check each attribute's cardinality and sensitivity before you add it.

## Wide events over thin ones

Prefer one rich record per unit of work, with many attributes, over many sparse ones. Each extra attribute is another way to slice the data later. Cardinality is acceptable on events, and is the reason to keep high-cardinality values (user, session, trace id) on events and out of metric labels.

## What to keep out

- Secrets, credentials, and tokens.
- Raw personal data. Hash or reference it. This includes `user.*` values, and the `user_agent` fields when they identify a person.
- Query strings and headers from `url.query` and `http.*.header.*` unless you have checked them for tokens and personal data. Allow-list the ones you keep.
- Stack traces and exception messages that embed user input.
- Full prompts and model outputs unless there is a decision on retention, redaction, and access. Prefer lengths, hashes, or references to a controlled store.

## Check that it works

Measure coverage instead of assuming it: for each source, the share of records that carry a non-empty correlation identifier. Gaps usually sit at asynchronous boundaries, startup and health-check noise, and third-party libraries that log without context. Track coverage over time and treat a drop as a defect.
