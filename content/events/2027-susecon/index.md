---
title: SUSECON 2027
description: SUSECON 2027 · 2027-02-15 – 2027-02-17 · Barcelona · how Percona builds
  its PostgreSQL distribution on the openSUSE Open Build Service
layout: single
sync: skip
jira: SPEAK-3712
speakers:
- ricardo_dias
- kai_wagner
date: '2027-02-15'
event_date_end: '2027-02-17'
event_url: https://www.suse.com/susecon/
event_location: Barcelona
tags:
- Event
- opensource
- speaking
events_year:
- '2027'
events_category:
- Speaking
events_tag:
- In-Person
images:
- events/2027-susecon/card.png
---

**SUSECON 2027** runs **February 15–17, 2027** at the **Palau de Congressos de Catalunya** in Barcelona. It's SUSE's conference for Linux, cloud native, edge, and open source infrastructure, with more than 100 breakout sessions and free certification exams on site.

- 📅 **February 15–17, 2027**
- 📍 **Palau de Congressos de Catalunya, Avinguda Diagonal 661, Barcelona**
- 🔗 **Event page:** [suse.com/susecon](https://www.suse.com/susecon/) · [Session catalog](https://www.suse.com/susecon/sessions/)

The schedule isn't out yet. We'll add the day, time, and room once SUSE publishes them.

## Percona talk

### How an Elephant Learned to Ride a Chameleon: PostgreSQL on OBS

**Speakers:** [Ricardo Dias](/contributors/ricardo_dias/), [Kai Wagner](/contributors/kai_wagner/) · Open Source Project track · Time and room to be announced

Shipping a PostgreSQL distribution means dozens of packages across Linux distributions and architectures, plus container images and tarballs, all rebuilt when a dependency changes. Percona's PostgreSQL team moved that whole process onto the openSUSE Open Build Service, together with SUSE engineering.

A GitHub repository is the single source of truth and syncs to OBS through GitHub Actions. OBS builds RPM and DEB packages, then containers and tarballs, and rebuilds everything downstream of a change. The team's own obs-sync service publishes to repo.percona.com, Docker Hub, and downloads.percona.com, and obs-dashboard shows build health live. You'll hear what worked, what they had to build themselves, which fixes went back upstream to OBS, and how the first releases shipped.

[Talk page](/talks/2027/2027-02-15-how-an-elephant-learned-to-ride-a-chameleon-postgresql-on-obs/)

If you package software for more than one distribution, this one is worth your hour.
