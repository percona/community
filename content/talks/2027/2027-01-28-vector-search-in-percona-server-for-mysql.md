---
id: SPEAK-3716
jira: SPEAK-3716
sync: skip
title: Vector Search in Percona Server for MySQL
layout: single
speakers:
- dmitry_lenev
- satya_bodapati
talk_url: https://sessionize.com/api/v2/5fn11w3x/view/Sessions
presentation_date: '2027-01-28'
presentation_date_end: ''
presentation_time: '14:00'
room: Room 1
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
slides: ''
video: ''
images:
- talks/2027/2027-01-28-vector-search-in-percona-server-for-mysql.png
---
Semantic search, retrieval-augmented generation (RAG) and recommendations all need the same thing: finding the rows whose embeddings are closest to a query vector, fast. MySQL added a VECTOR type in 9.0, but MySQL Community 9.7 LTS still lacks vector distance functions and vector indexes. Today, MySQL users who need similarity search have to add a separate vector store, use the MyVector plugin with its sidecar index, move to a closed cloud offering, or migrate to another database.

Percona Server for MySQL 9.7 closes that gap with open-source implementations of vector distance functions in 9.7.2-2 and HNSW vector indexes in 9.7.4-4 as a tech preview. Your embeddings can now live next to the rest of your data, in the same transactions, backups, and replication.

In this talk, you will learn:

- how to create and query vector indexes, with a working product search example - how the HNSW index is built inside the server, and what that means for build time, memory, and updates - what recall and query speed to expect, and how to tune them - what the current limitations of the tech preview are - how it compares with MyVector, MariaDB Vector, and pgvector