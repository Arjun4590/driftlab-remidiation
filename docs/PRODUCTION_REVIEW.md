# Production checklist review — 1 December 2026

This review maps the supplied 78-point checklist to the supported **single-host, single-workspace** deployment. It is not a declaration that an enterprise multi-tenant, multi-zone service has been implemented. Passing tests or scanners cannot establish that software has no defects or vulnerabilities.

**Code** means the repository supplies the control; verification details are in `VALIDATION.md`. **Partial** identifies a bounded implementation or a remaining gap. **Operator** requires deployment/account/organizational configuration. **Outside scope** means the architecture does not provide that feature. None of these labels certifies a deployed environment.

| # | Requirement | Assessment and evidence / next action |
| --- | --- | --- |
| 1 | Dependency timeouts | Code: explicit connect/read bounds for Ollama; SQLite lock/pool bounds. Read timeout is an inactivity bound, not a universal wall-clock deadline. |
| 2 | Backoff/jitter | Deliberately no automatic inference/HTTP retries; failures are visible. A future retry policy must use jitter and preserve evidence identity. |
| 3 | Retry budget | Automatic retry amplification is zero. Client retries of submissions use durable idempotency keys. |
| 4 | Circuit breakers | Partial: inference jobs fail independently; no general backend circuit breaker or fabricated fallback output. |
| 5 | Bulkheads | Partial: inference uses one worker; comparisons are bounded; model discovery has bounded network waits. Shared ASGI thread-pool capacity still needs workload testing. |
| 6 | Idempotency | Code: persisted keys/digests for runs and comparisons; required in server mode, duplicate replays return original evidence, conflicts return 409. Cancellation/login/logout do not create duplicate evaluation jobs. |
| 7 | Degradation | Code: model discovery failure does not discard successful core refresh results; synthetic evidence is never substituted. |
| 8 | Load shedding | Code: request, queue, task, observation, token and comparison limits. CPU/disk-based admission is not implemented. |
| 9 | Safe errors | Partial: request IDs and generic unexpected errors; input/domain failures remain descriptive. Logs/raw failure evidence are operator-sensitive and can contain backend diagnostics. |
| 10 | Shutdown | Code: Uvicorn drains HTTP; worker stops between generations, retaining resume state; bounded wait. Noncooperative custom code may require termination. |
| 11 | Secrets | Code: runtime injection, ignored secret files, redacted history scanning in CI. A clean scan is not proof no secret was ever exposed; rotate any discovered secret and review history separately. |
| 12 | Secret delivery | Code/Operator: environment or key file; vault integration/rotation scheduler is external. |
| 13 | Input validation | Code: Pydantic, bounded request bodies, task/generation validation, JSON/JSONL validation. |
| 14 | Query safety | Code: ORM/parameterized values; schema identifiers are fixed internal constants. |
| 15 | Authentication | Partial: shared bearer key and signed expiring secure sessions, login throttling. No password database, individual accounts or refresh-token service. |
| 16 | Object ownership | Outside scope: every authenticated team member shares full workspace access; do not use for mutually untrusted tenants. |
| 17 | Throttling | Partial: process-local IP buckets, queue and comparison limits; no per-user/global distributed limiter. Proxy forwarding must be explicitly trusted. |
| 18 | TLS | Operator: Caddy HTTPS example; internal Ollama may use trusted local HTTP. Configure authenticated/encrypted networking across untrusted hosts. |
| 19 | At-rest encryption | Operator: encrypt host volumes/backups and manage keys. SQLite/archive files are not application-encrypted. |
| 20 | CORS | Code: explicit origins and credential controls; same-origin deployment. |
| 21 | Security headers | Code: CSP/HSTS/nosniff/frame restrictions for application responses; proxy/error-page headers must also be reviewed. |
| 22 | Least privilege | Code/Operator: UID10001, dropped capabilities/read-only root in Compose; local SQLite files have no separate DB role system. |
| 23 | Segmentation | Operator: API loopback binding/TLS proxy; keep inference/storage private and configure host firewall. |
| 24 | Dependency/image scans | Code: npm/pip audits, critical image vulnerability gate; optional embedding stack needs separate auditing. |
| 25 | Quality gates | Code/Operator: tests/lint/build/SAST/secret/image checks; publication requires all seven jobs. Protect branches to enforce merge restrictions. |
| 26 | Locks | Code: uv and npm locks, hashed core export, pinned build backend and workflow actions. Base image digests remain operator inventory. |
| 27 | Immutable artifacts | Code: SHA-linked release metadata/checksums; promote the exact CI distribution pair; SHA-labeled container. No public image registry promotion is configured. |
| 28 | Environment parity | Partial: Python matrix and Linux container smoke. Validate actual CPU/GPU/OS/backend/storage topology in staging. |
| 29 | Progressive delivery | Outside scope: single-instance service uses maintenance-window replacement; no canary orchestration. |
| 30 | Feature switches | Partial: startup configuration and worker disable; no runtime flag-management service. |
| 31 | Fast rollback | Partial: backup/restore and prior artifact procedure. No verified universal two-minute RTO. |
| 32 | Release windows | Operator: choose staffed maintenance windows and review workspace size before rollout. |
| 33 | Expand/contract | Partial: additive versioned migrations and backup rollback; concurrent mixed application versions are unsupported. |
| 34 | Concurrent indexes | Outside scope: SQLite maintenance migration; no PostgreSQL concurrent-index promise. |
| 35 | Pooling | Code: bounded SQLAlchemy connection pool and SQLite busy timeout; PgBouncer does not apply to SQLite. |
| 36 | PITR/scheduled snapshots | Partial: consistent snapshot command; scheduler, WAL archiving and PITR are not supplied. |
| 37 | Restore drill | Code: isolated restore/corruption/traversal tests. Operator must measure RTO/RPO on representative real backups. |
| 38 | Geographic backup | Operator: encrypted off-host replication and retention. |
| 39 | Duplicate delivery | Code: resume seeds/cache, worker ownership, database uniqueness, idempotent admission; concurrent replay tests. |
| 40 | Poisoned jobs | Partial: failures become terminal, retain errors, and do not block later jobs; no automatic retry/DLQ/alert service. |
| 41 | Retention | Operator: no automatic deletion of research evidence. Define retention, archive and disk alerts before service launch. |
| 42 | Primary keys | Code: UUID-based identifiers, including full 128-bit UUIDs for new runs/comparisons; old IDs remain valid. |
| 43 | JSON logs | Code: time, severity, logger, service/version and request context; ship/retain logs externally. |
| 44 | Trace propagation | Partial: generated request IDs reach errors/logs; no distributed tracing across model backend/database. |
| 45 | PII minimization | Partial: request bodies/headers/query strings are excluded from request logs. Exceptions/adapters may contain sensitive diagnostics; protect and review log access. |
| 46 | Probes | Code: separate liveness/database-worker readiness. Ollama discovery can fail while stored evidence remains available. |
| 47 | Golden signals | Partial: evaluation quality/latency and request logs; not a real-time infrastructure monitoring dashboard. |
| 48 | Dependency metrics | Partial: per-generation latency/errors; no full dependency telemetry exporter. |
| 49 | Exceptions | Partial: structured stack traces/request IDs/version; external aggregation/redaction policies are operator work. |
| 50 | Actionable alerts | Operator: define SLO alerts and routing; no notification service configured. |
| 51 | External uptime | Operator: configure external checks for your domain/TLS; not a local unit test. |
| 52 | Peak/soak tests | Open: no representative load envelope or soak results claimed. Concurrency/recovery tests are functional checks. |
| 53 | Query plans | Partial: indexed keys and bounded query regression checks; no exhaustive query-plan/load audit. |
| 54 | N+1 queries | Code: run list uses batched counts/eager relationships with a bounded SQL-query test; comparison scores use joined queries. |
| 55 | Caches | Partial: file-mtime manifest summary cache; no Redis/CDN requirement for the local architecture. Evidence is not cached as fabricated data. |
| 56 | Pagination/compression | Code: limit/offset and observation totals, gzip for larger responses. UI shows bounded recent history and labels partial pages. |
| 57 | Quotas | Code/Operator: Compose CPU/memory/PID/tmpfs limits; host/model backend needs its own budgets. |
| 58 | Autoscaling | Outside scope: one worker and SQLite; do not horizontally replicate this service. |
| 59 | Multi-zone | Outside scope: no multi-zone/HA claim. |
| 60 | Asset versions | Code: hashed JS/CSS and package validation of referenced assets; protected/no-store evidence responses. |
| 61 | DNS failover | Operator: domain/DNS/TTL/runbook; no hosted DNS provider configured. |
| 62 | WAF/DDoS | Operator: edge protection when exposing a real service; application rate limits do not stop volumetric attacks. |
| 63 | Client failures | Code: request timeouts, explicit offline state, actual job polling, safe render error boundary; no optimistic fake evidence. |
| 64 | Indexing | Code: noindex/nofollow response header for the private workspace. Public marketing SEO/sitemaps are not part of this app. |
| 65 | IaC | Partial: versioned Docker/Compose/Caddy; no cloud account/network Terraform stack. |
| 66 | Infrastructure drift | Operator: no cloud drift detector. |
| 67 | Boot validation | Code: settings, key length, mode, explicit hosts/origins and policy validation; fail startup on invalid required configuration. |
| 68 | Spending alerts | Operator: inference/cloud provider budgets; there is no billing account integration. |
| 69 | Privacy obligations | Operator: assess deployment data, jurisdiction and deletion/retention duties. No privacy-law compliance certification or per-user account deletion exists. |
| 70 | Immutable audit | Outside scope: hashes/checksums identify/catch corruption; evidence is not a signed, append-only administrative audit trail. |
| 71 | Licenses | Partial: project MIT, distribution metadata validation; review dependency/model/dataset and optional-stack licenses for intended use. |
| 72 | Legal disclosures | Operator: site-specific terms/privacy/cookie disclosures need an owner's data-use policy; do not fabricate them from code. |
| 73 | SLOs | Operator: define measured service targets and error budget for your actual capacity. No 99.9% promise is supplied. |
| 74 | Owners | Operator: assign engineering/storage/security owners and verified contact routes. |
| 75 | Runbooks | Code/Operator: operations/recovery/publishing guides; connect them to actual alerts and owners. |
| 76 | On-call | Operator: staffing and escalation cannot be provisioned from this repository. |
| 77 | Failure drills | Partial: restart, cancellation, corruption and worker-ownership tests; no production GameDay or network-partition exercise claimed. |
| 78 | Postmortems | Operator: use your incident review process and record measurable corrective actions. |

## Launch conditions

Before an internet-facing service: finish registry/environment/branch protections in `PUBLISHING.md`; provision HTTPS and a strong secret; encrypt and back up storage off-host; rehearse a restore and migration rollback; assess expected peak/soak load; configure operational monitoring/owners and applicable data policies. If individual authorization, HA or horizontal scaling are required, this release is not the right deployment architecture without further development.
