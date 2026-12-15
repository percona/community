---
title: "Bug wars: Attack of the Coding Agents"
date: "2026-12-15T00:00:00+00:00"
tags: ['PostgreSQL', 'Opensource', 'pg_zsolt']
categories: ['PostgreSQL']
authors:
  - zsolt_parragi
images:
  - blog/2026/12/bug-wars-cover.png
---

In my [previous post]({{< ref "blog/2026/2026-12-03-the-day-postgresql-stood-still.md" >}}) I presented multiple graphs about the sudden changes happening on the mailing lists.
I keep going back and looking at them, and all I can say is:

![I have a bad feeling about this.](blog/2026/12/bug-wars-bad-feeling.png)

![Bug-form reports per month, around 20 to 50 until mid 2026, then rising to 138 in Nov 2026](blog/2026/12/pg-stood-still-bug-form-reports.svg)

Discussion about the problem of bug reports started earlier:
bug tracking was one of the first features we considered adding after Hackorum's initial release.
And that was in early 2026, when the numbers were still quiet.
Nearly a year has passed since then, but the [bug dashboard is now here](https://hackorum.dev/dashboard/bugs), and there's another one for [feature development](https://hackorum.dev/dashboard/features).

![Hackorum feature dashboard: feature areas such as query processing, replication and backup, storage and indexes, each with thread, commit and open bug counts](blog/2026/12/pg-feature-dashboard.png)

# An AI Menace

I already explained the problem in "The day PostgreSQL stood still":

* bug reports skyrocketed
* feature patch submissions significantly increased
* the number of committers didn't magically double overnight

This storm already hit other projects earlier, and took many of them by surprise.
The internet was flooded with blog posts about it, and even the PostgreSQL security team started to notice the problem up close with the vulnpocalypse hitting them.
But many people still looked at coding agents and simply dismissed them:

![The ability to speak does not make you intelligent. -- Qui-Gon Jinn](blog/2026/12/bug-wars-ability-to-speak.png)

The unusual architecture of PostgreSQL and the archaic nature of the mailing list were our shields, but many people, including me, felt a disturbance in the Internet and knew that our defenses were weakening, that we had to prepare and do something.

# It's a trap!

Because, unfortunately, the same things that protected us became our bottlenecks:

* the old, complex nature of PostgreSQL is an ideal hiding place for many bugs humans had no chance to find previously in the impossible spider-web of our features
* the mailing list provided a barrier to entry, but once agents learned to deal with it, it prevented us from organizing our defenses

We can't do much with the first part, at least not in the short term:
PostgreSQL is an old monolith, and fixing/improving things can only go slowly.
That doesn't mean that we can't regroup and approach the problem differently.

I knew people, especially committers, were tired and overwhelmed, and I was already working on a possible solution when the bug tracker discussions resurfaced:
this wasn't a surprise by itself, it comes up from time to time, and this time it was [Robert Haas asking the question again](https://hackorum.dev/topics/260450).

However, this always seemed like a double-bladed lightsaber:
while a bug tracker can give us organization, that also means leaving the mailing list behind, at least to some degree.
Either we completely migrate to a different system, and keep the lists only for historical purposes, or we end up with a mixed environment where some things are discussed on the lists, and some in a different application.

The first would never work, there would be too much opposition for it, and the second also isn't ideal:

![Fragmentation leads to confusion. Confusion leads to mistakes. Mistakes lead to suffering.](blog/2026/12/bug-wars-fragmentation.png)

Can we do something different, that would avoid the above issues?

# Use the List, Luke!

2 years ago, if somebody had asked me to write a custom issue tracker on top of a mailing list, I would have laughed: that, for sure, is a joke.

Around 1 year ago, it was my idea and it didn't seem impossible even with the LLMs back then:
it would have been complex, but doable.
I only started to work on it in the autumn, and with the tools available to us currently, it wasn't as bad as I originally expected it to be.

I originally planned to publish the Hackorum dashboards later, possibly in January, but with the discussion already going, I had to rush a bit and get something out sooner.
I want to make it clear:
Hackorum is only my proposal, not an official community tool, but I think we can try to lead by example.

The core concept is simple, and the PostgreSQL community was already doing something similar with the [Commitfest](https://commitfest.postgresql.org/):
instead of replacing the list, enhance it.

Hackorum already indexed the entire mailing list into a database, all we had to do was add more metadata to it:
categorize threads into bugs, features, refactoring, discussions, documentation improvements, and so on.
Verify all bug reports, write reproducers for them, check which ones are still open.
Triage the open issues by impact (high, medium, low), and also by effect (data corruption, incorrect query results, crashes, errors for things that should work, or simple cosmetic issues).

Also categorize the feature discussions:
what will be a major feature, a highlight of PG20, that we should focus on finishing before the feature freeze so it can help sell the release?
What are the feature threads that received no feedback, so we should point people towards them to reply whether they like the idea or not?

"All we had to do", yes, except the numbers:

* More than 28,000 threads since 2017.
* Nearly 5,000 bugs since 2017 that have no commit message linking to them.
* More than 1,000 bugs since 2023 that are really open, and need triaging.

Keeping all our history instead of starting with a clean slate in a new issue tracker sounds like a good idea, until we realize the volume of the above things.

# The return of the Coding Agent

After my previous posts, I think everyone already knows my answer to that:
LLMs are already here, and even if they make our lives more difficult from one direction, we can also use them to help us.

I think in 2026, the correct answer to the issue tracker question is to write our own, and to slowly process all the data we have, and backfill what we can into our database.
If we do that, we can lean back smiling and stare at the visualizations showing how [logical replication evolved over time](https://hackorum.dev/features/logical-replication), a feat we wouldn't be able to accomplish otherwise.

![Logical replication activity per quarter since 2016, with the most active people and whether they committed, authored, reviewed or discussed](blog/2026/12/pg-logical-replication.png)

Patience you must have:
processing all this data takes time.
That's why above I used 2017 as the baseline for 2 points, but 2023 for the third.
With an infinite budget we could launch a big swarm of agents and just do everything in a few hours, but we are trying to do everything in a smart way, while also verifying the results we get.

The plan is to slowly backfill the entire history, back as far as we realistically can, but the priority is recent years.
Before we can do the mostly for-fun-only old data processing, we have to do everything we can with the modern data, so we can take as much burden off people as we can.

So far, we have processed all threads since 2017, and categorized them:
an agent judged the above "feature, bug or something else" question, and also tried to guess the importance of feature and performance improvement work.

Now a second agent loop is running, verifying all bug reports:
it writes a reproducer for them in the format of the PostgreSQL test suite, so anybody can run it later, and it is even useful as an automated way to periodically check if the bug is still open.
It also uses that to check which supported branches are affected, and looks up the root cause: which commit caused the bug.
It writes metadata that can help us: what kind of bug it is, how severe it is.

All that information can be used by contributors and committers to write and review patches for them, and it is also used by the bug dashboard:
it can be filtered by all of the above and more, and also shows statistics for the active selection.

![Bug dashboard statistics: confirmed bugs from report to commit, open bugs by impact, waiting and fix times, verdicts and effects](blog/2026/12/pg-bug-dashboard.png)

# A New Hope

Coding agents are not perfect, and the processed data definitely contains errors.
It is a starting point, something people can improve:
as with everything else in PostgreSQL, as a community.
LLMs provide an initial state, and now humans, anybody with a Hackorum registration, can edit and improve it.

**I hinted in multiple earlier blog posts that I'd like to get more people involved in the effort (including you!), and this is one of the things I meant.**

If you visit the [triage view for an individual bug report](https://hackorum.dev/topics/260270/triage), you will see something like this:

![Triage page of a confirmed high impact identity column bug, with reproduction results for 15 to master and the Agree and Edit buttons](blog/2026/12/pg-triage.png)

The above report has already been verified by a human, and that's the goal:
guests only see the report, but any logged-in user can see the two buttons, "Agree" and "Edit".

"Agree" means what it says:
you have read what's currently on the page, and you think it is correct, you might even have started a PostgreSQL instance and verified some of it.
It's a simple button click, but with a very important meaning behind it: a human says the information is solid.

And "Edit" is also self-explanatory:
After all, many of the truths we cling to depend greatly on our own point of view.
The issue says it's high, but you disagree and think it's only medium?
Or it belongs to a different category?
Don't hesitate, make those corrections.

The same is true for the categorization, or generally, most things written by agents:
the LLM said it's a new feature, but you think it's a bugfix?
It decided that the precious feature you worked on is a minor thing, not a major selling point for the next release?
Edit it.

And yes, there's no commenting or discussion functionality:
because I think discussions should stay on the list, or, if you don't want to take it there, on Discord.
Existing platforms, not another new way to communicate.

# This is the way

We have only 31 committers.
It would be nice to have more, but that won't happen overnight, and that's not something I, or most readers of this blog post, can change.
But we can make their job easier.

31 people won't be able to review and commit all bug fixes, or think through all the feature proposals.
We can see that the graphs are widening everywhere, and that's something we have to accept for now:
we won't be able to keep up with the volume of bug reports.

We have to stay on target, and to do that, we need the community:
the better quality triage we can provide the committers, the more chance they have to get everything important done, with some time to spare for feature work.

![Help me, PostgreSQL community. You're my only hope.](blog/2026/12/bug-wars-only-hope.png)

A developer you need not be.
Help, you can.

If you have some time to spare and would like to contribute, please do so.
Open the [bug dashboard](https://hackorum.dev/dashboard/bugs), or the [feature dashboard](https://hackorum.dev/dashboard/features), look around, explore the area that interests you, and either just confirm that the LLM was correct, or improve it.

The UI is somewhat crude in many places, and I am actively working on improving everything.

Feedback and ideas are appreciated, and if you encounter a bug or issue, please report it (on [github](https://github.com/hackorum-dev/hackorum/) or on [discord](https://discord.com/channels/1258108670710124574/1471524461374083186)), and I will try to resolve it in a timely manner.

![May the Source be with you.](blog/2026/12/bug-wars-source.png)
