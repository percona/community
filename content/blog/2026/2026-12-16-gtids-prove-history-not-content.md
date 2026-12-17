---
title: "GTIDs Prove History, Not Content: Lessons from a Cross-Cloud MySQL Migration"
date: "2026-12-16T00:00:00+00:00"
tags: ['MySQL', 'Replication', 'GTID', 'Migration', 'Opensource']
categories: ['MySQL']
authors:
  - carlos_furushima
images:
  - blog/2026/12/rds-mysql-heatwave-blue-green-cover-en.png
excerpt: "Two servers can report the same gtid_executed and still hold different data. What we learned about relays, replication filters and rollback checks while moving a production MySQL between clouds with the way back armed."
---

Imagine we have just moved a production MySQL to a new primary, and the previous one is still there as the way back. A transaction changes a stock balance on the new primary and commits. If we had to roll back right now, which balance would we find on the old one?

Until the first write lands on the target, the answer is easy. After it, you have to **prove** that the old primary received every change. This post covers the replication side of that proof, from a real two-stage migration: MySQL 8.0 → 8.4 with a native Blue/Green upgrade on Amazon RDS, then RDS 8.4 → MySQL HeatWave 8.4 through an intermediate MySQL server (the *relay*), with reverse replication armed before the cutover. Everything below applies to any MySQL 8.0/8.4 replication chain.

![From MySQL 8.0 to 8.4, then across clouds through a relay](blog/2026/12/rds-mysql-heatwave-blue-green-cover-en.png)

## Why two switchovers?

First, we upgrade MySQL from 8.0 to 8.4 inside RDS. Only then do we move writes from RDS 8.4 to MySQL HeatWave 8.4 on OCI.

If a stored routine fails right after the upgrade, we can investigate the version change while still on RDS. When we move to OCI, we already know how that routine behaves on 8.4. Service, parameter, privilege and topology differences remain, but one important variable is gone from the diagnosis.

**Blue/Green** means keeping the live environment, the Blue, while we prepare and validate the candidate, the Green. A *switchover* is the planned exchange of roles. One rule runs through the whole process. For each migrated data set, only one database may accept independent writes at a time. During the switch, both may be closed to those writes for a while.

| Moment | Who receives writes | Role of the other database |
|---|---|---|
| Upgrade being prepared | RDS 8.0 | RDS 8.4 receives the copy |
| Upgrade completed | RDS 8.4 | RDS 8.0 is isolated |
| Migration in progress | RDS 8.4 | HeatWave 8.4 receives the changes |
| After promotion | HeatWave 8.4 | RDS 8.4 follows through the reverse path |

In the first stage we use **Amazon RDS Blue/Green Deployments**. In the second, the two services have independent controls. It is up to the database administrator (DBA) to coordinate the channels, the accounts, the proof of convergence and the release of writes. The Green of the first stage becomes the Blue of the second.

In the second stage RDS does not replicate to HeatWave directly. An intermediate MySQL server, the **relay**, sits between them. A relay is worth its cost when the target already has its own history, when its high availability must stay on during the load, and when you need control over the starting point and the way back. The forward path has two hops: RDS → relay starts at the RDS binlog file and position that match the initial copy, and relay → HeatWave uses GTID auto-positioning. After the cutover the chain runs in reverse, HeatWave → relay by GTID and relay → RDS by file and position, and that reverse chain is the way back.

Why mix the two methods? A binlog file and position only mean something on the server that wrote them. Files with the same name on different servers have unrelated offsets, and after a switchover the writer is a different server with its own binlog. A GTID keeps its meaning on every hop. That is why every check below compares GTID sets, even on the hops that are positioned by file and position.

## Inside the relay, and proving the content

So far we have treated the relay as one link in the chain. Now we open it up. It is the only piece of the path that belongs entirely to the DBA: the source follows RDS rules, the target follows the managed service's rules, and the relay follows ours. That is why the controls live there. It is also where a small slip has the most expensive effect.

> **Three ideas to keep from this part**
>
> - A replication filter does not delete GTIDs: it empties them. The history stays complete; the content does not.
> - One forgotten write on the relay can make the rollback math impossible to close.
> - `CONCAT_WS` ignores `NULL`, and so does a naive checksum. Comparing data has traps of its own.

### The relay contract

Think of the relay as a server with no life of its own. Everything it publishes must have come from a source, with the original GTID. It serves no application, keeps no local business data, and decides nothing on its own. The settings below turn that contract into configuration.

![The relay between the source and the next hop: receiver, relay log, applier and binlog, with its four rules](blog/2026/12/rds-mysql-heatwave-blue-green-13-relay-contract.png)

| Setting | Value | Why |
|---|---|---|
| `gtid_mode` and `enforce_gtid_consistency` | `ON` | The next hop uses GTID auto-positioning |
| `log_bin` and `log_replica_updates` | enabled | The relay republishes what it applies, keeping each source's GTID |
| `binlog_format` | `ROW` | Each row change travels ready-made, with no re-execution |
| `sync_binlog` and `innodb_flush_log_at_trx_commit` | `1` | The relay is the chain's durable queue. A binlog lost here becomes a gap in the next hop |
| `binlog_expire_logs_seconds` | longer than the worst tolerated outage | The relay's retention decides how long the next hop can stay stopped |
| `replica_preserve_commit_order` | `ON` (default in 8.4) | With parallel apply, prevents gaps in the executed set |
| `relay_log_recovery` | `ON` | After a crash, discards unapplied relay logs and fetches them again from the source |
| `super_read_only` | `ON` | Blocks client writes, administrative ones included. Replication threads keep applying |
| Filters | per channel, explicit | `CHANGE REPLICATION FILTER ... FOR CHANNEL` keeps a global rule from leaking into the other direction |

One detail makes the relay more than a repeater. On the reverse path the source becomes HeatWave, and its binlog retention is short by default. As long as the relay's receiver keeps up with that source, the events are stored on the relay's disk, under the retention we chose. **The relay trades a retention you don't control for one you do**, as long as its receiver doesn't stop. That is why the relay's receiver deserves its own alert.

The relay also needs the same dependencies as the source. If the source writes in sessions that use a named time zone, the relay's time zone tables must be loaded before the first transaction that uses it. Otherwise the channel stops. Prepare those dependencies during rehearsal and load them without generating GTIDs, as shown next.

### Rule zero: no GTID is born on the relay

Every transaction written directly on the relay gets a GTID with the relay's own UUID. That includes a monitoring account, a helper table, or a quick fix. That GTID goes into the binlog, and the next hop's auto-positioning delivers it to the target. If the account that applies events on the target lacks the privilege for that statement, the channel stops.

The subtler effect shows up on the way back. The rollback check usually requires the source to contain everything the relay knows. A transaction born on the relay will never exist on the source. The wait never ends, and rollback looks impossible because of a change nobody remembers making.

```sql
WITH example AS (
  SELECT 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa:1-500,cccccccc-cccc-cccc-cccc-cccccccccccc:1-4' AS relay,
         'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa:1-500' AS from_sources
)
SELECT GTID_SUBTRACT(relay, from_sources) AS born_on_relay
FROM example;
```

The result `cccccccc-…:1-4` is the problem. On a real relay, replace the literals with `@@GLOBAL.gtid_executed` and the expected set from the sources. The control has three layers:

1. **Prevent.** Keep `super_read_only` on. Every piece of local maintenance, such as monitoring accounts or time zone tables, runs in a session with `SET SESSION sql_log_bin = 0`.
2. **Detect.** Alert whenever the relay holds GTIDs with its own UUID beyond a declared set.
3. **Fix narrowly.** If a local GTID has already propagated, declare the exact set and subtract it from the coverage checks. When the target rejects those transactions, and only after confirming they carry no in-scope data, the target can record the same GTID as an empty transaction.

```sql
SET GTID_NEXT = 'cccccccc-cccc-cccc-cccc-cccccccccccc:1';
BEGIN; COMMIT;
SET GTID_NEXT = 'AUTOMATIC';
```

Notice the symmetry. `sql_log_bin = 0` is the remedy for relay maintenance and also the quietest way to create a difference no GTID will ever show. Use it only for objects outside the replicated scope.

In this design we used one narrow, automated exception. The channel may be unblocked without a human only when two conditions hold at once: the error is a privilege error, and the statement is account management, which by policy does not cross the chain. Any data error keeps the channel stopped and pages someone. Every unblock records the GTID, the statement and the reason, so the data comparison knows exactly what was treated as empty.

### Filters: what they hide from GTIDs

The MySQL documentation is explicit: filters apply to the transaction data, not to the GTID. When a replica discards a transaction, it records the identifier followed by an empty transaction containing only `BEGIN` and `COMMIT`. With the binlog enabled, that empty transaction also flows to the next hop.

![Transaction 102 is filtered and reaches the target as an empty BEGIN/COMMIT, so both GTID histories match](blog/2026/12/rds-mysql-heatwave-blue-green-14-empty-transaction.png)

The history on both sides is now identical, but transaction 102 changed rows only on the source. In this example that is intended, because the audit table is out of scope. The risk appears when a filter discards something that should have passed. The GTID set still says everything arrived.

Three behaviors explain most surprises:

- **With row-based logging, a database filter checks the database of the changed table.** With statement-based logging, it checks the session's default database, set by `USE`. DDL statements are always logged as statements, even with `binlog_format = ROW`. For DDL, the session's `USE` matters again.
- **Table filters do not reach tables that are changed implicitly.** The documentation cites a `GRANT`, which changes tables in the `mysql` schema without naming them and is therefore not stopped by a filter on `mysql.%`. Account statements such as `CREATE USER` also got past table filters during rehearsal. Keep identities out of replication.
- **Routines and events are not tables.** A table filter can let through the creation of another schema's procedure. Where the scope is a whole database, a database filter (`REPLICATE_DO_DB`) is more predictable.

MySQL shows how many times each channel filter has been used. A counter rising on a channel that should not discard anything is an early warning.

```sql
SELECT CHANNEL_NAME, FILTER_NAME, FILTER_RULE, CONFIGURED_BY, ACTIVE_SINCE, COUNTER
FROM performance_schema.replication_applier_filters;
```

### Four ways to have the same GTIDs and different data

| Cause | Why the GTID misses it | How to detect it |
|---|---|---|
| A filter wider than intended | The transaction becomes empty and keeps its identifier | Filter counter and key-based comparison |
| An empty transaction used to unblock a channel | The GTID shows as applied | A record of every unblock and a comparison of the affected objects |
| A direct write to a copy with `sql_log_bin = 0` | No GTID is generated | Data comparison and `super_read_only` |
| Same statement, different effect | The identifier matches and the result does not | Row-based logging, identical session variables, data comparison |

The reverse case exists too. A relay with local GTIDs has a different history from the source and identical business data. History and content are different questions, and each needs its own proof.

### How we proved the content

A comparison only makes sense when every copy represents the same logical point. The protocol we used has three steps and a verdict.

![Three-step content proof: freeze, check and compare, with an equal, divergent or inconclusive verdict](blog/2026/12/rds-mysql-heatwave-blue-green-15-content-proof.png)

1. **Freeze.** On the relay, stop only the inbound channel's applier with `STOP REPLICA SQL_THREAD FOR CHANNEL`. The receiver keeps downloading events into the relay log, so the source doesn't purge history out from under us while we compare. The target catches up to the relay, and a reference replica of the source is positioned at the same set.
2. **Check.** Read `@@GLOBAL.gtid_executed` on all three servers. The difference in each direction must be empty, except for the declared local set. Don't trust the `UNTIL` clause used to stop a replica on its own: check the executed set after it has stopped.
3. **Compare.** Split each table into primary-key ranges and compute, per range, the row count and a summary of the columns, running the same query on every side.

```sql
SET SESSION time_zone = '+00:00';

SELECT COUNT(*) AS row_count,
       SUM(CRC32(CONCAT_WS('#', id, item, balance, updated_at,
           CONCAT(ISNULL(item), ISNULL(balance), ISNULL(updated_at))))) AS summary
FROM stock
WHERE id BETWEEN 1 AND 50000;
```

Every line of that query has a reason:

- **Fixed time zone.** `TIMESTAMP` values are converted to the session time zone when read. Two servers with different default zones produce different text for the same instant.
- **Null markers.** `CONCAT` returns `NULL` if any argument is null, and the row vanishes from the sum. `CONCAT_WS` skips nulls, so `('a', NULL, 'b')` and `('a', 'b', NULL)` produce the same text. The `ISNULL` markers fix both traps.
- **Sum instead of XOR.** `BIT_XOR` cancels identical pairs. In tables without a key, two duplicate rows disappear from the summary.
- **Same query, same character set.** The summary is computed over bytes. Connections with different character sets produce different bytes.

Try the null trap on any server:

```sql
SELECT CONCAT_WS('#', 'a', NULL, 'b') AS first_value,
       CONCAT_WS('#', 'a', 'b', NULL) AS second_value,
       CONCAT('a', NULL, 'b')        AS third_value;
```

The first two return `a#b` and the third returns `NULL`. Avoid `CHECKSUM TABLE` across different servers: the documentation warns that its value depends on the table's row format. A 32-bit summary can also collide, though rarely. For stronger proof, compare divergent ranges row by row or use a wider hash function.

### Why not pt-table-checksum or pt-table-sync?

Chunked checksums are also how `pt-table-checksum` works. The difference is where the queries run: the tool runs them on the source and lets them replicate, so each replica computes its own result. Three documented properties of the tool collide with this chain:

- **It needs statement-based replication.** The Percona documentation says checksums "will not replicate past any replicas using row-based replication that are sources for further replicas". Our relay is exactly that: `binlog_format = ROW` with `log_replica_updates`. HeatWave would receive the relay's results as rows instead of computing its own.
- **It refuses to run when replicas have replication filters.** `--check-replication-filters` is on by default, and the relay has explicit per-channel filters.
- **It writes on the source.** The checksum table lives on the source and replicates. In this design every new source GTID is something the rollback check must account for, and if the checksum table is outside the replicated scope, its writes reach the target as empty transactions: the same "same GTIDs, different data" pattern this post is about.

`pt-table-sync` was ruled out for a simpler reason. To fix a replica it always makes the changes on the replication source. During the switchover, writes are closed on purpose, and anything written on the source becomes one more transaction the way back must carry. So we ran the same read-only query on every server, at a frozen GTID set, and repaired nothing automatically. In a chain with no row-based intermediate source and no filters, these limitations do not apply. For MySQL 8.4, use Percona Toolkit 3.7.0 or later, the release that added 8.4 support.

The verdict has three states: **equal**, **divergent** or **inconclusive**. An interrupted read, an unread range, or a change in the server being measured produces inconclusive, and inconclusive never counts as equal. On a highly available target, the primary member can change during maintenance. Identify the target by its group and check which member answered each read.

The full comparison has a limit: it proves the past up to the frozen point. Transactions after it are covered at the switchover by two checks. The first compares GTID sets. The second is a *marker*: a row committed in a replicated control table on the source and read back on the target. The GTID check proves history; the marker proves the chain is really delivering in-scope rows end to end, because a filter that drops its table would keep it from ever arriving.

### The minimum relay dashboard

| Signal | Where to read it | Alert when |
|---|---|---|
| Receiver of each channel | `replication_connection_status` | State other than `ON`, even with no recorded error |
| Applier and workers | `replication_applier_status_by_worker` | Any non-zero `LAST_ERROR_NUMBER` |
| End-to-end lag | Age of the marker written on the source and read on the target | Above the agreed limit, regardless of each hop's lag |
| Local GTIDs on the relay | `GTID_SUBTRACT` on the executed set | Any identifier outside the declared set |
| Filters | `replication_applier_filters` | Counter rising on a channel that should not filter |
| Retention | Relay's oldest binlog and the oldest transaction still owed | The queue approaches the purge horizon |
| Disk | Relay logs and binlogs | Growth without matching consumption |

End-to-end lag deserves emphasis. Every hop can show zero lag while a stopped channel with no error holds back the whole chain. A dashboard that doesn't read the final target gives false comfort.

### How a rollback check can wait forever

Imagine the relay ran a local administrative transaction before the rollback position was recorded. HeatWave knows that transaction's identifier. RDS started reading the relay after it. If we require RDS to contain every identifier HeatWave knows, we may wait forever for an event that will never pass through that channel.

![RDS starts at T47 and receives T47 to T49; a local relay event before the mark is never resent](blog/2026/12/rds-mysql-heatwave-blue-green-10-boundary.png)

One way to structure the proof is to record HeatWave's set right before writes open, called initial H here. When deciding to go back, we suspend new writes and capture final H. We compute the difference between final H and initial H and classify the events by scope. For each due transaction, we confirm it is present on the relay and on RDS. This calculation assumes the earlier base was reconciled and that no in-scope commit fell outside the marks.

```sql
-- Synthetic sets: 'bbbb...' stands for writes made on OCI
SET @h_initial = 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb:1-500';
SET @h_final   = 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb:1-512';
SET @rds       = 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa:1-47,
                  bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb:501-511';

-- Naive question: does RDS have everything HeatWave knows?
SELECT GTID_SUBTRACT(@h_final, @rds) AS endless_wait;

-- Right question: does RDS have everything written since writes opened?
SELECT GTID_SUBTRACT(GTID_SUBTRACT(@h_final, @h_initial), @rds) AS missing_on_rds;
```

The first query returns the set `bbbbbbbb-…:1-500:512`. Identifiers 1 to 500 belong to the history HeatWave already had, and they will never pass through the RDS channel: that is exactly the wait that never ends. The second returns only `:512`. Until that difference is empty, the way back is not proven. It does not replace classification either: if the delta contains a local transaction that should not cross the chain, that exclusion must be justified event by event.

Do not exclude a whole source just because a local GTID is present. Identify the event, its position, the tables it touches and why it falls outside the due set. Any unclassified transaction prevents closing the proof.

## Try it yourself

The checks used above (relay-local GTIDs, filter counters, rollback coverage, bounded waits, real lag, NULL-safe content summaries) are in a small MIT-licensed repository with a two-minute Docker lab that reproduces *same GTIDs, different data* on 8.0 and 8.4: **https://github.com/dbafurushima/mysql-way-back-checks**

The full article, with the switchover runbook, the reverse path, the live dashboard and a FAQ, is here: [From Amazon RDS to MySQL HeatWave on OCI with a two-stage Blue/Green](https://furushima.com.br/en/blog/rds-mysql-to-heatwave-oci-blue-green-relay/).
