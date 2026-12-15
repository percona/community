---
title: CfgMgmtCamp 2027 Ghent
description: CfgMgmtCamp 2027 Ghent · 2027-02-01 – 2027-02-03 · Ghent · Evgeniy
  Patlan on native Linux packaging versus CPack and nFPM
layout: single
sync: skip
jira: SPEAK-2925
speakers:
- evgeniy_patlan
date: '2027-02-01'
event_date_end: '2027-02-03'
event_url: https://cfgmgmtcamp.org/ghent2027/
event_location: Ghent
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
- events/2027-cfgmgmtcamp-2027-ghent/card.png
---

**CfgMgmtCamp 2027** runs **February 1–3, 2027**, at the HOGENT Schoonmeersen campus in **Ghent, Belgium**, right after FOSDEM.

- 🔗 **Event page:** [cfgmgmtcamp.org/ghent2027](https://cfgmgmtcamp.org/ghent2027/)
- 📅 **Schedule:** [cfp.cfgmgmtcamp.org/ghent2027/schedule](https://cfp.cfgmgmtcamp.org/ghent2027/schedule/)

CfgMgmtCamp is where people who automate infrastructure meet: configuration management, CI/CD, packaging, and the tooling around them.

## Percona talk

### Mastering Linux Packaging: Native Tools vs. Modern Abstractions

**Speaker:** [Evgeniy Patlan](/contributors/evgeniy_patlan/) · Monday, February 1, 14:50, B.2.015

Packaging looks like the last step of the pipeline until you ship to more than one distribution. Then it's the config file overwritten on upgrade, the service that doesn't come back after `apt upgrade`, and the dependency that resolves on Ubuntu 24.04 but not on RHEL 9.

Evgeniy compares native RPM and Debian packaging with CPack, nFPM, and FPM on the hard parts: upgrades versus purges, user-modified configs, systemd, and sub-packages. He also covers the CI pattern he uses to build, lint, sign, and upgrade-test packages for Percona's database software across RHEL, Debian, Ubuntu, SLES, and Amazon Linux, on four CPU architectures.

[Talk page](/talks/2027/2027-02-01-mastering-linux-packaging-native-tools-vs-modern-abstractions/)

## Same week, same campus

On Wednesday, February 3, the same campus hosts [Open Source Observability Day 2027](/events/2027-open-source-observability-day/), with Peter Zaitsev and Kris Buytaert on the program committee. Earlier in the week: [MySQL Belgian Days](/events/2027-mysql-belgian-days/) and [FOSDEM](/events/2027-fosdem/) in Brussels.
