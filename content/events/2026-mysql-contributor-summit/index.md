---
title: November 2026 MySQL Contributor Summit
description: 'Cătălin Beșleagă and Pawel Olchawa presented MySQL contributions on November 4–5: vector distance functions and an InnoDB LRU mutex fix.'
layout: single
sync: skip
jira: SPEAK-3415
speakers:
- catalin_besleaga
- pawel_olchawa
date: '2026-11-04'
event_date_end: '2026-11-05'
EventDate: November 4–5, 2026
EventLocation: Online
event_url: https://blogs.oracle.com/mysql/november-2026-mysql-contributor-summit-advancing-community-collaboration
event_location: Online
tags: ["Event", "MySQL", "Open-Source", "speaking"]
events_year: ["2026"]
events_tag: ["Online", "MySQL"]
events_category: ["Speaking"]
images:
- events/2026-mysql-contributor-summit/card.png
---

The **November 2026 MySQL Contributor Summit** took place online on **November 4–5**. Contributors from Oracle, Google, AWS, Percona, and others reviewed proposals in public, from vector search to performance and observability.

- 📅 **November 4–5, 2026**
- 📍 **Online**
- 🔗 **Recap:** [Oracle MySQL blog](https://blogs.oracle.com/mysql/november-2026-mysql-contributor-summit-advancing-community-collaboration)

Session times were not on the public agenda, so the talk pages have the summit date and no clock time.

## Percona talks

### VECTOR_DISTANCE - Similarity Search in MySQL

**Speaker:** [Cătălin Beșleagă](/contributors/catalin_besleaga/)

`DISTANCE()` and `VECTOR_DISTANCE()` compare two vectors in SQL with Euclidean, squared Euclidean, cosine, dot product, or Manhattan distance. The work is a pull request for MySQL, not a feature in MySQL Community Edition yet.

[Talk page](/talks/2026/2026-11-04-vector-distance-similarity-search-in-mysql/) · [Recording](https://www.youtube.com/watch?v=Gdjn2lkBY28) · [Pull request](https://github.com/mysql/mysql-server/pull/860)

### Optimization for InnoDB buffer pool LRU mutex contention

**Speaker:** [Pawel Olchawa](/contributors/pawel_olchawa/)

On a memory-bound workload, throughput drops once connections pass the CPU count because the LRU list mutex is held too long and eviction restarts from the tail. The shorter critical section and the scan fix are in Percona Server for MySQL 8.4.11 and proposed upstream.

[Talk page](/talks/2026/2026-11-04-optimization-for-innodb-buffer-pool-lru-mutex-contention/) · [Recording](https://www.youtube.com/watch?v=WUgtY7oCdMc) · [Proposal](https://github.com/mysql/mysql-community/issues/155)
