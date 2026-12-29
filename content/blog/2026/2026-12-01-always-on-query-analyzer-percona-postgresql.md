---
title: "An Always-On Query Analyzer for Your Percona PostgreSQL Cluster: Can AI Watch at All Times Without Costing a Fortune?"
date: "2026-12-01T10:00:00+00:00"
tags: ['PostgreSQL', 'Kubernetes', 'Operators', 'pg_stat_statements', 'Monitoring', 'AI', 'Opensource', 'RDST']
categories: ['PostgreSQL']
authors:
  - mike_virga
images:
  - blog/2026/12/always-on-query-analyzer-cover.png
slug: always-on-query-analyzer-percona-postgresql
---

Over the years, I've worked with many different database engines, but every single time I had to diagnose the origin of slow queries, I ended up doing the same repetitive process over and over again. Manually browse query stats and sort by total time, run `EXPLAIN ANALYZE`, get the table definitions, check the statistics, and figure out whether an index already exists under another name. Then painstakingly implement a fix and do it again for the next query.

Fixes to database issues are almost always reactive. An entire database can fall over extremely quickly when an unbounded query grows without warning, but we usually start looking after somebody complains.

Full disclosure - I work for Readyset, and RDST, the open-source (Apache 2.0) tool in this post, is something we built to solve this problem for our own customers.

## Why not connect an AI agent to the database?

I think we've all had the idea that it would be useful to connect an AI to a database and have it tell us when something changes, flag regressions, and propose fixes. Then maybe I'd allow it to execute them, but I wouldn't actually do that today, because I don't want to give unfettered agent access to my database. It would also cost a lot of tokens, because for it to continuously reprocess, it has to understand what's happened in the history of my database. The data would go out of date quickly too, and constantly needing to refresh the agent's memory about my database would be a lot of repeated work.

So I want something that can be an always-on data agent, but connecting a chatbot to production is not how you get there.

## Deciding what needs attention

Nobody wants to be surprised by queries that suddenly regress or suddenly appear. General database tooling can show some of this, but it can miss things, and there isn't any intelligence behind it. You want something that's looking at all of the same signals a real DBA would, and that has the ability to make decisions, or at least to answer one question: is this something that actually requires my attention?

It's a difficult question to answer in the database world, and people quickly start ignoring alerts that don't really matter. A global rule, like alerting when a query goes over 500 ms, fails here, because it'll go off all day for some report that always takes thirty seconds and it'll never go off when a 2 ms lookup becomes a 40 ms lookup. An always-on agent is only worth having if it informs you properly, at the right time.

## How RDST watches a database

As I was trying to solve this problem, I realized that we needed a small decision engine. You don't want an LLM watching every moment, because you could spend hundreds of dollars a month having a frontier model read `pg_stat_statements` every minute on a single database, when most of the time there's nothing it needs to recommend. I wanted something small that could keep watching for deviations, and then get the larger model and the human involved when a particular query needed attention.

RDST connects to Postgres or MySQL (read only) and compares every query against its own performance every minute, using its history over the last hour, day and week, using deterministic code to note the first signs of regressions.

Then the decision engine (JEV) gets invoked to analyze, per query, how much its performance has changed, how much database time it's using, and whether it's new or old.  Database level statistics also get the same inquiry as to their health over time, including lock waits, connections and cache hit ratio.  JEV essentially answers the question “is this standard behavior for this particular query against this particular database?”  If not - notify.

In addition to the decision engine, all top queries get deeply analyzed by a large language model. The schema and query plans are collected for the expensive queries and sent to frontier model providers to analyze which indexes are missing, how the query could be rewritten, and provide the fix. Once fixes are applied, RDST continues to monitor for new regressions, and the full history of the query performance is kept in RDST's own store.

Since we're keeping the history and doing the comparisons in code, the model doesn't need to reprocess it every time. We can do all of this in cents per day per database.

## Testing it on a Percona Operator for PostgreSQL cluster

A lot of people in the Percona community are running Percona operators inside of Kubernetes, and I think this is especially useful there, so that's where I tested it. My lab was k3d, Percona Operator for PostgreSQL 3.1.0, Percona Distribution for PostgreSQL 18.6.1 and RDST from its Helm chart.

### Enabling pg_stat_statements

RDST requires that you enable `pg_stat_statements` (the operator turns it on for you if PMM is enabled with this as its query source):

```yaml
# percona/pg-db values
extensions:
  pg_stat_statements:
    enabled: true
```

The operator takes care of adding it to `shared_preload_libraries`, with Patroni restarting PostgreSQL in place, and the extension gets created in the application database.

### Installing RDST with Helm

And then you need to install RDST with Helm. I used a separate role with `pg_monitor` and `SELECT` on the application schema, and put the password in a Kubernetes Secret:

```yaml
targets:
  - name: percona-cluster1
    engine: postgresql
    host: cluster1-primary.postgres.svc.cluster.local
    port: 5432
    database: cluster1
    user: rdst
    passwordSecret: {name: percona-cluster1-rdst, key: password}
    tls: true          # the operator's pg_hba only accepts TLS for app users
    tlsVerify: false   # lab only; mount the operator's CA in production
    monitoring: true
```

```shell
helm install rdst oci://registry-1.docker.io/readysettech/rdst-helm -n rdst -f values-rdst.yaml
```

### Can it catch a regression I would have missed?

The real question I wanted to answer was: can I simulate traffic such that RDST actually catches something that I would have otherwise missed? I loaded a small shop (200,000 customers, 3 million orders, 9 million order items), ran pgbench against it, and picked this query:

```sql
SELECT id, status, total_cents, created_at
FROM orders
WHERE customer_id = $1 AND status = $2
ORDER BY created_at DESC
LIMIT 20;
```

Nobody is going to complain about a page being a few ms slower, but if we were to drop the index behind that query, it would start scanning all 3 million orders several times a second, causing its average latency to spike from 1ms to 15ms.

So I dropped the index with pgbench still running, and in under 2 minutes RDST had caught it and immediately proposed the index to put it right. The analysis for this run was based on `EXPLAIN`, with `pg_stat_statements` providing the timings:

```sql
CREATE INDEX CONCURRENTLY idx_orders_customer_id_status_created_at
ON orders (customer_id, status, created_at DESC);
```

![RDST latency chart for the Percona cluster: the drop of orders_customer_status_created_idx is marked on the timeline, and mean latency jumps right after it](blog/2026/12/rdst-latency-index-dropped.png)

![RDST inbox, Act now: SELECT on orders by customer_id went from 1.2 ms to 15 ms, grouped with three queries that were still warming up after a lab restart](blog/2026/12/rdst-inbox-finding.png)

![RDST query list: SELECT on orders by customer_id is now 82% of database time and marked Fix suggested](blog/2026/12/rdst-query-list-regressed.png)

![RDST analysis: add an index on orders (customer_id, status, created_at DESC), the same index that was dropped](blog/2026/12/rdst-fix-suggested.png)

After I applied the index, RDST verified that performance had improved, from 15 ms back to about 1 ms, and closed the finding on its own.

![RDST Closed inbox with the orders-query finding back to normal and its automatic closure recorded in the history](blog/2026/12/rdst-findings-closed.png)

*A later capture of the same orders query in the Closed inbox. The history records automatic closure by RDST.*

![RDST latency chart over the whole test: the index drop, the jump in latency, the suggested index being added, and latency back to normal](blog/2026/12/rdst-latency-after-fix.png)

## Limitations

Just as a reminder, RDST will not run any updates or create indexes against your database at this time, so for now we are leaving the actual fixes in your hands. In our next iteration we're still experimenting with an application mode where it can actually apply fixes, and there's a dry run mode where you can see what it would have done.

It reads the primary only, since `pg_stat_statements` is per instance. In Kubernetes it runs as one replica with one volume, because its local store is SQLite. Query results never leave the cluster. The query text, including the sampled parameter values used for `EXPLAIN ANALYZE`, the plans and the schema do go to the model.

## Feedback

We are giving inference away completely for free. In order to get access you just have to log in and create a [free Readyset account](https://readyset.io/docs/readyset-ai/rdst/desktop/ai-credits#sign-in-to-readyset). I'd love to hear from anyone running Percona operators: is this helping you with your database?

Read the [RDST docs](https://readyset.io/docs/readyset-ai/rdst) or [share feedback on GitHub](https://github.com/readysettech/rdst/issues).

Source: [github.com/readysettech/rdst](https://github.com/readysettech/rdst)
