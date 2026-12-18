---
id: SPEAK-3713
jira: SPEAK-3713
sync: skip
title: 'How an Elephant Learned to Ride a Chameleon: PostgreSQL on OBS'
layout: single
speakers:
- ricardo_dias
- kai_wagner
talk_url: https://www.suse.com/susecon/sessions/?search=PostgreSQL
presentation_date: '2027-02-15'
presentation_date_end: ''
presentation_time: ''
room: ''
talk_year: '2027'
event: SUSECON 2027
event_jira: SPEAK-3712
event_status: Accepted
event_date_start: '2027-02-15'
event_date_end: '2027-02-17'
event_url: https://www.suse.com/susecon/
event_location: Barcelona
talk_tags:
- PostgreSQL
slides: ''
video: ''
images:
- talks/2027/2027-02-15-how-an-elephant-learned-to-ride-a-chameleon-postgresql-on-obs.png
---
Shipping a PostgreSQL distribution means building dozens of packages for many Linux distributions and architectures, then turning them into container images and binary tarballs, all kept in sync and rebuilt whenever a dependency changes. The Postgres team of Percona moved this whole process onto the openSUSE Open Build Service, in collaboration with SUSE engineering.

This talk covers the pipeline we built on top of OBS. A GitHub repository is the single source of truth and syncs to OBS through GitHub Actions. OBS builds RPM and DEB packages, then containers and tarballs, and rebuilds everything that depends on a change. Our own obs-sync service publishes the results to repo.percona.com, Docker Hub and downloads.percona.com, and obs-dashboard gives the team a live view of build health.

We'll share what worked, what we had to build ourselves, the fixes we contributed back to OBS, and how we shipped our first releases this way.