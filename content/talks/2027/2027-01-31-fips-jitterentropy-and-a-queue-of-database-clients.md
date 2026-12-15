---
id: SPEAK-3493
jira: SPEAK-3493
sync: skip
aliases:
- /talks/2027/2027-01-30-fips-jitterentropy-and-a-queue-of-database-clients/
title: FIPS, jitterentropy, and a queue of database clients
layout: single
speakers:
- jean_da_silva
talk_url: https://fosdem.org/2027/schedule/event/fosdem-2027-13502-fips-jitterentropy-and-a-queue-of-database-clients/
presentation_date: '2027-01-31'
presentation_date_end: ''
presentation_time: 09:00
room: UA2.114 (Baudoux)
talk_year: '2027'
event: FOSDEM 2027
event_jira: SPEAK-2961
event_status: Accepted
event_date_start: '2027-01-30'
event_date_end: '2027-01-31'
event_url: https://fosdem.org/2027/
event_location: Brussels
talk_tags: []
slides: ''
video: ''
images:
- talks/2027/2027-01-31-fips-jitterentropy-and-a-queue-of-database-clients.png
---
A database restarted, its clients reconnected all at once, and it took hours to recover. One node filled up with more than 7,000 sockets in CLOSE-WAIT, and some TLS handshakes took minutes to complete. The only node in the replica set without a FIPS kernel recovered normally. On one FIPS node, about 85% of the database's CPU cycles went into getrandom() during TLS handshakes, and the reseeds behind those calls ran jitterentropy.

This talk retraces the investigation from the symptom, through a lab reproduction, down to jent_measure_jitter(). It shows how perf and strace helped spot the problem, covers what helps today, and ends with the questions it leaves open: why each new connection costs several reseeds, and why the reseeds wait on each other.