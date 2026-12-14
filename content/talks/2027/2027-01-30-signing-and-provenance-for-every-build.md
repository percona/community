---
id: SPEAK-3491
jira: SPEAK-3491
title: Signing and provenance for every build
layout: single
speakers:
- evgeniy_patlan
talk_url: https://fosdem.org/2027/schedule/event/fosdem-2027-12633-signing-and-provenance-for-every-build/
presentation_date: '2027-01-30'
presentation_date_end: ''
presentation_time: '15:00'
room: H.1308 (Rolin)
talk_year: '2027'
event: FOSDEM 2027
event_jira: SPEAK-2961
event_status: Accepted
event_date_start: '2027-01-30'
event_date_end: '2027-01-31'
event_url: https://fosdem.org/2027/
event_location: Brussels
talk_tags:
- free-software
- open-source
slides: ''
video: ''
images:
- talks/2027/2027-01-30-signing-and-provenance-for-every-build.png
---
Users who install a database package or pull a container image trust that it came from the project's own build, unchanged. Signing, SBOMs and provenance attestations turn that trust into something users can check. Adding them to an existing release pipeline sounds simple and usually is not.

This talk shows how Percona's release pipelines add verification data to every build. It covers signing RPM and DEB packages and container images, generating SBOMs as part of the build, producing provenance attestations that record how and where each artifact was built, and publishing all of it next to the artifacts so users can find it. It shows the order of the steps in the pipeline and why the order matters: an SBOM generated before the final image is built describes the wrong thing.

It also covers what broke while adding these steps, such as attestation errors in multi-arch builds, and how they were fixed. The talk ends with the commands users can run to verify an artifact, and a short checklist for adding the same steps to other pipelines.