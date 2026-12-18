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

Every attribute name is lowercase and uses dots to show hierarchy: `namespace.name`, as in `service.build.id` or `trace.id`. Use an underscore only to join words inside one segment, as in `body_size` or `duration_ms`. Put the unit at the end of that segment. A name with no dot is allowed only when it is a single word with no namespace to put it in (`outcome`, `feature`, `error`).

## One correlation identifier

- Every unit of work gets one identifier at its entry point (a request, a job, a message). Use the W3C Trace Context trace id where you can, stored as `trace.id`.
- Propagate it everywhere the work goes: downstream HTTP calls, queue messages, background jobs, retries, and calls to external providers such as AI model APIs.
- Put it on every log line written during that work, as a named field, not inside free text.
- Pick one canonical name and one canonical value per record. If a platform adds its own id, record how the two relate, and never let two ids drift apart.
- Where work crosses a boundary that cannot carry the id (a vendor system), store both ids on your side of the boundary so they can be joined later.

## Attribute catalog

A menu of attributes, grouped by category. It is not a checklist. The names follow OpenTelemetry conventions where they exist. This catalog is the single list of shared names. Use each name as written, so a query can group by `service.name` across logs, traces, and events.

### How to read the catalog

Every attribute is only worth collecting if it answers a question you can name. If you cannot name one, leave it out.

Each group has a status:

| Status | Meaning |
|---|---|
| **Required** | Put it on every record of that kind. |
| **By shape** | Collect it when the work has that shape (a request, a job, an AI call, and so on). Skip it otherwise. |
| **Optional** | Collect it only when a specific question needs it. Teams may drop it without loss. |

Where the OpenTelemetry SDK or auto-instrumentation fills in a group, it is marked "usually collected by OTel". Check before adding it by hand.

Attributes for one project's own features are not in this catalog. See [Feature-specific attributes](#feature-specific-attributes).

Each category below has the same parts: what it is, when to use it, when to skip it, and a table of its groups. The "Use when" and "Skip when" lines name the groups they apply to.

### Identity and outcome

**What it is.** The facts that say which unit of work a record belongs to and how that work ended. They let you join records from different sources and count successes and failures.

**Use when.** Always. Every record needs them. Use `main` when wide events share a system with other logs and spans, so you can filter to the wide events alone.

**Skip when.** Never skip the required groups. Skip `session.id` where the work has no user session. Skip `main` where every record is a wide event, or where you do not emit other records alongside them.

| Group | Status | Attributes | What it tells you |
|---|---|---|---|
| Correlation | Required | `trace.id`, `span.id`, `session.id` | Which unit of work this record belongs to. `session.id` is a user session or conversation. See the correlation identifier section above. |
| Feature | Required | `feature` | The product feature the work belongs to. Define "feature" once. |
| Result | Required | `outcome`, `work.duration_ms` | How it ended and how long it took. `outcome` is success, failure, or a defined result code. It is set on every record. `error` and `exception.*` add detail only on failure. |
| Main event | By shape | `main` | Marks the wide event of a unit of work, such as the record that wraps a request, a response, or a background job such as a cron job. Set `main` to `true` on those records only, and leave it off all others. For a cron job, set it on the per-unit events and the run summary. |

#### Why `main` matters

Other logs and child spans carry some of the same attributes as the wide events. Filtering on `main = true` leaves only the wide events:

- Group them by name to see what work a service does.
- Get correct rates. A status code also appears on child spans for outgoing sub-requests, so an error rate without the filter is wrong.

### Service and code

**What it is.** The facts that say which service, release, and runtime produced the record. They let you tie a change in behavior to a build, a deployment, or a flag.

**Use when.**
- Always, for the service and build identity.
- Orchestration: the work runs in containers or on a cluster.
- Feature flags: flags change how the work behaves.
- Infrastructure: a problem might follow one instance or size.
- Dependencies: a dependency upgrade could change behavior.

**Skip when.**
- Build deployment fields: your pipeline cannot fill them in.
- Infrastructure: the platform already records it.
- Orchestration: OTel already collects it, so do not add it by hand.

| Group | Status | Attributes | What it tells you |
|---|---|---|---|
| Service | Required | `service.name`, `service.environment`, `service.team` | Which service and environment, and which team to page. |
| Build info | Required for `service.version` and `service.build.id`; the rest Optional | `service.version`, `service.build.id`, `service.build.commit`, `service.build.pr_url`, `service.build.deployment.time`, `service.build.deployment.owner`, `service.build.deployment.trigger`, `service.build.deployment.duration` | Which release produced the record, and how it was deployed. |
| Orchestration (usually collected by OTel) | By shape | `container.id`, `container.name`, `cluster.name`, `pod.name`, `cloud.zone`, `cloud.region` | Where it ran. Often serves as the run identifier for a job. See [strategies.md](strategies.md#cron-jobs). |
| Feature flags | By shape | One boolean per flag | Whether a flag was on. Lets you compare on against off. |
| Infrastructure | Optional | `instance.id`, `instance.cpu`, `instance.memory`, `instance.type` | Which instance and size ran it. |
| Dependencies | Optional | Versions of key dependencies | Which dependency versions were in use. |

### Request and execution flow

**What it is.** The facts about what came into the work, where the time went inside it, and what went wrong.

**Use when.**
- HTTP and route: the work is a web request.
- Timing: you cannot read each step's duration from a trace.
- Async request roll-ups: one unit of work makes many calls to databases or vendors, and the parent record should carry what its children did.
- Error: something failed.
- User agent: the work comes from client-facing apps, and a problem might follow a device, browser, or app version.

**Skip when.**
- HTTP, route, and user agent: the work is a job or an internal call that has no web request.
- Async request roll-ups: keep only the dependency types you actually use.

| Group | Status | Attributes | What it tells you |
|---|---|---|---|
| HTTP (usually collected by OTel) | By shape | `server.address`, `url.path`, `url.scheme`, `url.query`, `http.request.id`, `http.request.method`, `http.request.body_size`, `http.request.header.content-type`, `http.response.status_code`, `http.response.body_size`, `http.response.header.content-type` | What the request was and how the server answered. The status code does not replace `outcome`. Take care with `url.query` (see What to keep out). |
| Route | By shape | `http.route`, `http.route.param.id`, `http.route.query.sort_dir` | Which route handled it. Use the route template, not the raw path, so records group together. |
| Timing | By shape | `auth.duration_ms`, `payload_parse.duration_ms`, `sub_operation_a.duration_ms` | How long each step took. One `<step>.duration_ms` per sub-operation. |
| Async request | By shape | `stats.http_requests_count`, `stats.http_requests_duration_ms`, `stats.postgres_query_count`, `stats.postgres_query_duration_ms`, `stats.redis_query_count`, `stats.redis_query_duration_ms`, `stats.vendor_calls_count`, `stats.vendor_calls_duration_ms` | How many calls the unit of work made and how long they took. One count and one duration per dependency type. |
| Error | Required on failure | `error`, `exception.message`, `exception.type`, `exception.stacktrace`, `exception.expected`, `exception.slug` | What failed. `exception.expected` separates anticipated failures from bugs. `exception.slug` is a stable short code, safe to group by. Pair with the error code classes in [strategies.md](strategies.md#what-to-instrument-first). |
| User agent | Optional | `user_agent.original`, `user_agent.device`, `user_agent.os`, `user_agent.browser`, `user_agent.browser_version`, `user_agent.service`, `user_agent.service_version`, `user_agent.app`, `user_agent.app_version` | Which client sent the request. |

### User and business context

**What it is.** The facts about who or what the work affects: the user, their organization, their limits, and their locale. Use references, not raw identity.

**Use when.**
- User: the work is done for a user, and you can store the fields safely.
- Rate limit: you apply rate limits, and you want to see who is near a limit.
- Localization: behavior differs by language, country, or currency.

**Skip when.**
- Any group: you cannot name the question it answers.
- User fields you cannot store safely (see What to keep out).
- All of it, for system jobs that run for no user.

| Group | Status | Attributes | What it tells you |
|---|---|---|---|
| User | By shape | `user.id`, `user.type`, `user.auth_method`, `user.team.id`, `user.org.id`, `user.creation_timestamp`, `user.assumed`, `user.assumed_by` | Who is affected. `user.assumed` and `user.assumed_by` show support or admin staff acting as a user. |
| Rate limit | Optional | `ratelimit.limit`, `ratelimit.remaining`, `ratelimit.used`, `ratelimit.reset_at` | How close the caller is to a limit. |
| Localization | Optional | `localization.language_dir`, `localization.country`, `localization.currency` | The caller's language, country, and currency. |

### Operational

**What it is.** The state of the running process when the record was written: how long it has been up, and how much memory and CPU it uses.

**Use when.**
- The process is long-lived, and problems might depend on its age or resource use.
- Uptime: problems appear soon after startup.
- Process metrics: you need to link a slow or failed unit of work to memory, garbage collection, or event loop pressure.

**Skip when.**
- The process is a short job that starts and exits.
- A metrics system already records the same values.

| Group | Status | Attributes | What it tells you |
|---|---|---|---|
| Uptime | Optional | `uptime.sec`, `uptime.sec_log_10` | How long the process has been up. The log 10 value buckets uptime, so you can group by it. |
| Process metrics | Optional | `metrics.memory_mb`, `metrics.cpu_load`, `metrics.gc_count`, `metrics.gc_pause_time_ms`, `metrics.go_routines_count`, `metrics.event_loop_latency_ms` | A snapshot of the process at the time of the record. Pick the ones for your runtime. |

### AI model calls

**What it is.** The facts about one call to an AI model: who served it, what it used and cost, how it ended, and how good the result was.

**Use when.**
- The feature calls a model: take provider, model, prompt version, tokens, cost, and finish reason.
- Tool calls: the model calls tools.
- Evaluation: you measure quality and can link the score back to the same trace.

**Skip when.**
- The work makes no model call.
- Never store full prompts or outputs here (see What to keep out).

| Group | Status | Attributes | What it tells you |
|---|---|---|---|
| Model | By shape | `model.provider`, `model.name` | Who served the call and which model. |
| Prompt | By shape | `prompt.version` | Which version of the prompt or template was used. |
| Usage | By shape | `model.tokens.input`, `model.tokens.output`, `model.cost` | What the call used and cost. |
| Ending | By shape | `model.finish_reason` | Why generation stopped. |
| Tools | Optional | `model.tool_calls` | Which tools the model invoked. |
| Quality | Optional | `eval.score`, `eval.feedback` | How good the result was, linked back to the same trace. |

OpenTelemetry's GenAI semantic conventions cover many of these; check their current maturity before adopting them wholesale.

### Choosing from the catalog

- Start from the feature and its questions, then take the groups that answer them. A job needs the service, build, orchestration, timing, and error groups. It has little use for HTTP or user agent.
- Prefer attributes that vary across records. A value that is the same on every record does not help you slice.
- Keep each attribute's unit in its name (`_ms`, `_mb`, `_sec`), and keep the original value alongside any converted one.
- Check each attribute's cardinality and sensitivity before you add it.

## Feature-specific attributes

This catalog is shared across projects, so it holds no attributes for one project's features. A project adds its own, and keeps them in its own registry.

1. **Use a prefix.** Name each attribute `<feature>.<name>`, with the feature name as the namespace, for example `checkout.cart_size`. The naming convention and the uniqueness rule apply as usual.
2. **Keep a registry in the project.** Put one file in the project's documentation folder, with one row per attribute. It is the project's own list of what it emits. To find the folder, read the project's `AGENTS.md` or `CLAUDE.md`, and look for an existing registry there. If the project has no documentation folder, ask before creating one.

   | Name | Meaning | Unit | Type | Sensitive? | Owner |
   |---|---|---|---|---|---|
   | `checkout.cart_size` | Items in the cart at purchase | count | integer | no | the owning team |

3. **Check in this order before adding one.** First the project registry, then this catalog. Add a new row only if neither has it, and review the row in the pull request. For the cost of cardinality and sensitivity, see Choosing from the catalog.
4. **Promote it if it spreads.** If several projects need the same attribute, move it into this catalog.

Agents follow the same order. Never invent a second name for something already in the registry or the catalog.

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
