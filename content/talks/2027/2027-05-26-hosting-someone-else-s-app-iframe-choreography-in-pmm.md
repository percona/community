---
id: SPEAK-3681
jira: SPEAK-3681
sync: skip
title: 'Hosting Someone Else''s App: Iframe Choreography in PMM'
layout: single
speakers:
- fabio_da_silva
talk_url: https://devdayseurope.eu/
presentation_date: '2027-05-26'
presentation_date_end: ''
presentation_time: ''
room: ''
talk_year: '2027'
event: DevDays Europe 2027
event_jira: SPEAK-3497
event_status: Accepted
event_date_start: '2027-05-25'
event_date_end: '2027-05-28'
event_url: https://devdayseurope.eu/
event_location: Riga
talk_tags:
- PMM
- Grafana
- Frontend
slides: ''
video: ''
images:
- talks/2027/2027-05-26-hosting-someone-else-s-app-iframe-choreography-in-pmm.png
---
Percona Monitoring and Management (PMM) runs Grafana in an iframe. PMM handles routing, navigation, and authentication, while Grafana runs as a separate app. When someone opens a dashboard, they should still feel like they’re using PMM. The theme should match, navigation should work as expected, and they should stay signed in.

I’ll show how we built the integration. Our CrossFrameMessenger wraps postMessage so the two apps can make typed, promise-based calls across the iframe boundary. I’ll cover how we handle timeouts, when we add and remove listeners, and how PMM knows when Grafana has finished loading and the iframe is ready to show.

If you’re embedding a third-party tool, a legacy app, or another team’s frontend, you’ll come away with a way to decide what the host should own, what the embedded app needs to tell it, and when to show the iframe.