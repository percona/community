---
id: SPEAK-3718
jira: SPEAK-3718
sync: skip
title: If It Walks Like InnoDB and Quacks Like DuckDB
layout: single
speakers:
- marco_tusa
talk_url: https://sessionize.com/api/v2/5fn11w3x/view/Sessions
presentation_date: '2027-01-29'
presentation_date_end: ''
presentation_time: '13:40'
room: Room 2
talk_year: '2027'
event: MySQL Belgian Days 2027
event_jira: SPEAK-3137
event_status: Accepted
event_date_start: '2027-01-28'
event_date_end: '2027-01-29'
event_url: https://www.mysql.com/news-and-events/events/mysql-belgian-days-2027/
event_location: Brussels
talk_tags:
- MySQL
- DuckDB
slides: ''
video: ''
images:
- talks/2027/2027-01-29-if-it-walks-like-innodb-and-quacks-like-duckdb.png
---
How many times have we said that when doing reviews to our customers? Keep the tables small so OLTP stays fast, purge the old rows, and pray nobody from Finance asks for last year's numbers. Every analyst knows the other half: their report runs for twenty minutes, InnoDB scans a few hundred million rows one by one, and the DBA gets the blame anyway.

This talk introduces a DuckDB secondary engine for MySQL and Percona Server 9.7: a loadable plugin, with zero core patches, built on the same secondary engine API MySQL already ships. InnoDB stays in charge. A duck lives next to it, reads the binary log, and keeps a columnar copy in DuckDB/DuckLake. The optimizer quietly sends the expensive analytical queries to the duck. On our test workload they came back two orders of magnitude faster.

And when we purge old rows from InnoDB with a tagged transaction, the duck doesn't delete them: it archives them. LIVE scope shows today, FULL scope shows everything, under the same table names.

The duck has one strict rule: it never lies. Every query either returns exactly what InnoDB would return, down to the last DECIMAL digit, or it goes back to InnoDB with a named reason. That means weight strings, so José and jose finally agree under utf8mb4_0900_ai_ci; MySQL's own DECIMAL division; NULLs sorted the MySQL way; and hundreds of queries tested by running them twice and diffing.

I will show how it works, what it refuses and why, and how we monitor it with PMM.