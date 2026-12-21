---
title: ValkeyConf 2026
description: 'Kyle Davis, Edith Puclla, and Hieu Nguyen spoke at ValkeyConf on October 5 in Prague. Recordings cover cluster-mode client traps and Valkey memory encodings.'
layout: single
sync: skip
jira: SPEAK-1222
speakers:
- kyle_davis
- edith_puclla
- hieu_nguyen
date: '2026-10-05'
event_date_end: '2026-10-05'
EventDate: October 5, 2026
EventLocation: Prague, Czechia
event_url: https://events.linuxfoundation.org/valkeyconf/
event_location: Prague
tags: ["Event", "Valkey", "Open-Source", "speaking"]
events_year: ["2026"]
events_tag: ["In-Person", "Valkey"]
events_category: ["Speaking"]
images:
- events/2026-valkeyconf/card.png
---

**ValkeyConf 2026** took place on **October 5** at the **Prague Congress Centre**. It is a one-day Linux Foundation event for people running Valkey in production and for those evaluating it.

- 📅 **October 5, 2026**
- 📍 **Prague Congress Centre, Prague**
- 🔗 **Event page:** [events.linuxfoundation.org/valkeyconf](https://events.linuxfoundation.org/valkeyconf/)

## Percona talks

### Sponsored: A Single Choice and Now You Can't Scale

**Speaker:** [Kyle Davis](/contributors/kyle_davis/) · October 5, 14:15, Chamber Hall

Building against a standalone Valkey server makes multi-key commands such as MGET look fine until the keys land in different hash slots. Kyle showed a proxy that still looks like one server to the application and talks to a sharded cluster behind it. The proxy has been accepted into the Valkey project.

[Talk page](/talks/2026/2026-10-05-sponsored-a-single-choice-and-now-you-can-t-scale/) · [Recording](https://www.youtube.com/watch?v=D71Pcpk4Al8)

### Where Did All My Memory Go? Tuning Valkey Memory Usage at Scale

**Speakers:** [Edith Puclla](/contributors/edith_puclla/) and [Hieu Nguyen](/contributors/hieu_nguyen/) · October 5, 12:10, Chamber Hall

One extra character can push a hash field past the listpack limit and switch the key to a hashtable. Edith and Hieu walked through that threshold and an open source analyzer that reports encodings and field lengths before you change `hash-max-listpack-value`.

[Talk page](/talks/2026/2026-10-05-where-did-all-my-memory-go-tuning-valkey-memory-usage-at-scale/) · [Recording](https://www.youtube.com/watch?v=3l_9XHq3Esw)
