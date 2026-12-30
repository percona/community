---
title: "How much memory does a dashboard take from your MySQL server? Five tools, measured"
date: "2026-12-30T09:00:00+00:00"
draft: false
tags: ['MySQL', 'PostgreSQL', 'InnoDB', 'Memory', 'Opensource']
categories: ['MySQL']
authors:
  - xjoc
images:
  - blog/2026/12/dashboard-memory-mysql-server-cover.png
slug: dashboard-memory-mysql-server
description: "What Grafana, Superset, Metabase, Redash and MijaScope hold in memory, what to set aside for them, and how to leave room in the InnoDB buffer pool."
---

A dashboard tool often lands on the same small server as the database. Every gigabyte it holds is a gigabyte the InnoDB buffer pool does not get.

We measured five open-source tools before connecting any data. At rest they held from 16.6 MB to 3,068 MB, and on a 1 GB server two of them did not start.

**Disclosure:** we make one of the five, [MijaScope](https://github.com/XJOC/mijhar). It is young, and we know of no outside users yet. The measuring script, the runs and all 75 readings are public.

| Tool | Held at rest (measured) | To set aside (makers' advice) | Starts on 1 GB | Starts on 2 GB |
| --- | ---: | --- | --- | --- |
| MijaScope 2.20.2 (ours) | 16.6 MB | no figure; load not measured | yes | yes |
| Grafana 13.4.1 | 794 MB | [2 to 4 GB for a small team](https://grafana.com/docs/grafana/latest/setup-grafana/installation/) | yes | yes |
| Superset 6.1.0 | 1,023 MB | [8 GB, as administrators report](https://superset.apache.org/user-docs/faq/) | yes, with processes killed | yes |
| Metabase v0.66.3.5 | 1,932 MB | [3 GB for up to 20 people at once](https://www.metabase.com/learn/metabase-basics/administration/administration-and-operation/metabase-in-production) | **no** | yes |
| Redash 26.9.0 | 3,068 MB | [at least 4 GB](https://redash.io/help/open-source/setup/) | **no** | yes, with processes killed |

## How to read these numbers

Each measured figure is the median of five runs, each on a new GitHub-hosted Ubuntu 24.04 machine with 4 processors and 16 GB, using the releases that were newest on 29 December 2026 and their default settings. "At rest" counts everything the tool's processes hold, two minutes after it first answers, with nobody signed in. One MB here is 1,000,000 bytes. `docker stats` can show much less, because it leaves out most file memory that Linux can drop.

The small servers were limits on the same machines: one processor, 1 or 2 GB shared by all containers of a tool, and no swap. MySQL was not running beside the tool, so a real database server has less to give.

Memory also depends on the limit. Metabase held 1,932 MB with the whole 16 GB machine, but 1,119 MB when its container had 2 GB, because Java plans its memory by that limit. Redash held 1,843 MB there, while Linux killed 29 to 41 of its processes in each run.

| Tool | Download | First start, 16 GB | First start, 1 GB |
| --- | ---: | ---: | ---: |
| MijaScope | 17.7 MB | 0.24 s | 0.20 s |
| Grafana | 517 MB | 4.5 s | 4.8 s |
| Superset | 979 MB | 48.0 s | 55.9 s |
| Metabase | 867 MB | 42.8 s | did not start |
| Redash | 781 MB | 24.2 s | did not start |

MijaScope, Grafana and Metabase ran as one container each. Redash came from its setup script (8 containers) and Superset from its Docker Compose file (5 containers), which its team does not recommend for production. We left out Superset's sample dashboards.

## When the tool needs its own server

Give it another machine if the memory you must set aside would push the buffer pool below what your busy data needs. On a database server with 2 GB or less, we would not add anything that holds about 1 GB before it does any work.

Moving the tool does not move its queries. If reports are heavy, point it at a replica.

## What the other four do better than ours

- **Grafana** is built to [query, visualize and alert on metrics, logs and traces](https://grafana.com/docs/grafana/latest/introduction/).
- **Superset** supports [85 databases](https://superset.apache.org/user-docs/databases/), at varying levels, and has [row-level security](https://superset.apache.org/admin-docs/security/).
- **Metabase** lets people [ask questions without SQL](https://www.metabase.com/docs/latest/questions/query-builder/editor) and maintains drivers for [18 databases](https://www.metabase.com/docs/latest/databases/connecting). Our published visual builder works on MySQL and MariaDB only.
- **Redash** reads [48 data sources](https://redash.io/help/data-sources/querying/supported-data-sources).

All four have years of use behind them. MijaScope's first release was on 8 December 2026, and it reads only MySQL, MariaDB, PostgreSQL and SQLite.

## Give the dashboard a read-only account

Whichever tool you pick, do not connect it as `root`. On MySQL 8.4:

```sql
-- The result shows the generated password. Store it now.
CREATE USER 'dashboard'@'10.0.0.25'
  IDENTIFIED BY RANDOM PASSWORD
  WITH MAX_USER_CONNECTIONS 5;

GRANT SELECT ON shop.* TO 'dashboard'@'10.0.0.25';

SHOW GRANTS FOR 'dashboard'@'10.0.0.25';
```

Replace `10.0.0.25` with the address MySQL sees. A tool in a container usually does not connect from `localhost`. [`MAX_USER_CONNECTIONS`](https://dev.mysql.com/doc/refman/8.4/en/create-user.html) caps simultaneous connections, so keep the tool's connection pool within it. It does not limit how long a query runs. In a [database-level grant](https://dev.mysql.com/doc/refman/8.4/en/grant.html), `_` is a wildcard: write `shop_eu` as `` `shop\_eu` ``. See also [generated passwords](https://dev.mysql.com/doc/refman/8.4/en/password-management.html#random-password-generation).

We tested MijaScope 2.20.2 with Percona Server 8.4.13 and generated data: it connected, listed tables, ran grouped, date and window-function queries, refused an `UPDATE`, and its visual builder worked ([run](https://github.com/XJOC/mijhar/actions/runs/52605484476)). That test connected as `root`, not as the account above.

## Leave room in the buffer pool

InnoDB uses [about 10% more than the buffer pool size](https://dev.mysql.com/doc/refman/8.4/en/innodb-parameters.html#sysvar_innodb_buffer_pool_size) you set, so:

```text
pool = (RAM - Linux and other programs - MySQL outside the pool - dashboard) / 1.1
```

On an 8 GB server with 2 GB for Grafana, and 1 GB each as our starting guess for the other two:

```text
(8192 - 1024 - 1024 - 2048) / 1.1 = 3723 MiB
```

Check those guesses with `free -m` on your own server under load. Then round **down** to a multiple of chunk size times instances. MySQL adjusts other values itself, and [may round up](https://dev.mysql.com/doc/refman/8.4/en/innodb-buffer-pool-resize.html).

```sql
SELECT @@innodb_buffer_pool_chunk_size / 1048576 AS chunk_mib,
       @@innodb_buffer_pool_instances AS instances;

-- 3712 MiB: fits 128 MiB chunks with 1 instance
SET GLOBAL innodb_buffer_pool_size = 3892314112;

SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_read%';
```

Put the same value in `my.cnf` so it survives a restart, and leave [`innodb_dedicated_server`](https://dev.mysql.com/doc/refman/8.4/en/innodb-dedicated-server.html) off on a shared machine. Then watch how fast `Innodb_buffer_pool_reads` (reads that went to disk) grows compared with `Innodb_buffer_pool_read_requests` in a busy hour, before and after.

## What we did not measure

We did not measure queries, charts, many people at once, or a server that has been busy for days. We tuned nothing. An experienced administrator may run Superset or Redash with fewer processes. Nothing here says which tool answers a question sooner.

## Repeat it

Use an Ubuntu 24.04 machine you can throw away, with Docker and Node.js 22. The script installs each tool, then deletes its images.

```sh
git clone https://github.com/XJOC/mijhar && cd mijhar
git checkout 12c0ea1290bf0e8f4efba08af9adf81a82b75014
sudo "$(which node)" scripts/compare-tools.mjs 1 whole   # or 2g, 1g
```

Read the [measurement page](https://mijascope.pages.dev/compare/), [all 75 readings](https://github.com/XJOC/mijhar/blob/12c0ea1290bf0e8f4efba08af9adf81a82b75014/docs/dashboard-tools-compared.csv), the [runs](https://github.com/XJOC/mijhar/actions/runs/52600862670) and the [script](https://github.com/XJOC/mijhar/blob/12c0ea1290bf0e8f4efba08af9adf81a82b75014/scripts/compare-tools.mjs). If you get different numbers, we want to see them.

*MijaScope is built with the help of AI tools, and AI helped draft this post. The measured figures come from the public runs.*
