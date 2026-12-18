---
title: MySQL Belgian Days 2027
description: 'MySQL Belgian Days run January 28–29, 2027 at the ICAB Incubator in
  Brussels, right before FOSDEM. Six Percona talks: vector search in Percona Server
  for MySQL, Percona Toolkit, InnoDB memory, async failovers on Kubernetes, a DuckDB
  engine for MySQL, and AI agents doing DBA work.'
layout: single
# Hand-written copy; keep jira for related talks. sync: skip blocks events_publish overwrite.
sync: skip
jira: SPEAK-3137
speakers:
- peter_zaitsev
- dmitry_lenev
- satya_bodapati
- sveta_smirnova
- ege_gunes
- marco_tusa
- vadim_tkachenko
date: '2027-01-28'
event_date_end: '2027-01-29'
EventDate: January 28–29, 2027
EventLocation: ICAB Incubator, Brussels, Belgium
event_url: https://www.mysql.com/news-and-events/events/mysql-belgian-days-2027/
event_location: Brussels
tags:
- Event
- opensource
- MySQL
events_year:
- '2027'
events_category:
- Community
events_tag:
- In-Person
- MySQL
images:
- events/2027-mysql-belgian-days/card.png
---
**MySQL Belgian Days 2027** take place on **January 28–29** at the **ICAB Incubator** in Brussels, right before FOSDEM. Two days on MySQL Community Edition, MySQL Shell, Workbench, and the wider ecosystem, with engineers from MySQL, Google, MariaDB, Percona, PlanetScale, and VillageSQL on stage.

- 📅 **January 28–29, 2027**, 09:00–18:00 CET, registration from 08:30
- 📍 **ICAB Incubator, Rue des Pères Blancs 4, Brussels**
- 🔗 **Event page:** [mysql.com](https://www.mysql.com/news-and-events/events/mysql-belgian-days-2027/) · [Full agenda](https://sessionize.com/api/v2/5fn11w3x/view/GridSmart)

Registration is required, so sign up on the event page before you come.

## Percona talks

Thursday afternoon is the one to plan around: at 14:00 you pick between vector search in Room 1 and InnoDB memory in Room 2, and Sveta follows at 16:00. On Friday, Ege is on in the morning, then Marco hosts the Extending MySQL block in Room 2 and Vadim closes the afternoon in Room 1.

### Vector Search in Percona Server for MySQL

**Speakers:** [Dmitry Lenev](/contributors/dmitry_lenev/), [Satya Bodapati](/contributors/satya_bodapati/) · Thursday, January 28, 14:00, Room 1

MySQL Community 9.7 has a VECTOR type but no distance functions and no vector indexes. Percona Server for MySQL 9.7 adds both: distance functions in 9.7.2-2 and HNSW indexes in 9.7.4-4 as a tech preview, so your embeddings live in the same transactions, backups, and replication as the rest of your data. Dmitry and Satya show how to create and query the indexes, how HNSW is built inside the server, what recall and speed to expect, and how it compares with MyVector, MariaDB Vector, and pgvector.

[Talk page](/talks/2027/2027-01-28-vector-search-in-percona-server-for-mysql/)

### Cheating to Get More Data into RAM

**Speaker:** [Peter Zaitsev](/contributors/peter_zaitsev/) · Thursday, January 28, 14:00, Room 2

Your dataset keeps growing, and more RAM isn't in the budget. Peter goes through the ways to fit more of it in memory anyway: InnoDB compression, data types, index design, and buffer pool efficiency. For each one you get where it works, where it doesn't, and what it costs you in CPU.

[Talk page](/talks/2027/2027-01-28-cheating-to-get-more-data-into-ram/)

### Keeping Percona Toolkit Up to Date: Technical and Maintenance Challenges

**Speaker:** [Sveta Smirnova](/contributors/sveta_smirnova/) · Thursday, January 28, 16:00, Room 2

When Sveta took over Percona Toolkit in 2022, she found years of backlog, disabled regression tests, and pull requests nobody had reviewed. She brought the tests back, reviewed and fixed contributor patches instead of closing them, and then moved the toolkit to MySQL 8.4 and 9.7, both of which broke code written for earlier versions. If you maintain a tool on top of MySQL, or send patches to one, this is how breaking changes and outside contributions can land without chaos.

[Talk page](/talks/2027/2027-01-28-keeping-percona-toolkit-up-to-date-technical-and-maintenance-challenges/)

### Safer Async Failovers on Kubernetes

**Speaker:** [Ege Gunes](/contributors/ege_gunes/) · Friday, January 29, 10:35, Room 2

Nobody wants to lose committed transactions, and nobody wants hours of downtime to avoid it either. Ege covers why async failovers on Kubernetes are hard and how Orchestrator and automation make them safer.

[Talk page](/talks/2027/2027-01-29-safer-async-failovers-on-kubernetes/)

### If It Walks Like InnoDB and Quacks Like DuckDB

**Speaker:** [Marco Tusa](/contributors/marco_tusa/) · Friday, January 29, 13:40, Room 2 · Extending MySQL block

Keep tables small so OLTP stays fast, purge old rows, and hope nobody asks for last year's numbers. Marco's answer is a DuckDB secondary engine for MySQL and Percona Server 9.7: a loadable plugin with no core patches. It reads the binary log, keeps a columnar copy, and takes the expensive analytical queries, which came back two orders of magnitude faster on his test workload. Purged rows get archived instead of deleted. The engine either returns exactly what InnoDB would, down to the last DECIMAL digit, or hands the query back to InnoDB with a reason.

[Talk page](/talks/2027/2027-01-29-if-it-walks-like-innodb-and-quacks-like-duckdb/)

### Can an AI Agent Do DBA Work?

**Speaker:** [Vadim Tkachenko](/contributors/vadim_tkachenko/) · Friday, January 29, 14:30, Room 1

Vadim gives several LLMs, mostly open-weight, the same DBA tasks in plain English: install MySQL, set up replication with encrypted traffic, and handle one request that can't be done. A harness runs their commands on real servers and records whether each task finished, how long it took, and what it cost. You'll see where the models failed and where they quietly did something else. The code is open source, so you can rerun the tests with your own models.

[Talk page](/talks/2027/2027-01-29-can-an-ai-agent-do-dba-work/)

## After Belgian Days

On the weekend we move on to [FOSDEM 2027](/events/2027-fosdem/), where Percona has a stand and several talks, including two in The M-ecosystem track on Sunday morning.
