---
title: "Building Effectively-Once Tool Execution for AI Agents with PostgreSQL"
date: "2026-12-10T11:00:00+00:00"
tags: ['PostgreSQL', 'AI', 'Queues', 'Concurrency', 'Reliability', 'Opensource', 'Community']
categories: ['PostgreSQL', 'Community']
authors:
  - chandan_shukla
images:
  - blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-state-machine.png
slug: postgresql-effectively-once-tool-execution-ai-agents
---

## The problem, and what this lab sets out to show

AI agents are increasingly allowed to act rather than only answer: issue a refund, send an email, open a ticket, change a piece of infrastructure. Every one of those actions is a call to another system, and every such call can end in three ways. It worked, it failed, or the caller does not know. The third case is the dangerous one. A worker sends a refund request, the payment provider processes it, and then the response is lost, the HTTP client times out, or the worker dies before it writes down the result. Retrying may refund the customer twice. Not retrying may leave a refund that genuinely failed undone. Agents make this more common than in ordinary services, because agents and the frameworks around them retry, resume and regenerate by design.

This article is a hands-on lab about using PostgreSQL as the durable record around that uncertainty. The agent is deliberately simple; the subject is the database design underneath it and how that design behaves when things break. Each of the following claims is tested by a reproducible experiment, with the terminal output recorded:

1. A durable agent checkpoint does not prevent a repeated side effect (LangGraph with its PostgreSQL checkpointer).
2. Checking before inserting cannot stop duplicate intent under concurrency. A `UNIQUE` constraint on a business-defined operation key can.
3. Separating "claimed" from "dispatched", with leases and fenced updates, lets PostgreSQL tell "never sent" apart from "maybe sent" after a crash, and stops a stale worker from overwriting a newer result.
4. An unknown outcome must not be retried blindly. A retry is safe only when the provider honours an idempotency key, or after a lookup the provider's behaviour makes trustworthy.
5. `FOR UPDATE SKIP LOCKED` matters much less than transaction scope, and a queue-shaped table has real churn, dead-tuple and bloat costs, which are worst when a transaction is held open.
6. PgQue removes churn from the event stream but not from the per-operation state this problem needs.

The lab also shows the one thing PostgreSQL cannot do: know, by itself, whether an external side effect happened. That is why the title says *effectively* once. PostgreSQL can make the intent, and every state transition around it, happen once. Whether the refund itself happens exactly once depends on what the provider offers, and the lab measures both cases. The first half of the article covers correctness (claims 1 to 4). The second half covers the operational consequences the Percona review asked about (claims 5 and 6).

## A checkpointed agent that refunded twice

The first thing I built was the smallest agent I could get away with: a LangGraph graph with three nodes. One node reads a support case and decides to call a `refund` tool, the next calls a payment provider, and the last writes a reply. Graph state is checkpointed in PostgreSQL through `langgraph-checkpoint-postgres`, with `durability="sync"`, so every step is persisted before the next one starts. What follows is not a LangGraph defect. It is how any checkpoint-and-resume system behaves, and LangGraph simply makes it easy to reproduce.

I killed the process at the worst possible moment: right after the provider returned `200 OK` for the refund, and before LangGraph could write the checkpoint for that node. Then I resumed the same thread. LangGraph loaded the last committed checkpoint, saw that the `act` node had not finished, and ran it again.

![Recorded terminal session: the resumed graph re-runs the tool node and the provider ledger shows two refunds.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-rec-r05_langgraph.png)

*Figure 1. The first command crashes after the provider's `200 OK`; the second resumes the thread; `ledger.py` asks the mock provider what it actually executed. (Recorded terminal session.)*

One customer request, one model decision, one tool call ID, and two refunds. Both requests carried the same tool call ID because the model's decision had been checkpointed; only the side effect ran twice. A checkpoint records the state of the agent. It cannot record the state of a payment system on the other side of an HTTP connection, and the gap between "the provider did it" and "we wrote down that the provider did it" is where the duplicate came from.

My [previous article on PostgreSQL as a workflow engine](https://percona.community/blog/2026/09/16/postgresql-workflow-engine-long-running-jobs/) built a job queue with `FOR UPDATE SKIP LOCKED`, leases and a partial claim index, and it ended on a caveat: if the real side effect lives outside PostgreSQL, the idempotency key has to travel to that system so it can do the deduplication. This article starts from that sentence. I do not repeat the queue basics from that post, but I re-measured two of its recommendations under this workload, and one of them turned out to have a cost I had not measured before.

## What "exactly once" can actually mean

"Exactly once" gets used for at least six different properties, and most arguments about it are two people using different ones. These are the ones that matter for a tool-calling agent, from weakest to strongest:

| Property | What it promises | Who can provide it |
|---|---|---|
| Duplicate suppression of intent | The same logical request is recorded once, no matter how many times it is submitted | PostgreSQL (`UNIQUE` constraint) |
| Single committed state transition | A row moves from `dispatched` to `succeeded` once, and a stale worker cannot overwrite it | PostgreSQL (row locks, conditional `UPDATE`, fencing) |
| Effectively-once processing | Retries happen, but repeated effects collapse into one observable result | Database plus an idempotent receiver |
| Idempotent tool execution | Calling the tool twice with the same key has the effect of calling it once | The tool, or the provider behind it |
| Provider-side idempotency | The provider stores the key and replays the first response | The provider only |
| End-to-end exactly-once side effect | The refund happened once, was observed once, and every system agrees | Not PostgreSQL alone across an unreliable external boundary; it requires the receiving system's cooperation (idempotency keys, deduplication, or a shared transaction) |

The first two rows are where PostgreSQL is strong, and most of this article is about getting them right. The last row is where it is honest to say no. If a remote system accepts a request and the response never comes back, the local database has no way of finding out what happened by looking at itself. It needs help from the other side: an idempotency key the provider honours, or a lookup API it can ask later. Without either one, the best a well-designed system can do is to stop, mark the operation as uncertain, and hand it to a human.

That distinction shapes the design. Known failures (the provider said no, the connection was refused) can be retried. Unknown outcomes (a timeout after the request left, a dropped response, a worker that died mid-call) must not be retried blindly: a retry is safe only when the receiver deduplicates by key or a trustworthy reconciliation has shown nothing happened. They get their own state in the schema.

## Lab environment

Everything runs on one laptop with the PostgreSQL server that was already installed. I did not tune the server for this work; the settings below are Homebrew defaults, and they matter later when we look at autovacuum.

| Component | Version |
|---|---|
| OS | macOS 26.5 (arm64), Apple M5 Max, 18 cores, 48 GB RAM |
| PostgreSQL server | 18.4 (Homebrew) |
| `psql` | 18.4 |
| Python | 3.14.7 |
| psycopg | 3.3.6 |
| LangGraph / `langgraph-checkpoint-postgres` | 1.2.12 / 3.1.2 |
| PgQue | v0.2.0 (commit `e8ee488`) |
| matplotlib | 3.11.2 |
| pandoc | 3.11 |

Relevant server settings: `shared_buffers = 128MB`, `autovacuum_naptime = 60s`, `autovacuum_vacuum_scale_factor = 0.2`, `autovacuum_vacuum_threshold = 50`, `autovacuum_vacuum_cost_limit = -1` (falls back to `vacuum_cost_limit = 200`), `autovacuum_vacuum_cost_delay = 2ms`, `default_transaction_isolation = read committed`, `synchronous_commit = on`. The full capture is in `evidence/raw/environment.txt`, produced by `experiments/00_environment.sh`.

![psql session showing the PostgreSQL version and settings used in the lab.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-rec-r01_environment.png)

*Figure 2. The server and settings used for every experiment. (Recorded terminal session.)*

The lab has four small Python programs:

- **`provider.py`**: a mock refund service with a ledger of every refund it actually executes, which is how the experiments count real side effects independently of what PostgreSQL believes. It runs with or without idempotency-key support and a lookup endpoint, and accepts per-payment faults: reject with `503` or `422`, execute and drop the connection, execute and respond late, or wait before executing.
- **`agent_graph.py`**: the LangGraph agent. Its "model" is a scripted stand-in that emits an Anthropic-style `tool_use` block with a fresh ID on each call, which is what a real model does when the same request is generated twice. The repository has a flag that swaps in a real Claude model through the Anthropic SDK; no result in this article uses it, so nothing here depends on model output.
- **`worker.py`**: claims operations from PostgreSQL, calls the provider, records the result.
- **`reconciler.py`**: sweeps expired leases and resolves uncertain operations.

Every experiment is a script under `experiments/` that writes its output to `evidence/raw/`.

## Designing the execution record

The schema has two tables that matter and one that exists only to demonstrate the outbox property later. The central one is `tool_operation`: one row per logical tool call. The row is the durable record of intent, the work-queue entry, and the place where the outcome ends up.

```sql
CREATE TABLE tool_operation (
    op_id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    idempotency_key  text NOT NULL UNIQUE,
    tool_name        text NOT NULL,
    tool_args        jsonb NOT NULL,
    state            text NOT NULL DEFAULT 'pending'
                     CHECK (state IN ('pending', 'claimed', 'dispatched', 'uncertain',
                                      'succeeded', 'failed', 'needs_review')),
    attempts         integer NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    max_attempts     integer NOT NULL DEFAULT 5 CHECK (max_attempts > 0),
    next_attempt_at  timestamptz NOT NULL DEFAULT now(),
    lease_owner      text,
    lease_expires_at timestamptz,
    provider_key     text NOT NULL UNIQUE DEFAULT ('rf_' || gen_random_uuid()),
    provider_ref     text,
    result           jsonb,
    last_error       text,
    created_at       timestamptz NOT NULL DEFAULT now(),
    updated_at       timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT lease_matches_state CHECK (
        (state IN ('claimed', 'dispatched')) = (lease_owner IS NOT NULL AND lease_expires_at IS NOT NULL)),
    CONSTRAINT success_has_ref CHECK (state <> 'succeeded' OR provider_ref IS NOT NULL),
    CONSTRAINT attempts_bounded CHECK (attempts <= max_attempts)
);
```

Most of the design is in the constraints, so they are worth a sentence each.

`idempotency_key` is `UNIQUE` because it represents the logical intent. It is built from a business-defined operation identity (`refund:<case_id>:<payment_id>`), not from the model's `tool_call_id`, for reasons the experiments below make concrete.

`provider_key` is a second key, sent to the provider on every attempt: as an `Idempotency-Key` header when the provider supports one, and as a client reference in the body either way. A column default generates it once, in the transaction that records the intent. If the worker minted a fresh key per attempt, our own retry loop would defeat provider-side idempotency.

`lease_matches_state` makes a lease exist exactly when the row is `claimed` or `dispatched`, so bookkeeping bugs such as a finished row that still looks owned fail loudly at write time. `success_has_ref` forbids recording a success without the provider's reference, which is what a reconciler or auditor needs later.

Three partial indexes serve the three queries that scan this table:

```sql
CREATE INDEX tool_operation_runnable  ON tool_operation (next_attempt_at) WHERE state = 'pending';
CREATE INDEX tool_operation_leased    ON tool_operation (lease_expires_at) WHERE state IN ('claimed', 'dispatched');
CREATE INDEX tool_operation_uncertain ON tool_operation (next_attempt_at) WHERE state = 'uncertain';
```

They stay small because finished rows fall out of them. That choice has a side effect on update churn that shows up clearly in the VACUUM experiments, and I will come back to it there.

The second table, `tool_attempt`, has one row per time a worker was about to contact the provider. Its primary key is `(op_id, attempt_no)`. It is the audit trail: when an operation ends up in `needs_review`, this table is what an operator reads.

### The state machine

![State machine for tool_operation. Only claimed and dispatched carry a lease.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-state-machine.png)

*Figure 3. State machine for `tool_operation`. Only `claimed` and `dispatched` carry a lease.*

The split between `claimed` and `dispatched` is the non-obvious decision, and it costs an extra write per operation. A worker claims a row and commits, flips it to `dispatched` and commits again, and only then opens the HTTP connection. By construction, a worker that dies while the row is still `claimed` has not contacted the provider, because the protocol commits `dispatched` before the HTTP call; an expired lease can therefore return the row to `pending`. One that dies in `dispatched` may have, so the row must go to `uncertain`. Without the second commit the two cases look identical, and every crash would need the pessimistic treatment.

`uncertain` is the state that separates this design from a plain job queue. It means "we do not know", and nothing moves a row out of it except evidence: a lookup that finds the refund, a lookup that returns not-found after a settle window the provider's behaviour justifies, or a person.

## Baseline: one request, one successful execution

Before breaking anything, here is the clean path, from `experiments/02_baseline.sh`. The agent records intent and updates the support case in one transaction:

```sql
BEGIN;
INSERT INTO tool_operation (idempotency_key, tool_name, tool_args)
VALUES ('refund:case_100:pay_100', 'refund', '{"payment_id": "pay_100", "amount": 500}')
RETURNING op_id, state, attempts, provider_key;
UPDATE support_case SET status = 'refund_requested' WHERE case_id = 'case_100';
COMMIT;
```

```text
 op_id |  state  | attempts |              provider_key
-------+---------+----------+-----------------------------------------
     1 | pending |        0 | rf_39ea7b25-cbd5-4df2-9650-5dd8b9c69234
```

A single worker then claims, dispatches, calls the provider and records the result. The worker is the only component that talks to the provider, and it does so with no transaction open. Its claim statement is the heart of the queue:

```sql
WITH next AS (
    SELECT op_id
    FROM tool_operation
    WHERE state = 'pending' AND next_attempt_at <= now()
    ORDER BY next_attempt_at
    LIMIT 1
    FOR UPDATE SKIP LOCKED
)
UPDATE tool_operation o
SET state = 'claimed',
    lease_owner = %(worker)s,
    lease_expires_at = now() + make_interval(secs => %(lease)s),
    attempts = o.attempts + 1,
    updated_at = now()
FROM next
WHERE o.op_id = next.op_id
RETURNING o.op_id, o.attempts, o.max_attempts, o.provider_key, o.tool_args;
```

The transition history below comes from a lab-only trigger (`sql/02_lab_audit.sql`) that logs every state change. It is not part of the design, and the churn experiments run without it.

```text
 op_id | from_state |  to_state  | attempts | lease_owner |      at
-------+------------+------------+----------+-------------+--------------
     1 | (insert)   | pending    |        0 |             | 23:50:07.823
     1 | pending    | claimed    |        1 | w1          | 23:50:08.006
     1 | claimed    | dispatched |        1 | w1          | 23:50:08.007
     1 | dispatched | succeeded  |        1 | w1          | 23:50:08.020

 op_id | attempt_no | worker |  outcome  | http_status
-------+------------+--------+-----------+-------------
     1 |          1 | w1     | succeeded |         200

provider requests received: 1
refunds executed:           1
  re_449f44d1e79d  payment=pay_100  amount=500  reference=rf_39ea7b25-cbd5-4df2-9650-5dd8b9c69234
```

One intent, one attempt, one refund, and the provider's record carries our `provider_key`. Every later experiment is judged against this picture: rows in `tool_operation` should equal logical intents, and refunds in the provider ledger should equal `succeeded` rows.

## Why checking before inserting is not enough

The most common way to "prevent duplicates" in application code is to look first and write second:

```python
with conn.transaction():
    n = conn.execute("SELECT count(*) FROM race_naive WHERE idempotency_key = %s", (key,)).fetchone()[0]
    if n == 0:
        conn.execute("INSERT INTO race_naive (idempotency_key, worker) VALUES (%s, %s)", (key, worker))
```

Under `READ COMMITTED`, which is the PostgreSQL default, each `SELECT` sees only rows that were committed before the statement started. Two sessions that both check before either commits will both see zero, and both will insert. Two psql sessions, stepped by hand so the ordering is visible, show it directly:

![Two psql sessions both see count 0 and both insert the same key.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-rec-r02_race_naive.png)

*Figure 4. Two real psql sessions run the same check-then-insert. Both see `count = 0`, both insert, and the table ends with two rows for one logical request. (Recorded terminal session.)*

Stepping the sessions by hand proves the race exists but says nothing about how often it happens, so `experiments/03_race.py` runs 1,000 races with no pause at all. Two threads, two connections, released by the same barrier, each doing the check-then-insert as fast as it can:

```text
=== B) 1000 natural races, SELECT-then-INSERT, no forced pause ===
keys: 1000  rows: 2000  keys with duplicates: 1000 (100.0%)
```

Every one of them produced a duplicate. That is a worst case, since both sessions start at the same instant and neither ever sees the other's commit. Real submissions are usually further apart, so the real rate is lower, but not zero, and agent systems are good at producing near-simultaneous duplicates: a retried graph run, a user resending a message and a parallel tool call can all land within a few milliseconds.

The fix is to let the database decide. With `UNIQUE (idempotency_key)` and `INSERT ... ON CONFLICT DO NOTHING RETURNING op_id`, the same 1,000 races give this:

```text
=== C) 1000 natural races, UNIQUE + INSERT ... ON CONFLICT DO NOTHING ===
keys: 1000  rows: 1000  keys with duplicates: 0
races where exactly one session got a row back from RETURNING: 1000  both: 0  none: 0
```

Each race had exactly one winner, and each loser knew it lost because `RETURNING` gave it no row. That second property is what the agent needs: the loser then reads the existing `op_id` by key and waits on that operation instead of creating its own.

The mechanism explains a latency effect worth knowing. A session inserting a key that an uncommitted transaction has already inserted does not fail at once; it waits, because the outcome depends on whether the other transaction commits:

![Session B's insert waits for session A, then returns no row.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-rec-r03_race_unique.png)

*Figure 5. Session A inserts the key and keeps its transaction open. Session B's `INSERT ... ON CONFLICT DO NOTHING` waits on A's transaction and returns zero rows as soon as A commits. (Recorded terminal session.)*

Session B's insert took 3,475 ms, which is exactly as long as A kept its transaction open, and then returned no row. Had A rolled back, B's row would have been inserted instead; a plain `INSERT` without `ON CONFLICT` waits the same way and then fails with `23505` (`experiments/03_race.py`, part D). Either way the rule holds, and it is one more reason to keep the intent-recording transaction short, since every duplicate submission waits for it.

`SERIALIZABLE` isolation also makes check-then-insert safe: in the same script, both sessions still saw zero rows, both inserted, and PostgreSQL aborted one of them at commit with `40001 could not serialize access`. I did not use it in the design. Every transaction that might hit `40001` needs a retry loop, and the rule "one row per key" is then enforced only by the isolation level of whichever code path did the insert. A unique constraint states the rule directly and holds for every writer.

## Making logical intent idempotent

A unique constraint is only as good as the key it guards. In an agent system the tempting key is the one the model hands you: every tool call arrives with an ID (`toolu_...` in Anthropic's format, `call_...` in others), it is unique, and it is right there in the payload. It is also useless for this purpose, because it identifies one generation of the model's output and not the thing the customer asked for.

`experiments/04_duplicate_intent.sh` runs the LangGraph agent three times for the same support case, as happens when a user resends a message or an orchestrator restarts a run. Each run makes a fresh model decision. With the key taken from the tool call ID:

```text
=== A) key source: tool_call_id, three runs of the agent for case_300 ===
{"event": "node_submit", "idempotency_key": "refund:toolu_520e017fc5ab40deb0cc", "op_id": 1, "created": true}
{"event": "node_submit", "idempotency_key": "refund:toolu_213ed876d51f4513a7e5", "op_id": 2, "created": true}
{"event": "node_submit", "idempotency_key": "refund:toolu_b3196b7274384f399e54", "op_id": 3, "created": true}

provider requests received: 3
refunds executed:           3
```

The constraint worked perfectly and suppressed nothing, since the three keys were different. With the key derived from the business-defined operation identity, the same three runs collapse into one operation:

```text
=== B) key source: business, three runs of the agent for case_300 ===
{"event": "node_submit", "idempotency_key": "refund:case_300:pay_300", "op_id": 1, "created": true}
{"event": "node_submit", "idempotency_key": "refund:case_300:pay_300", "op_id": 1, "created": false}
{"event": "node_submit", "idempotency_key": "refund:case_300:pay_300", "op_id": 1, "created": false}

 op_id |     idempotency_key     |   state   |  provider_ref
-------+-------------------------+-----------+-----------------
     1 | refund:case_300:pay_300 | succeeded | re_764d1f7a59c1

provider requests received: 1
refunds executed:           1
```

The second and third runs got `created: false`, looked up the existing `op_id`, waited on it, and reported the same refund. The key is a business decision that the database merely enforces: `refund:<case>:<payment>` means "at most one refund per payment per support case", which is wrong for a domain that allows two partial refunds on one payment. What the key must never contain is anything that changes when the same request is replayed: model output IDs, timestamps, or random values minted at call time.

This is also the fix for the crash at the top of the article. In the durable version of the graph, the tool node does not call the provider at all. It inserts the intent (and updates the support case) in one short transaction, and a separate worker performs the side effect. Killing the agent at the same point as before, right after its transaction commits and before LangGraph writes the checkpoint, gives a very different ledger:

```text
=== run 1: crash after the intent row commits ===
{"event": "node_submit", "idempotency_key": "refund:case_2:pay_2002", "op_id": 1, "created": true}
{"event": "crash", "at": "submit after commit, before checkpoint"}
process exit code: 137

=== run 2: resume the same thread ===
{"event": "resume", "thread": "lg-durable", "next": ["submit"], ...}
{"event": "node_submit", "idempotency_key": "refund:case_2:pay_2002", "op_id": 1, "created": false}
{"event": "node_await", "op_id": 1, "state": "succeeded"}

provider requests received: 1
refunds executed:           1
```

LangGraph still re-ran the node, exactly as before. The difference is that re-running it is now harmless: the node's only effect is an idempotent insert, and the thing that talks to the payment provider is a worker whose progress is recorded in PostgreSQL rather than in the agent's checkpoint.

### What the outbox part buys you

The durable `submit` node records the tool operation and updates `support_case` in one transaction: the transactional outbox pattern, with the operation row as the outbox record. The agent's view of the world ("I asked for a refund on this case") and the work queue can never disagree, and a crash before commit leaves nothing half-recorded. That is all an outbox solves. It makes the *publication of intent* reliable, and it says nothing about what happens after a worker has handed the request to the provider and lost track of the answer. The rest of the lab is about that second problem.

## Failure injection: worker crashes

The worker has three places where dying is interesting: after claiming but before contacting the provider, after the provider has acted but before the result is recorded, and while it is stalled long enough for its lease to run out. `experiments/06_crash.sh` kills or stalls a worker at each point. The crash is `os._exit(137)`, the moral equivalent of `kill -9`: no cleanup handlers, no rollback in application code. All output below is trimmed to the relevant lines; the full log is `evidence/raw/06-crash.txt`.

### Crash before the provider is contacted

The worker claimed the row with a 3-second lease and died before dispatching. The database shows an owned row, and the provider has seen nothing:

```text
 op_id |  state  | attempts | lease_owner | lease_left_s
-------+---------+----------+-------------+--------------
     1 | claimed |        1 | w1          |          3.0

provider requests received: 0
refunds executed:           0
```

A second worker found nothing to claim while the lease was live. Once it expired, the sweeper returned the row to `pending` and the second worker completed it:

```text
{"event": "sweep_claimed_to_pending", "op_id": 1}
{"event": "claimed", "worker": "w2", "op_id": 1, "attempt": 2, ...}
{"event": "recorded", "worker": "w2", "op_id": 1, "outcome": "succeeded", ...}

 (insert)   | pending    |        0 |             | 00:09:19.518
 pending    | claimed    |        1 | w1          | 00:09:19.667
 claimed    | pending    |        1 | w1          | 00:09:23.643
 pending    | claimed    |        2 | w2          | 00:09:23.788
 claimed    | dispatched |        2 | w2          | 00:09:23.790
 dispatched | succeeded  |        2 | w2          | 00:09:23.805

provider requests received: 1
refunds executed:           1
```

This case is easy only because of the `claimed` state: by the protocol's ordering, the sweeper knows no request left the worker, because the worker never committed `dispatched`. The price is recovery time, since the operation sat idle for the whole lease.

### Crash after the provider succeeded

This is the crash from the opening of the article, now inside the worker. The provider executed the refund, the worker died before recording it, and the row is stuck in `dispatched` with an open attempt:

```text
 op_id |   state    | attempts | lease_owner | lease_left_s
-------+------------+----------+-------------+--------------
     1 | dispatched |        1 | w1          |          3.0

 op_id | attempt_no | worker | outcome | http_status
-------+------------+--------+---------+-------------
     1 |          1 | w1     |         |

provider requests received: 1
refunds executed:           1
```

When the lease expires, the sweeper cannot put this row back to `pending`, because it cannot tell whether the refund happened. It moves the row to `uncertain` and marks the attempt `abandoned`. What happens next depends entirely on the policy and on the provider, so the script runs it three ways.

With a blind requeue and a provider that does not deduplicate, the retry refunds the customer a second time. The database records a tidy success, and only an audit query run later against the provider notices:

```text
 dispatched | uncertain  |        1 | w1          | 00:09:28.438
 uncertain  | pending    |        1 |             | 00:09:28.442
 pending    | claimed    |        2 | w2          | 00:09:28.586
 dispatched | succeeded  |        2 | w2          | 00:09:28.600

provider requests received: 2
refunds executed:           2

{"event": "audit_duplicate", "op_id": 1, "count": 2, "refund_ids": ["re_dfd323f82f65", "re_eae7b8a341a5"]}
```

The other two policies, run against the same crash, ended differently:

| Policy after the lease expired | Provider | Requests | Refunds | Final state |
|---|---|---|---|---|
| blind requeue | no idempotency | 2 | **2** | `succeeded` (audit later flags it) |
| lookup by `provider_key` | no idempotency, lookup available | 1 | 1 | `succeeded`, with the original refund's reference |
| blind requeue, same `provider_key` | honours idempotency keys | 2 | 1 | `succeeded` (provider replayed the stored response) |

Three runs of one crash gave three outcomes. PostgreSQL did the same job in each: it held the state, noticed the dead worker, refused to call the outcome known, and handed the decision to a policy. Whether that decision was safe depended on what the provider could tell us.

### A lease that expires under a live worker

The most instructive failure is a worker that is not dead, just slow. In the next run, `w1` claimed and dispatched the row, then stalled for six seconds before sending its HTTP request, which is roughly what a long garbage-collection pause, a frozen VM or an overloaded host looks like from the outside. Its lease was three seconds. At 3.5 seconds the sweeper moved the row to `uncertain`, the reconciler asked the provider, and the provider truthfully answered that no refund existed yet. The row went back to `pending`, and `w2` refunded the customer. Then `w1` woke up:

![The stalled worker's late request succeeds at the provider, its database write is fenced, and the ledger shows two refunds.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-rec-r06_zombie.png)

*Figure 6. `w1` stalls after dispatch; its lease expires, the reconciler requeues the row, and `w2` completes it. When `w1` wakes up, the provider executes its request too, but its database write is fenced. (Recorded terminal session.)*

The database part worked. Every write the worker makes after dispatch carries a fence in its `WHERE` clause:

```sql
WHERE op_id = %(op_id)s AND state = 'dispatched'
  AND lease_owner = %(worker)s AND attempts = %(attempt)s
```

`w1` still believed it owned attempt 1, but the row now said attempt 2 belonged to `w2`, so `w1`'s update matched zero rows. The operation kept `w2`'s refund reference, and `w1` could only record the attempt as `fenced`. Without the fence, the stale worker would have overwritten the newer result.

The customer was still refunded twice. A fencing token protects the database from a stale writer; it cannot reach into the payment provider and stop a request that a stale worker is about to send. Running the identical scenario against the idempotent provider gave one refund, because `w1`'s late request carried the same key that `w2` had already used, and the provider replayed the stored result. This is the strongest argument in the lab for provider-side idempotency. Leases, fences and reconciliation all shrink the window for duplicates, but only the receiving system can close it, because only the receiving system sees every request.

The worker narrows the window a little further: its `dispatched` update includes `lease_expires_at > now() + <HTTP timeout + margin>`, evaluated on the database clock, and a row with too little lease left goes back to `pending` untouched. That cannot help with a pause that starts after the check, which is exactly what this experiment injected.

## Lost responses and uncertain outcomes

A worker that stays alive but never hears back is more common than one that dies, and harder, because the worker must classify what just happened. The lab worker sorts every provider interaction into four outcomes:

| What the worker observed | Classified as | Why |
|---|---|---|
| `200` | succeeded | the provider said so |
| `422` and other 4xx | failed, terminal | the provider rejected the request and did nothing |
| `503`, `429`, connection refused | failed, retryable | only because the mock provider's contract says these mean "not processed"; a real API must guarantee that explicitly, or these belong in the unknown row. A refused connection never carried the request |
| timeout, connection reset after send, `500`, `502`, `504`, `409` | **unknown** | the request may have been acted on |

The fourth row is the one that matters. A `500` from a real payment API does not promise that nothing happened, and a timeout says nothing about the far side; treating them as retryable is how duplicates reach production. What happens next depends on one property recorded per tool: does the provider deduplicate by key? If it does, the row goes back to `pending` with a backoff and the retry reuses the same `provider_key`. If not, it goes to `uncertain` with a settle delay, and only the reconciler may touch it.

`experiments/07_lost_response.sh` makes the provider execute the refund and then close the socket without answering. The worker sees `RemoteDisconnected` after about 11 ms. With the three provider capabilities the lab supports, the endings were:

| Provider | Path taken | Requests | Refunds | Final state |
|---|---|---|---|---|
| idempotency on | unknown → `pending` (1 s backoff) → retry with same key → provider replays | 2 | 1 | `succeeded` |
| idempotency off, lookup on | unknown → `uncertain` → lookup finds the refund | 1 | 1 | `succeeded` |
| idempotency off, lookup off | unknown → `uncertain` → nothing can resolve it | 1 | 1 | `needs_review` |

The last row is the honest endpoint of this design. The refund happened, PostgreSQL does not know that, and it says so instead of guessing. What an operator sees is everything the system knows:

```text
op_id        | 1
state        | needs_review
tool_args    | {"amount": 500, "payment_id": "pay_7C3"}
provider_key | rf_092c0b57-ae2f-4ac7-8539-16443155f3db
last_error   | outcome unknown and provider has no lookup
attempt_no   | 1
worker       | w1
outcome      | unknown
error        | RemoteDisconnected
```

*Shown in psql's expanded layout for width; the values are unchanged from `evidence/raw/07-lost-response.txt`.*

The `provider_key` is the most useful thing in that row. It went out in the request body as a client reference, so whoever resolves the case can search the provider's dashboard or settlement report for an exact match instead of "a refund of 500 on this payment around this time".

### "Not found" is not proof

Lookup-based reconciliation has a trap, and the lab walked straight into it. In the next scenario the provider accepts the request, takes three seconds to commit the refund, and only then responds. The worker's timeout is one second. The reconciler's settle window, the delay between an operation becoming `uncertain` and the first lookup, was set to half a second.

![Two runs of the same slow provider commit. The reconciler's lookup either raced the provider or waited for it.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-settle-window.png)

*Figure 7. Two runs of the same slow provider commit. With a 0.5-second settle window the lookup ran while the provider was still processing the original request, returned nothing, and the retry produced a second refund. With a 5-second window the lookup found the refund and nothing was retried. Built from the worker, reconciler and provider logs of runs C4 and C5.*

```text
C4, settle window 0.5 s
{"event": "request", "payment_id": "pay_7C4", "fault": "slow_commit:3000"}
{"event": "lookup", "reference": "rf_4ffe6089-...", "found": 0}
{"event": "request", "payment_id": "pay_7C4", "fault": "ok"}
{"event": "executed", "refund_id": "re_bfa1b978f46c", ...}
{"event": "executed", "refund_id": "re_aa01656d99bc", ...}

provider requests received: 2
refunds executed:           2
```

The lookup told the truth at the moment it ran. The refund did not exist yet. The mistake was treating that answer as proof that it never would. The same scenario with a five-second settle window found the refund on the first lookup and recorded it without a second request. For a provider whose lookup can lag behind requests it is still processing, "not found" becomes safe evidence only after you have waited longer than the provider can take to finish a request it has already accepted. That bound comes from the provider's documentation or from measurement, not from the database. A provider that documents a strongly consistent lookup, with operation references reserved atomically when a request is accepted, can make an immediate "not found" conclusive; the mock provider here deliberately did not. If no such bound exists, "not found" should lead to `needs_review` rather than a retry.

The idempotent provider handled the same slow commit without any settle window, but the log shows a cost that is easy to miss:

```text
 op_id | attempt_no | worker |  outcome  | http_status
-------+------------+--------+-----------+-------------
     1 |          1 | w1     | unknown   |
     1 |          2 | w1     | unknown   |         409
     1 |          3 | w1     | unknown   |         409
     1 |          4 | w1     | succeeded |         200

provider requests received: 4
refunds executed:           1
```

Two retries arrived while the original request was still in flight and got `409 request_in_progress`. That is correct, and each still consumed an attempt: the operation succeeded on attempt 4 of 5. A slightly slower provider would have exhausted the budget and left a `failed` row for a refund that was about to succeed. "Not yet" answers should not spend the same budget as real failures, or their backoff should exceed the provider's worst-case processing time.

## Retries: known failures versus unknown outcomes

Known failures get the conventional treatment described in the previous article: a retry count, an exponential backoff stored in `next_attempt_at`, and a ceiling. `experiments/08_retry.sh` confirms the worker applies it only to failures the provider has declared harmless:

```text
 op_id | payment |   state   | attempts | max_attempts |                           last_error
-------+---------+-----------+----------+--------------+-----------------------------------------------------------------
     1 | pay_801 | succeeded |        3 |            5 |
     2 | pay_802 | failed    |        1 |            5 | {'error': 'refund_exceeds_captured_amount', 'processed': False}
     3 | pay_803 | failed    |        3 |            3 | {'error': 'temporarily_unavailable', 'processed': False}
```

Two `503`s were retried after one and two seconds and then succeeded, the `422` was never retried, and the operation that kept failing stopped at its ceiling. Because the schedule lives in the row, any worker can pick up a retry that another worker scheduled.

Put next to the previous section, the rule for the worker is short. A known failure is a scheduling problem: wait, then try again with the same key. An unknown outcome is an information problem, and retrying does not supply the missing information unless the provider deduplicates. Only a lookup, a settle window long enough to trust it, or a person can do that.

## Operational consequences

Everything so far was about correctness. The review of this article's proposal asked a different question: `FOR UPDATE SKIP LOCKED` queues have a reputation for churn and table bloat, so what does this design cost to run, and would something like PgQue do better? This part answers in four steps: how much depends on `SKIP LOCKED` at all, what holding a transaction open does, what the table's update churn does to VACUUM and HOT, and how PgQue compares under the same load.

### How much does SKIP LOCKED contribute?

The previous article showed that a `SKIP LOCKED` claim hands each row to exactly one worker and scales close to linearly, so I will not repeat that. The narrower question here is how much comes from `SKIP LOCKED` and how much from the transaction around it. The lock behaviour itself is quick to see with two psql sessions:

![Two workers claim different rows with SKIP LOCKED; NOWAIT fails; after worker 1 exits its row is free again.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-rec-r04_skip_locked.png)

*Figure 8. Worker 1 holds row 1; worker 2's `SKIP LOCKED` claim takes row 2, and `NOWAIT` on row 1 fails at once. When worker 1 quits without committing, its lock disappears with its backend and row 1 is claimable again. (Recorded terminal session.)*

That last step is what makes holding the lock for the whole job attractive: a dead worker frees its row instantly, with no lease or sweeper. The lab's worker deliberately does not do that. Its claim is one autocommit statement, the row lock lives for well under a millisecond, and ownership afterwards is carried by the lease columns. To measure what `SKIP LOCKED` contributes in each design, `experiments/05c_repeats.py` runs 1 to 16 worker processes against the mock provider (20 ms per call) with `SKIP LOCKED` and with a plain `FOR UPDATE`, in two transaction shapes: the lab's short claim, and a "held" mode that keeps one transaction open from claim to result, as many first implementations do. Every configuration ran three times.

![Throughput and claim-statement latency for four combinations of transaction scope and lock mode.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-worker-scaling.png)

*Figure 9. Throughput and claim latency, median of three runs, bars showing min and max. Data: `data/worker-scaling-repeats.csv`, raw output `evidence/raw/05c-repeats.txt`.*

| Transaction scope | Lock clause | 1 worker | 4 workers | 16 workers (min to max) | Claim p99 at 16 |
|---|---|---|---|---|---|
| short claim | `SKIP LOCKED` | 38.0 ops/s | 151.9 | 614.8 (553.0 to 622.7) | 1.4 ms |
| short claim | plain `FOR UPDATE` | 37.9 | 150.0 | 601.6 (600.5 to 601.6) | 3.9 ms |
| held across HTTP | `SKIP LOCKED` | 38.9 | 157.1 | 615.8 (608.1 to 620.6) | 1.2 ms |
| held across HTTP | plain `FOR UPDATE` | 39.2 | 39.5 | 39.6 (38.4 to 39.8) | 406 ms |

**What the figure shows.** Three lines lie on top of each other and grow at roughly 38 operations per second per worker, which is what a 20 ms provider call allows. With short claims the lock clause barely matters here; plain `FOR UPDATE` only fattens the claim's tail, because a worker occasionally waits for another worker's claim to commit. After that wait, PostgreSQL re-evaluates the `WHERE` clause against the updated row, which is no longer `pending`, so that row is not returned. The documentation does not promise that the same statement will then return the next pending row, so a claim can come back empty while work remains, and the worker's loop simply claims again. In these runs that did not show up as extra misses: empty claims while work remained were the same with both lock clauses (13 to 15 per run at 16 workers, all during the final drain). A production claim loop should still treat an empty result as "try again", not as "the queue is empty". The fourth line, plain `FOR UPDATE` with the transaction held across the HTTP call, stays flat at one worker's throughput however many workers run, because they all queue on the same oldest row; the right panel shows claims waiting hundreds of milliseconds. All 48 runs produced exactly one refund per operation, so both lock modes are correct. In this lab `SKIP LOCKED` was essential when locks were long-lived and close to irrelevant for throughput when they were short. The reason to prefer short transactions lies elsewhere.

### Transaction boundaries

The previous article measured the cost of holding a transaction across slow work: connections `idle in transaction` and a pinned cleanup horizon, with no throughput penalty to warn you. Two things change when the slow work is an external side effect. The first is what the database can see during the call:

![A session idle in transaction holds a transaction ID; the timeout terminates it.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-rec-r07_idle_in_txn.png)

*Figure 10. Left, a session that locked a row and then sat idle, as a held-transaction worker does during an HTTP call. Right, `pg_stat_activity` shows it `idle in transaction` with a `backend_xid` and an empty `backend_xmin`; seconds later `idle_in_transaction_session_timeout` has terminated it. (Recorded terminal session.)*

The row still says `pending`, and the only sign that a refund is in flight is a row lock. `backend_xmin` is empty because in `READ COMMITTED` an idle transaction holds no snapshot between statements; it is the assigned transaction ID (acquired by `FOR UPDATE`) that holds back cleanup, so monitoring only `backend_xmin` misses this worker.

The second difference is what the timeout does. `experiments/13_txn_boundary.sh` ran the real held-transaction worker with `idle_in_transaction_session_timeout = 3s` against a provider that executes the refund and answers six seconds later:

```text
=== B: t = 4 s, the server has terminated w1's session ===
 op_id |       idempotency_key       |  state  | attempts | lease_owner | provider_ref
-------+-----------------------------+---------+----------+-------------+--------------
     1 | refund:case_pay_902:pay_902 | pending |        0 |             |

provider requests received: 1
refunds executed:           1

=== B: what happened to w1 ===
psycopg.errors.IdleInTransactionSessionTimeout: terminating connection due to idle-in-transaction timeout

 op_id | from_state | to_state  | attempts
-------+------------+-----------+----------
     1 | (insert)   | pending   |        0
     1 | pending    | succeeded |        1

provider requests received: 2
refunds executed:           2
```

The timeout killed the session and released the lock, and the rollback erased the only evidence that a request had been sent. A second worker refunded the customer again, and the history shows one clean transition. Two refunds happened; the database remembers one attempt. The instant recovery that makes the held design attractive is exactly what makes it unsafe for side effects, because a rollback cannot un-send an HTTP request. In the lease design the `dispatched` commit happens before the request leaves, so a dead worker leaves a record saying "this may have happened".

### Queue churn, dead tuples and VACUUM

The churn objection is fair for this schema: one `INSERT` and three `UPDATE`s per operation on `tool_operation`, plus an `INSERT` and an `UPDATE` on `tool_attempt`, and every update leaves a dead row version for `VACUUM`. `experiments/10_churn.sh` runs the worker's exact SQL (without HTTP) at 300 operations per second for 240 seconds with four workers and default autovacuum settings, in three variants: **V1** the schema as designed; **V2** plus plain indexes on `state`, `updated_at`, `lease_owner` and `lease_expires_at`, the kind that get added one dashboard query at a time; **V3** V1 plus one session holding a transaction ID from 60 to 150 seconds, which is what a held worker waiting on a hung provider does.

![Dead tuples and total relation size for three variants of the same workload.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-churn-dead-tuples.png)

*Figure 11. Dead tuples and total relation size of `tool_operation` for the same 72,000-operation workload. Data: `data/churn-v*.csv`, raw output `evidence/raw/10-churn.txt`.*

**What the figure shows.** V1 and V2 draw the same sawtooth: about 900 dead row versions per second, cleared by autovacuum roughly once a minute, so nothing accumulates, and both heaps end at 19 MB. V2's four extra indexes cost 10 MB of index (23 MB against 13 MB), because every one of them gets a new entry on every update. V3 breaks the pattern when the transaction opens: autovacuum still ran at 122 s but removed nothing, and the count passed 100,000 before the transaction ended. A manual `VACUUM (VERBOSE)` at 140 s reported `0 removed, 114000 remain, 72000 are dead but not yet removable`, with the blocker's transaction ID as the removable cutoff. The heap finished at 31 MB, 63 % larger than V1 with the same live data, and 41 % of it free space that `VACUUM` can reuse but does not return; it stays until the table is rewritten or rebuilt (with `VACUUM FULL` or `pg_repack`, for example). The effect is easy to reproduce by hand:

![VACUUM cannot remove dead tuples while another session holds a transaction ID, and removes them after it commits.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-rec-r08_vacuum_blocked.png)

*Figure 12. Session 1 takes a transaction ID (1309885) and does nothing else. Session 2 updates 20,000 rows; `VACUUM (VERBOSE)` reports `20000 are dead but not yet removable` with removable cutoff 1309885. After session 1 commits, a plain `VACUUM` brings `n_dead_tup` to zero. (Recorded terminal session.)*

This is where the churn and transaction-scope arguments meet. In this lab the queue did not bloat from churn alone; default autovacuum handled 300 operations per second. It bloated when churn coincided with something holding back the cleanup horizon: a held worker, a long query on a replica with `hot_standby_feedback`, a forgotten `BEGIN`. A queue table is where that damage accumulates fastest, because it produces dead tuples continuously.

### HOT updates, and a cost of the partial index

The churn runs recorded 216,000 updates on `tool_operation` and zero HOT updates in every variant, while `tool_attempt` had 71,441 HOT updates out of 72,000. A HOT update skips index maintenance and lets the old version be pruned without a full `VACUUM`. The documented condition is that the update must not modify "any columns referenced by the table's indexes". `tool_attempt`'s update touches only unindexed columns. Every update on `tool_operation` changes `state`, which all three partial indexes reference in their `WHERE` clauses. That is enough to rule out HOT for every state transition. The previous article recommended the partial claim index "without hedging" on the evidence of query plans; `experiments/09_hot.py` measured the write side, pushing 20,000 operations (60,000 updates) through five schema variants:

![HOT update share and claim latency for five schema variants.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-hot-updates.png)

*Figure 13. HOT updates and claim latency per schema variant. Data: `data/hot-variants.csv`, raw output `evidence/raw/09-hot.txt`.*

**What the figure shows.** The variants split into two groups with nothing in between. Every schema with a partial index on `state` had 0 % HOT updates; both without one had 88 % or more, 99 % with `fillfactor = 70`, and their indexes barely grew. The right panel is the price: with no index on `state` the claim scans and sorts, and took ten times longer even on 20,000 rows. Fillfactor only mattered where HOT was possible at all. So the partial index trades cheap reads for expensive writes. For a queue that is usually still the right trade, but it changes two recommendations: keep columns that change on every transition out of every other index (the case against V2), and put per-attempt data in a separate narrow table whose updates can be HOT, as `tool_attempt` does.

### Does PgQue help?

The same review suggested looking at "something like pgque". That is **PgQue** by Nikolay Samokhvalov (`github.com/NikolayS/pgque`), a "zero-bloat Postgres queue" that repackages Skype's PgQ in pure SQL and PL/pgSQL. (An unrelated advisory-lock job queue, `scttnlsn/pgque`, shares the name.) I tested the latest tagged release, v0.2.0 (commit `e8ee488`), installed from its single SQL file into a separate database, with no extension, no `shared_preload_libraries` and no restart. PgQue requires a ticker that calls `pgque.ticker()` periodically, commonly driven by `pg_cron`, `pg_timetable` or an external scheduler; this server has no `pg_cron`, so the experiments drive the ticker and maintenance from the test script, a mode the README documents.

Its model is different from a job table. Producers append events; a ticker records snapshot boundaries ("ticks"); a consumer receives the batch of events between two ticks and acknowledges the whole batch. Events are never updated or deleted individually: each queue rotates three event tables and empties one with `TRUNCATE` once every consumer has moved past it. Each named consumer has its own cursor and sees every event, closer to a Kafka topic than a work queue. The documentation promises at-least-once delivery, and exactly-once only when the consumer's side effects are writes in the same database transaction as the acknowledgement.

`experiments/11_pgque_behaviour.sh` checks the semantics that matter here. A consumer that received three refund intents and exited without acknowledging got the same batch back, and so did a second process using the same consumer name:

![Two processes with the same PgQue consumer name receive the same batch.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-rec-r10_pgque.png)

*Figure 14. Two psql processes call `pgque.receive` with the same consumer name before either acknowledges; both get batch 1 with the same three events. (Recorded terminal session.)*

That is correct at-least-once redelivery, and it is this article's problem one layer up: the event carries intent, not outcome, so whoever receives it again cannot tell whether an earlier holder refunded `pay_1`. In the configuration tested, a plain consumer is one logical reader with one active batch, so several copies started for throughput would process events more than once; the experimental "cooperative consumers" feature targets that case and was not tested here. `nack`, retry and the dead-letter queue worked as documented, but a nack's reason is free text, so "timeout, outcome unknown" follows the same retry path as "provider said 503".

`experiments/12_pgque_churn.sh` then put PgQue under the same load as the queue table: 300 intents per second for 240 seconds, ticked every 100 ms, `receive` and `ack` in one transaction, maintenance every five seconds, and `rotation_period` lowered to 30 seconds so rotations happen within the run (the default is two hours, worth remembering when sizing disk). Three variants: PgQue alone, PgQue with the same held transaction, and PgQue as the transport with `tool_operation` still recording each operation's state.

![Dead tuples with the queue table and with PgQue, and PgQue's storage with and without a held transaction.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-pgque-vs-queue-table.png)

*Figure 15. Dead tuples with the lab's queue table and with PgQue under the same load, and PgQue's schema size with and without a held transaction. Data: `data/churn-*.csv`, raw output `evidence/raw/12-pgque-churn.txt`.*

**What the figure shows.** PgQue's event tables never had a dead tuple, with or without the long transaction (its metadata tables had 78 to 84), and its storage followed a small sawtooth as tables were truncated. The long transaction still left a mark: rotation truncates an old table only once the slowest consumer's tick snapshot has moved past the previous switch, and every tick taken during the blocked window included the blocker's transaction. Rotation paused and the schema grew from 4.7 MB to 7.8 MB, then `TRUNCATE` gave the space back once the transaction ended, unlike the queue table's heap. The dashed line answers the question for this article. With per-operation state kept in `tool_operation` (idempotency key, `dispatched` marker, lease, `uncertain` state, provider reference), the sawtooth came straight back: 216,000 updates, none HOT, and a 50 MB table (28 MB heap, 21 MB indexes) against 32 MB in V1. I did not isolate why it grew more; the consumer applies each batch of up to a thousand operations in one transaction, which fits the 36 % free space measured afterwards, but that is an inference. In this design PgQue relocated the churn rather than removing it.

| Question | Custom `tool_operation` queue | PgQue v0.2.0 (as tested) |
|---|---|---|
| Claiming | hand-written `SKIP LOCKED` claim | `receive` / `ack`, no row locks |
| Competing workers on one stream | yes | not with a plain consumer (both processes got the same batch); cooperative consumers untested |
| Crash recovery | lease and sweeper | batch redelivered until acked |
| Retry and dead letter | hand-built | built in (`nack`, `max_retries`, `dead_letter`) |
| "Unknown outcome" state | explicit `uncertain` | none; must live elsewhere |
| Idempotent intent | `UNIQUE` key | none built in |
| Dead tuples on the hot path | yes | none in event tables |
| Under a long transaction | heap bloat that persists | rotation paused, space recovered |
| Extra moving parts | autovacuum only | a ticker, rotation, metadata tables |
| Fan-out to independent consumers | no | native |

In this lab PgQue answered a problem this design partly has, a high-rate event stream inside PostgreSQL without per-row update churn, and not the problem this article is about. It does not know whether a refund happened and has nowhere to record "unknown". If the intent stream is large or needs fan-out (to an audit consumer, an analytics consumer and the executor, say), PgQue for distribution plus a narrow state table for the executor is a reasonable split, with that table's churn managed as above. For a single executor at these rates, adding PgQue bought little and added a ticker, a rotation schedule and a second storage layout to operate.

## What PostgreSQL guarantees and what it cannot

Collecting the results in one place, with the experiment that showed each one:

| Property | Held? | Mechanism | Evidence |
|---|---|---|---|
| One row per logical intent, under any concurrency | Yes | `UNIQUE (idempotency_key)` + `ON CONFLICT DO NOTHING` | 1,000 races, 0 duplicates (exp. 03); 3 agent runs, 1 operation (exp. 04) |
| Intent and business state recorded together | Yes | one short transaction (outbox) | agent crash after commit, resume re-used the row (exp. 01B) |
| One worker owns an operation at a time | Yes | `SKIP LOCKED` claim + lease | 48 runs, one refund per operation (exp. 05c) |
| A stale worker cannot overwrite a newer result | Yes | fenced `UPDATE` on owner and attempt number | zombie write matched 0 rows (exp. 06C) |
| A dead worker is noticed, and "maybe sent" is kept apart from "never sent" | Yes | lease expiry + `claimed` versus `dispatched` | exp. 06A, 06B |
| A lost response does not cause a blind retry | Yes, by policy | `uncertain` state, settle window, lookup | exp. 07 C2, C5 |
| The external refund happens once | Only with provider help | provider idempotency key, or lookup after a trustworthy settle window | exp. 06B3, 06C2, 07 C1, C6 |
| The external refund happens once without provider help | **No** | nothing in the database can know | exp. 06C1, 07 C3, 07 C4 |

*Experiment numbers refer to scripts in `experiments/`; letters refer to the labelled parts of their output files in `evidence/raw/`.*

PostgreSQL enforced one committed state transition per step, under the invariants tested, in every experiment, including the ones where the customer was refunded twice. The database was never wrong about what it had recorded, only about the outside world, and only when the design asked it to assume something nobody had checked.

## Production considerations

**Choose the idempotency key as a business decision.** It describes the intent, never the attempt, and never anything the model produces.

**Send a stable reference on every request, even to providers without idempotency.** It turns a `needs_review` case into an exact lookup.

**Classify outcomes per provider.** Which status codes mean "not processed" is part of each provider's contract. Default everything else to unknown.

**Measure the provider's worst-case processing time before trusting "not found".** Set the settle window above it, and send unresolved cases to review rather than to retry.

**Keep transactions short and alert on old transaction IDs, not just old snapshots.** `pg_stat_activity.backend_xid` age is what caught the held worker; `backend_xmin` was empty. A single open transaction was enough to grow the queue table by 63 % in 90 seconds.

**Plan retention.** Finished operations are kept for audit, so the table grows forever. The partial indexes kept claims fast in these measurements as finished rows accumulated, but the heap does not shrink on its own; time-based partitions that can be detached avoid turning cleanup into more churn.

A health view along these lines (`sql/03_observability.sql`) covers the signals that mattered in the experiments. On a test table with a synthetic backlog it reports:

```text
                 signal                 | value |        detail
----------------------------------------+-------+-----------------------
 runnable backlog                       | 1000  | 602 s oldest
 scheduled retries                      | 0     |
 in flight (leased)                     | 5     | 5 with expired lease
 uncertain                              | 20    | 182 s oldest
 needs_review                           | 0     |
 failed (last hour)                     | 0     |
 succeeded after >1 attempt (last hour) | 0     |
 dead tuples (tool_operation)           | 3     | last autovacuum never
 oldest open transaction                | 0 s   | 0 xids behind
```

A growing oldest `uncertain` age means the reconciler or the provider's lookup is failing; `needs_review` above zero means a person must act; expired leases mean workers are dying faster than the sweeper runs. The backlog, lease and `uncertain` rows are found through the three partial indexes, which stayed tiny on a 200,000-row table (16 kB to 40 kB each, against 13 MB for the idempotency-key index, in `experiments/14_explain_observe.sh`). In the recorded session below, the claim took 0.13 ms through the partial index and 23 ms once the index was dropped and PostgreSQL had to scan and sort 201,000 rows. The `failed` and retry counts scan the table, so they belong on a slower schedule than the rest.

![EXPLAIN ANALYZE of the claim uses the partial index, then falls back to a sequential scan and sort when it is dropped.](blog/2026/12/postgresql-effectively-once-tool-execution-ai-agents-rec-r09_explain.png)

*Figure 16. The claim query on 200,000 finished and 1,000 pending operations, with the partial index and after dropping it. (Recorded terminal session.)*

## Reproducing the lab

The code, SQL and experiment scripts are in the lab repository:

**[github.com/chandanshukla1989/postgres-exactly-once-agent](https://github.com/chandanshukla1989/postgres-exactly-once-agent)**

The numbers in this article come from PostgreSQL 18.4 with default settings on macOS; any PostgreSQL 14 or later should run the SQL. You need a local server your OS user can create databases on, Python 3.10 or later, and `git`.

**1. Clone the lab and PgQue**

```bash
git clone https://github.com/chandanshukla1989/postgres-exactly-once-agent
cd postgres-exactly-once-agent
git clone https://github.com/NikolayS/pgque vendor/pgque
git -C vendor/pgque checkout v0.2.0
```

**2. Create the database and the Python environment**

```bash
createdb agent_lab
psql -d agent_lab -c "CREATE EXTENSION IF NOT EXISTS pgstattuple"
psql -X -d agent_lab -f sql/01_schema.sql

python3 -m venv .venv
.venv/bin/pip install 'psycopg[binary]' matplotlib langgraph langgraph-checkpoint-postgres \
    langchain-core
```

Every experiment script resets the schema it needs, starts the mock refund provider on `127.0.0.1:8081` and stops it when it finishes, so the steps below can run in any order.

**3. Run the correctness experiments** (each takes seconds to about a minute)

```bash
experiments/00_environment.sh              # versions and server settings
experiments/01_langgraph_resume.sh         # checkpoint resume refunds twice; durable intent does not
experiments/02_baseline.sh                 # one intent, one worker, no faults
.venv/bin/python experiments/03_race.py    # SELECT-then-INSERT vs UNIQUE, 1,000 races each
experiments/04_duplicate_intent.sh         # tool_call_id keys vs business-defined keys
experiments/06_crash.sh                    # crash before/after the provider call, stalled worker, fencing
experiments/07_lost_response.sh            # dropped responses, slow provider commit, settle window
experiments/08_retry.sh                    # known failures, backoff, terminal errors
experiments/13_txn_boundary.sh             # transaction held across the HTTP call, idle timeout
experiments/14_explain_observe.sh          # claim plans, index sizes, health view
```

**4. Run the operational experiments** (these take longer)

```bash
# SKIP LOCKED vs FOR UPDATE, short vs held transactions, 3 runs each (about 25 minutes)
mkdir -p logs
.venv/bin/python src/provider.py --port 8081 > logs/provider.log 2>&1 &
.venv/bin/python experiments/05c_repeats.py
kill %1

.venv/bin/python experiments/09_hot.py     # HOT updates per schema variant (about 2 minutes)
experiments/10_churn.sh                    # 3 x 240 s churn runs (about 13 minutes)
experiments/11_pgque_behaviour.sh          # PgQue redelivery, shared consumer, nack and DLQ
experiments/12_pgque_churn.sh              # PgQue under the same load (about 13 minutes)
```

**Where the results go.** Each script writes its text output to `evidence/raw/` and the CSV data behind the charts to `data/`, and the repository README lists every script with its runtime.

Two caveats about the numbers. They come from one laptop that was also doing other work, so throughput and latency are indicative; the correctness results (how many refunds, how many rows, which state) were identical on every run, and throughput points are medians of three runs. The churn runs used 300 operations per second for four minutes, which is enough to show the mechanisms but says nothing about the rate at which your autovacuum configuration stops keeping up. The terminal figures were recorded in separate runs from the scripted experiments, so IDs such as refund references differ between a figure and a re-run of the same scenario.

## Closing observations

I started this lab expecting the interesting part to be the database mechanics, and much of it was: the unique key that absorbed every duplicate submission, the fenced update that stopped a stale worker from overwriting a newer result, the partial index that keeps claims fast and quietly makes every state change a non-HOT update. PostgreSQL did everything it was asked to do, in every run.

The runs that went wrong went wrong at the boundary. A checkpointed agent refunded twice because a checkpoint cannot see a payment. A stalled worker refunded twice after the database had correctly fenced it out. A reconciler refunded twice because it believed a "not found" that was only true for another two seconds. A timeout that was supposed to protect the database rolled back the only record that a request had been sent. None of these are database failures, and a database cannot fix any of them alone. What it can do is refuse to pretend: record intent once, keep "maybe sent" apart from "never sent", keep "unknown" as a first-class state, and leave enough evidence behind that a person or a provider lookup can finish the job.

On the editorial question: in this lab `SKIP LOCKED` earned its place only when locks were held for a long time, and in the design that is safe for side effects, the locks are not. The churn it gets blamed for comes from the updates on the table it runs against; the lock clause itself adds none. That churn was manageable at this rate with default autovacuum settings and became lasting bloat only when something held a transaction open. PgQue removes that churn for the event stream and handles a long transaction more gracefully, but the per-operation state this problem needs still lives in an ordinary table with ordinary updates. If you are building tool execution for agents on PostgreSQL, the table design, the transaction boundaries and the provider's idempotency support will decide how many duplicate refunds you issue. The choice of queue mechanism matters much less.