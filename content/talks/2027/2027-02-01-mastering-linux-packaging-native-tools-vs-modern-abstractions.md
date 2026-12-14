---
id: SPEAK-3490
jira: SPEAK-3490
title: 'Mastering Linux Packaging: Native Tools vs. Modern Abstractions'
layout: single
speakers:
- evgeniy_patlan
talk_url: https://cfp.cfgmgmtcamp.org/ghent2027/talk/QWM3SW/
presentation_date: '2027-02-01'
presentation_date_end: ''
presentation_time: '14:50'
room: B.2.015
talk_year: '2027'
event: CfgMgmtCamp 2027 Ghent
event_jira: SPEAK-2925
event_status: Accepted
event_date_start: '2027-02-01'
event_date_end: '2027-02-03'
event_url: https://cfgmgmtcamp.org/ghent2027/
event_location: Ghent
talk_tags: []
slides: ''
video: ''
images:
- talks/2027/2027-02-01-mastering-linux-packaging-native-tools-vs-modern-abstractions.png
---
Most teams treat packaging as the last step of the pipeline: build the binary, wrap it, publish it. That works fine until you support more than one distribution, and then packaging quietly becomes the thing that breaks your releases at 2 a.m., a config file overwritten on upgrade, a service that doesn't come back after apt upgrade, a dependency that resolves on Ubuntu 24.04 and not on RHEL 9.

This talk compares the two ways to solve that problem. On one side, native tooling: RPM spec files and Debian debian/ directories, with everything the distributions have spent thirty years building into them. On the other, the abstractions we reach for to move faster - CPack, nFPM, FPM, which promise one config file and every format out the other end.

We'll go through what each approach actually does with the hard parts: install versus upgrade versus purge, preserving user-modified configs, systemd integration, sub-packages, dependency detection. Then we'll look at how this plays out in a real pipeline, build matrices across distros and architectures, linting, signing, repository publishing, and the upgrade-path test almost nobody runs but everybody needs.

The conclusion isn't "always go native." It's a hybrid model that uses abstractions where they're cheap and correct, and native packaging where correctness is non-negotiable. Examples come from maintaining packaging for enterprise database software across RHEL, Debian, Ubuntu, SLES and Amazon Linux on x86_64, aarch64, s390x and ppc64le.

Key takeaways

A decision framework for choosing packaging tooling based on project complexity, not habit

The specific capabilities you lose when you move from native packaging to CPack or nFPM, and when that trade is worth making

A CI/CD pipeline pattern for multi-distro, multi-arch package builds: lint, build, install-test, sign, publish

How to test upgrade paths and clean installs in containers so packaging regressions fail in CI, not on a customer's server