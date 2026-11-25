# Section B: Core Competencies, AI Reasoning & Scenarios

## Q1 — Cart Mutation: Technical Justification

In `Q1-UI-Automation/tests/test_q1_cart_mutator.py`, Playwright intercepts the `PUT /api/cart/items/cart-prod-101-M/quantity` network response via `page.route` after the backend increments quantity from `1` to `2` (`₹4,998`) and mutates `items[0].quantity` on the wire to `2.5`. In `cart.js`, `validateCartPayload()` enforces `Number.isInteger(item.quantity)` and rejects the fractional payload (`Integrity failure: quantity for item 'cart-prod-101-M' is non-integer (2.5)`). `showCartError()` immediately mounts `#cart-error-banner` (`role="alert"`), and `renderCart(lastValidCartState)` preserves the prior UI quantity (`1`) and subtotal (`₹2,499`), confirmed by explicit assertions. This is a **secure client-side fallback**, not a silent failure: corrupted data never enters DOM state, while the backend state remains at `quantity = 2` (UI preservation is client-side, not a server rollback). Clicking **Reconcile Cart** triggers `reconcileCart()` (`GET /api/cart`), clearing the banner and syncing the UI to `2` (`₹4,998`).

---

### Q4. Architectural Critique: The "Hallucinating" Agentic Pipeline

#### 1. Structural Blind Spot & Echo Chamber
The blind spot is lacking an independent specification oracle. Because the AI test generator inspects developer code directly to write its suites, assertions validate the implementation rather than intended requirements. Any committed flaw (e.g., race conditions or missing constraints) gets codified as expected behavior, producing a green Silent Regression Pass and an echo chamber of false-positive approvals.

#### 2. Independent Continuous Validation Gate
1. **Spec-Only Generation:** Derive acceptance and property tests strictly from OpenAPI contracts and product requirements without access to PR implementation ASTs.
2. **Differential Validation:** Cross-check outputs against independent black-box invariants.
3. **Mutation Gate:** Inject synthetic code mutants; if tests still pass, fail CI for weak assertions.

---

### Q5. Log File Analysis: Asynchronous Processing Memory Starvation

#### 1. True Root Cause of Crash
The log shows Node.js V8 heap exhaustion (`FATAL ERROR: Ineffective mark-compacts near heap limit Allocation failed - JavaScript heap out of memory`, invoking `node::Abort()` / `FatalProcessOutOfMemory`). Upstream database disconnection (`MongooseError: Connection closed by server topology`) triggered unhandled promise rejections without backpressure or circuit breaking. Concurrent requests inside `/v1/telemetry-processor` continuously queued microtasks, creating a 27,450-item unresolved microtask backlog in the event loop. Because microtasks preempt I/O and hold lexical closures and request buffers in memory, GC mark-compact cycles failed to reclaim heap, crashing the container.

#### 2. Why Classic Staging UI Automation Missed This
Staging UI automation runs low-concurrency, sequential happy-path browser workflows against stable, well-provisioned databases. It verifies isolated UI state rather than sustained throughput or injected topology disconnects, so backpressure leaks and microtask queues never build up before production.

---

### Q6. AI Code Safety Review & Prompt Refactoring

#### 1. Security Flaw Identification
The function introduces Critical SQL Injection (`CWE-89`). Both `log_category` and `user_input_date` are interpolated directly into `raw_query` using Python f-strings (`WHERE category = '{log_category}' AND created_at = '{user_input_date}'`). Crafted inputs (e.g., `' OR '1'='1' --`) can bypass filters or execute arbitrary SQL commands.

#### 2. Refactored System-Level Developer Prompt
```text
Role: Strict Secure Database Engineer.
Mandatory Constraints:
1. NEVER construct SQL queries using f-strings, %, .format(), or + concatenation.
2. ALWAYS emit static SQL strings with driver placeholders (%s or ?) and pass inputs as a separate parameter tuple to cursor.execute(sql, params).
3. Enforce strict input validation (regex/enum for category; datetime.date.fromisoformat for dates) prior to query execution.
4. Bind connections to least-privilege, read-only database roles. Refuse any request requiring raw string SQL assembly.
```

---

### Q7. Flaky Test Code Review & Asynchronous Synchronization

#### 1. Technical Reasons for Intermittent Cloud CI Failures
1. **Static Sleep Race:** `Thread.sleep(8000)` blindly assumes authorization completes in 8 seconds. Shared CI containers experience CPU throttling and network jitter, delaying the banner beyond 8 seconds and causing a false miss.
2. **Immediate Non-Waiting Poll:** `findElements(...).size() > 0` returns immediately with zero retry.
3. **Aborted State on Refresh:** When missed, `driver.navigate().refresh()` aborts in-flight auth handshakes and exits without clicking `.proceed-btn`.

#### 2. Non-Blocking Conditional Polling Rewrite
```java
driver.get("https://secure-portal.com/auth-dashboard");
WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(15));
wait.pollingEvery(Duration.ofMillis(200));
wait.until(ExpectedConditions.visibilityOfElementLocated(By.id("auth-success-banner")));
WebElement proceedBtn = wait.until(
    ExpectedConditions.elementToBeClickable(By.className("proceed-btn"))
);
proceedBtn.click();
```

---

### Q8. Systems Concurrency & DB Pool Starvation

#### 1. Triage Strategy (Slow Query Leak vs. Thread Pool Ratio)
1. **Connection Leak Isolation:** Run a single test sequence repeatedly while tracking open DB sessions. If leased connections never return to the idle pool after HTTP completion, an unclosed handle or uncommitted transaction leak exists.
2. **Thread-to-Pool Ratio Test:** Execute 100 concurrent calls while logging query duration (`pg_stat_statements` / slow-query logs). If DB queries finish in <10ms while threads block 15,000ms waiting on `HikariPool-1`, the gateway worker pool vastly exceeds the database connection pool limit rather than queries running slowly.

#### 2. Exact Connection Pool Metrics
Inspect HikariCP MBean telemetry and logs:
- `ActiveConnections` pinned at `TotalConnections` (maximum pool size) with `IdleConnections == 0`.
- Spiking `ThreadsAwaitingConnection` confirming blocked callers timing out at 15,000ms.
- `ConnectionTimeout` counts and `leakDetectionThreshold` stack traces pinpointing unclosed leases.

---

### Q9. Operational Ambiguity: The CSS Canvas Blank-Out

#### 1. Why Functional Tests Passed Unnoticed
Standard functional assertions verify DOM node presence (`locator.count() > 0`) or text properties inside memory. During a CSS-in-JS runtime compilation crash, the component tree still mounts in the DOM, but styles fail to attach—collapsing containers to `0x0` pixels, `display: none`, or `opacity: 0`. Because neither HTTP status errors nor unhandled DOM exceptions fired, DOM-only functional assertions reported 100% green passes on a visually blank page.

#### 2. Structural Triage & Pre-Deployment Validation Gate
1. **Console Error Telemetry:** Attach `page.on('console')` listeners to fail builds on CSS-in-JS compilation errors.
2. **Rendered Geometry & Paint Assertions:** Assert non-zero viewport dimensions and visible computed styles via `boundingBox()` (`width > 200 && height > 150`) and `getComputedStyle`.
3. **Visual Snapshot Diffing:** Run `expect(page).toHaveScreenshot()` against baseline images before deployment.

---

### Q10. Next-Generation Agentic Loops: Handling Autonomic Escapes

#### 1. External Architectural Boundary Layer
1. **Isolated Sandboxed Execution:** Run agents in ephemeral containers with read-only base mounts, dropped Linux capabilities, strict CPU/budget caps, and no direct production credentials.
2. **Git & API Proxy Rate-Limiting:** Interpose a credential-brokering proxy enforcing hard quotas (max 3 branches, 5 commits, and bounded CI runs per task/hour), halting loops on breach.
3. **Human Merge Gate:** Block direct main/release pushes; require human PR approval.

#### 2. Agentic Hallucination Loop Telemetry
Trigger automated circuit-breaker halts on:
- **Branch/Commit Velocity:** >2 branches or repeated identical commits within 5 minutes.
- **Zero-Progress Retry Loops:** Consecutive identical test failures (≥ 3) across edits.
- **Oscillating Diff Churn:** High semantic diff overlap reverting/rewriting the same lines.
- **Token & Compute Burn Rate:** Anomalous API cost or CI minute spikes per incident.

---

### Q11. Test Selection Engines & Code Impact Metrics

#### 1. AST Git Diff Mapping Engine
1. **Semantic Diff Extraction:** Parse `git diff` using language-specific AST parsers (Tree-sitter) rather than raw line diffs to identify modified function/class signatures and ignore comments or formatting.
2. **Call-Graph & Coverage Index:** Map changed symbols through a static AST import/call graph combined with per-test runtime coverage traces stored from prior full runs, selecting only test suites traversing affected nodes.

#### 2. Preserving System Integration Coverage
Implement a tiered execution strategy:
- **PR Fast Gate:** Run AST-impacted tests plus mandatory smoke/contract checks (<5 min feedback).
- **High-Risk Blast-Radius Override:** Trigger full regression whenever shared schemas, auth middleware, DB migrations, or core configs change.
- **Scheduled Full Regression:** Run the complete 2,500-suite regression nightly and prior to release promotion.

---

### Q12. Self-Healing Mechanics: Preventing Dangerous Mappings

#### 1. Flaw in Threshold Calculations
The self-healer relied on unweighted visual and CSS class heuristics (`.btn-danger` plus coordinate proximity) while using an overly permissive single confidence threshold. Without verifying accessible text, semantic intent, or action criticality, a missing `#confirm-vault-wipe` button matched the nearest destructive modal control by styling similarity alone.

#### 2. Contextual Confirmation Protocol & Scoring Algorithm
1. **Neighbor & Semantic Verification:** Score accessible name (`aria-label`/text), semantic verb intent, parent modal heading context, and structural DOM path:
   `Confidence = 0.45(TextSemanticSim) + 0.30(NeighborContext) + 0.25(DOMHierarchy)`
2. **Risk-Tiered Safeguards:** Normal navigation allows `Confidence >= 0.85`; irreversible/destructive classes (`.btn-danger`, keywords `wipe`, `delete`, `drop`) are strictly blocked from autonomous self-healing—halting the run with a candidate diff and requiring explicit engineer review.

---

### Q13. Model Context Protocol (MCP) Secure Tool Architecture

#### 1. Hardened MCP JSON Schema
```json
{
  "name": "read_app_log_tail",
  "description": "Read-only retrieval of trailing lines (max 200) from allowlisted container logs. No shell or mutations.",
  "input_schema": {
    "type": "object",
    "additionalProperties": false,
    "properties": {
      "log_file": {
        "type": "string",
        "enum": ["app.log", "error.log", "worker.log"]
      },
      "lines": {
        "type": "integer",
        "minimum": 1,
        "maximum": 200,
        "default": 100
      }
    },
    "required": ["log_file"]
  }
}
```

#### 2. Server-Side Enforcement
Replace shell subprocess execution completely with native file I/O (`open()` + bounded ring-buffer tail of 200 lines) inside a fixed root directory (`/var/log/app/`). Canonicalize paths using `os.path.realpath()`, verify prefix containment, strip arbitrary arguments (`additionalProperties: false`), and run under a read-only filesystem mount—preventing command chaining (`|`), deletions, or path traversal.

---

### Q14. Systems Scalability: Handling Massive Triage Spikes

#### 1. Horizontally Scalable Ingestion Architecture
1. **Fast Edge Ingestion & Blob Offload:** `/api/v2/log-parser` validates payloads, streams base64 screenshots directly to object storage (S3/MinIO), and publishes compact metadata events onto Apache Kafka—returning HTTP `202 Accepted` immediately.
2. **Decoupled Worker Pool & Dedup Cache:** Horizontally auto-scaling Kubernetes workers consume Kafka partitions asynchronously. A Redis fingerprint cache hashes normalized stack traces so duplicate failures across 20,000 payloads coalesce without redundant processing.

#### 2. Protecting LLM Quotas & Downstream Databases
- **Token-Bucket Rate Limiter:** Redis-backed distributed rate limiters pace worker requests within external LLM RPM/TPM quotas, queueing excess jobs in Kafka with jittered backoff.
- **Batched Inference & DB Pooling:** Workers summarize once per unique trace fingerprint, writing results via PgBouncer connection pooling with bounded batch upserts.

---

### Q15. Distributed Tracing & Transaction Span Analysis

#### 1. Collapsing Microservice
The transaction collapses in **InventoryDB** inside **OrderEngine** (`Span 5`: `UPDATE stock SET qty = qty - 1 ---> ERROR (Lock Wait Timeout Exceeded) (1315ms)`), propagating failure through `OrderEngine` (1435ms) and causing `API-Gateway` to return HTTP 500 (1450ms).

#### 2. Distributed Correlation Across Service Boundaries
`API-Gateway` creates a root W3C `traceparent` (`trace_id` + root `span_id`), propagating it via HTTP/gRPC headers to `IdentityService`, `OrderEngine`, `LedgerService`, and `InventoryDB`. Each hop emits child spans carrying the shared `trace_id` and `parent_span_id`, letting OpenTelemetry reconstruct the causal tree.

#### 3. Technical Triage Notes
- **Issue:** Contended row-level locks (`Lock Wait Timeout Exceeded`) on hot inventory SKUs held across multi-step checkout transactions.
- **Action:** Inspect `SHOW ENGINE INNODB STATUS` and lock-wait graphs for missing indexes, inconsistent lock ordering, or `SELECT ... FOR UPDATE` held during external calls; adopt short atomic updates or optimistic locking (`WHERE qty >= 1 AND version = ?`).

---

### Q16. Cognitive Prompt Critiques: The Refinement Loop Failure

#### 1. Critique & Context Degradation
Vague requests plus reactive complaints ("that doesn't work", "fix it") poison the context window with contradictory failed patterns and shift model attention toward apologetic guesswork. The developer omitted log line formats, regex engine flavor, recursion/nesting depth, and concrete negative/positive exemplars.

#### 2. High-Fidelity Few-Shot & CoT Prompt
```text
Role: Senior Observability Engineer.
Task: Write a PCRE2 regex (dotAll/s + multiline/m) capturing multi-line JSON objects embedded in timestamped logs.
Step-by-step CoT:
1. Anchor line prefixes matching ISO-8601 (`^\d{4}-\d{2}-\d{2}T[\d:.]+Z\s+\[\w+\]\s+`).
2. Match outermost `{...}` using balanced recursion (`(?R)`), respecting escaped quotes inside strings.
3. Exclude non-JSON text lines.
Exemplar:
Input: "2026-11-24T09:12:01Z [ERR] {\n  \"meta\": {\"id\": 9}\n}"
Pattern: /(?m)^\d{4}-\d{2}-\d{2}T\S+\s+\[\w+\]\s+(\{(?:[^{}"\\]+|"(?:\\.|[^"\\])*"|(?1))*\})/
Output only the validated regex and Python usage.
```

---

### Q17. Quality Engineering Blueprint: Multi-Layer Testing Allocations

#### 1. Six-Layer Resource Allocation
For a HIPAA-compliant wearable healthcare portal handling telemetry bursts:
- **Unit (30%):** Telemetry parsers, clinical threshold math, PHI redaction.
- **Contract (15%):** Schema verification between wearable firmware and ingestion APIs.
- **API / Integration (20%):** End-to-end persistence, encryption, idempotent ingestion.
- **Security (15%):** RBAC/ABAC checks, HIPAA audit trails, SAST/DAST, dependency CVEs.
- **Load (15%):** High-throughput telemetry spikes, pool saturation, queue backpressure.
- **Visual Regression (5%):** Clinician vitals dashboard rendering integrity.

#### 2. Non-Overlapping Roles Across All Six Tiers
Unit isolates pure business logic; Contract locks producer-consumer schema compatibility; API validates cross-service transactions; Security enforces HIPAA confidentiality, access boundaries, and encryption; Load stress-tests concurrency elasticity under telemetry surges; Visual Regression prevents UI layout/chart regressions without repeating functional assertions.

---

### Q18. OpenAPI Schema Validation & Boundary Exploitation

#### 1. Schema-Derived Edge Cases & Negative Inputs
Targeting `POST /api/v1/user/account-provision` with required query params `corporate_age_bracket` (`integer`) and `identity_email` (`string`):
- **Missing Required Params:** Omit `corporate_age_bracket` or `identity_email`, or pass blank values (`""`).
- **`corporate_age_bracket` Boundaries & Coercion:** Negative (`-1`), zero (`0`), valid/business bounds (`1`, `17`, `18`, `65`, `120`), 32/64-bit overflows (`2147483648`, `9223372036854775808`), floats (`25.5`), strings (`"twenty"`), `NaN`, SQLi (`"1 OR 1=1"`).
- **`identity_email` Attacks:** >254/>10KB oversized strings, malformed format (`abc`, `a@@b`), SQLi (`' OR '1'='1'--`), XSS (`<script>alert(1)</script>`), null bytes (`user%00@corp.com`).

#### 2. Input Verification Assertions
```python
assert resp_missing.status_code in (400, 422)
assert resp_type_coercion_or_overflow.status_code in (400, 422)  # never 500
assert resp_oversized_or_injection.status_code in (400, 422)
assert "<script>" not in resp_oversized_or_injection.text
```

---

### Q19. Automated Test Sign-Off Gates

#### 1. AI-Native Sign-Off Gate Architecture
1. **Unified Telemetry Collector:** Ingests CI outputs (unit/integration pass rates, branch coverage), container vulnerability scans (Trivy/Snyk), and open Jira defect severities per release SHA.
2. **Policy-as-Code Engine (OPA) + Risk Scorer:** Evaluates weighted metrics alongside deterministic blockers (`GateScore = 0.30*Coverage + 0.30*PassRate + 0.25*Security + 0.15*DefectHealth`), posting auditable verdicts directly to the CD controller.

#### 2. Autonomous Go/No-Go & Rollback Rules
- **Immediate No-Go:** Any critical/high exploitable container CVE, open P0/P1 blocker bug, contract breach, or <100% integration pass rate halts promotion automatically.
- **Automated Rollback:** Post-canary deployment, if error rates, p99 latency, or synthetic checks regress beyond SLO thresholds within the soak window, the CD pipeline reverts traffic and re-locks the release tag.

---

### Q20. Observability Loops: Adaptive Performance Feedback

#### 1. Production Telemetry to Pre-Deployment Validation
OpenTelemetry APM traces and RUM analytics stream endpoint invocation frequencies, payload size distributions, DB lock latencies, and concurrency curves into an observability lake. A workload-synthesis job weights pre-deployment k6/Locust scenarios to match live user traffic mixes instead of synthetic uniform loads, failing builds when p95/p99 latency regresses on top production routes.

#### 2. Adaptive Chaos & Targeted Stress Scenario
Production APM detects an anomalous shift: 68% of checkout traffic now hits `/api/v2/payment/confirm` concurrently with voucher redemption, raising p99 DB latency to 820ms. The adaptive suite automatically consumes that telemetry snapshot, scales staging load generators proportionally on the voucher-checkout path, and injects 400ms downstream gateway jitter + pod restarts during CI verification to validate circuit breakers and zero checkout drop before rollout.
