---
title: FOSDEM 2027
description: Percona sponsors FOSDEM 2027 in Brussels on January 30–31, runs a stand,
  and brings talks from Peter Zaitsev, Kris Buytaert, Jean da Silva, and Yura Sorokin.
layout: single
# Hand-written copy; keep jira for related talks. sync: skip blocks events_publish overwrite.
sync: skip
jira: SPEAK-2961
upcoming_pin: true
speakers:
- peter_zaitsev
- kris_buytaert
- jean_da_silva
- yura_sorokin
- evgeniy_patlan
date: '2027-01-30'
event_date_end: '2027-01-31'
EventDate: January 30–31, 2027
EventLocation: ULB Solbosch Campus, Brussels, Belgium
event_url: https://fosdem.org/2027/
event_location: Brussels
tags:
- Event
- opensource
- sponsorship
- speaking
events_year:
- '2027'
events_category:
- Sponsorship
- Speaking
events_tag:
- In-Person
images:
- events/2027-fosdem/card.png
---
**FOSDEM 2027** takes place on **January 30–31** at the **ULB Solbosch Campus** in Brussels. It is a free, volunteer-run weekend for people who write and run free and open source software: no registration, dozens of developer rooms, and thousands of contributors in one place.

- 📅 **January 30–31, 2027**
- 📍 **ULB Solbosch Campus, Av. F. D. Roosevelt 50, Brussels**
- 🔗 **Event page:** [fosdem.org/2027](https://fosdem.org/2027/)

## Percona at FOSDEM

Percona is a [FOSDEM 2027 sponsor](https://fosdem.org/2027/support/sponsors/#percona) and has a [stand](https://fosdem.org/2027/news/accepted-stands-complete/). Come by to talk about MySQL, PostgreSQL, MongoDB, Valkey, and running databases on Kubernetes with the engineers who build and support them.

## Percona talks

Saturday is about infrastructure: Kris Buytaert on MattX at 13:00 and 14:00, Evgeniy Patlan on build provenance at 15:00, and Peter Zaitsev on network observability at 16:10. On Sunday morning, Jean da Silva opens the Kernel devroom at 09:00, and two MySQL talks share UD2.218A: Peter opens The M-ecosystem track at 09:07, and Yura Sorokin follows at 11:55. Peter also speaks in the Monitoring and Observability devroom on Sunday, time to be announced.

### Networking Observability Essentials - How to Know if the Network is at Fault with eBPF

**Speaker:** [Peter Zaitsev](/contributors/peter_zaitsev/) · Network · Saturday, January 30, 16:10, UB5.132

When a service slows down, the network is often the cause, not the application. Peter covers the networking observability basics you need to tell the two apart, and how eBPF gives you visibility into what the network is actually doing.

[Talk page](/talks/2027/2027-01-30-networking-observability-essentials-how-to-know-if-the-network-is-at-fault-with-ebpf/)

### The State of the MySQL Ecosystem

**Speaker:** [Peter Zaitsev](/contributors/peter_zaitsev/) · The M-ecosystem · Sunday, January 31, 09:07, UD2.218A

MySQL is over 30 years old and still everywhere, but a large installed base is not the same as a growing ecosystem. Peter looks at what Oracle, MariaDB, Percona Server for MySQL, VillageSQL, and AliSQL are doing, what's changing around the database itself, and what the community has to do next to keep it growing.

[Talk page](/talks/2027/2027-01-31-the-state-of-the-mysql-ecosystem/)

### Replicate from the Archive: Percona Binlog Server as a MySQL Replication Source

**Speaker:** [Yura Sorokin](/contributors/yura_sorokin/) · The M-ecosystem · Sunday, January 31, 11:55, UD2.218A

If your PITR still depends on `mysqlbinlog --read-from-remote-server` and a few glue scripts, this one is for you. Percona Binlog Server is a new open source (GPL-2.0) tool that streams binlogs to local disk or S3-compatible storage and serves them back to replicas over the MySQL protocol. Yura walks through the architecture, then the scenarios: continuous archiving, long binlog retention without growing the primary's disk, cross-region DR relays, and rebuilding a replica after the primary has purged its binlogs.

[Talk page](/talks/2027/2027-01-31-replicate-from-the-archive-percona-binlog-server-as-a-mysql-replication-source/)

### Observability in the Age of AI

**Speaker:** [Peter Zaitsev](/contributors/peter_zaitsev/) · Monitoring and Observability · Sunday, January 31, time and room to be announced

Metrics, logs, and traces don't tell you why a model got slower or more expensive between two requests. Peter covers what else to watch when your application depends on AI, from inference latency and token consumption to GPU utilization and model quality, and how open source observability tools connect it to the rest of your stack.

[Talk page](/talks/2027/2027-01-31-observability-in-the-age-of-ai/)

### FIPS, jitterentropy, and a queue of database clients

**Speaker:** [Jean da Silva](/contributors/jean_da_silva/) · Kernel devroom · Sunday, January 31, 09:00, UA2.114 (Baudoux)

A database restart, a reconnect storm, and thousands of sockets stuck in CLOSE-WAIT, but only on the FIPS nodes. Jean follows the investigation with perf and strace from the symptom down to `jent_measure_jitter()` in the kernel.

[Talk page](/talks/2027/2027-01-31-fips-jitterentropy-and-a-queue-of-database-clients/)

### MattX, the openMosix revival

**Speaker:** [Kris Buytaert](/contributors/kris_buytaert/) · HPC and Big Data · Saturday, January 30, 13:00, UB5.230

openMosix let processes migrate across a cluster, then stalled before the 2.6 kernel. Two of its original team members are bringing it back as MattX. Kris shows where the project is today and how the EESSI demo suite helped find and fix bugs.

[Talk page](/talks/2027/2027-01-30-mattx-the-openmosix-revival/)

### Testing MattX with ForgeJo and CDViz

**Speaker:** [Kris Buytaert](/contributors/kris_buytaert/) · Testing and Continuous Delivery · Saturday, January 30, 14:00, H.1308 (Rolin)

How a multi-distro, multi-cluster test suite running on ForgeJo took a mostly AI-generated kernel module from failing every test to passing them, and how CDViz fits into the workflow without tying it to one platform.

[Talk page](/talks/2027/2027-01-30-testing-mattx-with-forgejo-and-cdviz/)

### Signing and provenance for every build

**Speaker:** [Evgeniy Patlan](/contributors/evgeniy_patlan/) · Testing and Continuous Delivery · Saturday, January 30, 15:00, H.1308 (Rolin)

Signing, SBOMs and provenance attestations let users check that a package or image really came from the project's build. Evgeniy shows how Percona's release pipelines add them to every RPM, DEB and container image, why the order of the steps matters, what broke along the way, and the commands users can run to verify an artifact.

[Talk page](/talks/2027/2027-01-30-signing-and-provenance-for-every-build/)

## FOSDEM week

Perconians are in Brussels for the whole week, not only for the weekend:

- [FOSDEM PGDay 2027](/events/2027-fosdem-pgday/), January 28–29, Brussels Marriott Hotel Grand Place
- [MySQL Belgian Days 2027](/events/2027-mysql-belgian-days/), January 28–29, ICAB Incubator
- [MariaDB Day Brussels 2027](/events/2027-mariadb-day-brussels/), January 30, Silversquare Delta
- [OSODay](https://osoday.com/), Open Source Observability Day, February 3 in Ghent, organized by Kris Buytaert
