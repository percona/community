---
title: "The day PostgreSQL stood still"
date: "2026-12-03T00:00:00+00:00"
tags: ['PostgreSQL', 'Opensource', 'pg_zsolt']
categories: ['PostgreSQL']
authors:
  - zsolt_parragi
images:
  - blog/2026/12/pg-stood-still-cover.png
excerpt: "I love statistics, and I didn't stop at the 19 release numbers: I continued looking, and this time, I'd like to talk about feature development. Or more precisely, the lack of it."
---

I love statistics, and I didn't stop at the [19 release numbers]({{< ref "blog/2026/2026-11-24-the-numbers-of-postgres-19.md" >}}):
I continued looking, and this time, I'd like to talk about feature development.
Or more precisely, the lack of it.

![Committer messages per month by thread type, Jul 2023 to Nov 2026: feature threads shrink and fix threads take over after Jul 2026](blog/2026/12/pg-stood-still-committer-messages.svg)

The 20 release has disturbingly few features so far.
We could say that's normal, what do I expect, it's only 2 weeks after the 19 GA.

Except that doesn't change the fact that 20 will (hopefully) be released in September, like a normal release.
Or that the cycle, as usual, started the moment 19 branched off, in June.
Or that if we look at the graph above, the start of the PG18 cycle doesn't stand out:
feature development continued like normal during the stabilization phase of 17.

The graph shows the distribution of messages from committers in the past few years:
how many messages they sent about fixing bugs, working on new features or refactoring things.

In July 2023, and for most of the time, around a third of the messages went to bugfixes.
Things started to change in May 2026, and then continued to worsen up to this day, everything quickly turned orange/red.
May itself is an outlier, but that's always a slow month:
it's still the feature freeze period, before master opens for new features again, pgconf.dev where most of the committers travel, and this year we also had the first vulnpocalypse minor releases.

Since July, 63% of the committer messages went to threads about bugs, and as we will see from some other metrics later, there's no end in sight, things might still get worse.

# Where does this data come from?

The mailing lists are stable and simple.
However, they lack features of modern issue trackers, such as classifying whether something is a bug or not.

I already used LLMs extensively for analyzing patches and matching commits for the previous statistics, and these numbers are based on similar ideas:
[hackorum](https://hackorum.dev) now automatically classifies threads based on their content.
Bugs, features, refactoring, enhancements and performance improvements all get tags, and users can search for them using the sidebar.
Features and performance improvements are also classified into three categories: minor, moderate and major, to get an idea of how impactful they will be.

This is all done by LLMs, but if people discover issues, human editing is possible.
For now by messaging the administrators, but later we plan to turn this into a wiki-like community feature.

The graph at the beginning uses this data, and most of the graphs later are also based on it.

# The backport problem from a different angle

In the 19 release statistics, I already mentioned that the number of backports nearly doubled.
That, by itself, sounds bad:
as [Christophe Pettus pointed out](https://lnkd.in/p/evj-j_Km), it means that the code changes on stable branches significantly increased.

He concluded that the amount of changes doubled, which is a reasonable conclusion from my blog post.
However, there's a slight issue:
I only gave a single number for the entire release cycle, and the first graph already suggests that things are actively getting worse, it wasn't the same during the entire year.

So instead of looking at where committers send their messages, let's look at what they actually commit:

![Commits to master per month by backpatch scope, Jul 2023 to Nov 2026: backpatched commits grow from Jul 2026, master-only commits drop below 100 by Oct](blog/2026/12/pg-stood-still-backpatch-scope.svg)

Things were mostly normal until summer, even June doesn't look that bad.
We can see two spikes, but those are mostly feature spikes, and that's a yearly pattern:
the rush before the feature freeze.
It's somewhat higher this year than in previous years, I already covered that in [The numbers of PG19]({{< ref "blog/2026/2026-11-24-the-numbers-of-postgres-19.md" >}}).

The slight issue is that the near-doubling of backpatches all happened in the last 5-6 months.
It's difficult to establish a proper number, because as we can see on the right side of this graph, it is getting worse every month.
In October and November, we had less than 100 commits per month that didn't get backported, and most of the backported ones went back to 18 and earlier, not only to 19.

This year, minor release months are outliers, we can see it in both August and November: the additional load of CVEs distorts the normal ratio, so December might be somewhat better, we'll have to see.
On the other hand, while September was significantly better than August, October already had more backpatches to older branches than the previous minor release month...

Let's look at October instead of November:
only 28% of the commits were new development, 72% of them were bugfixes.
The previous, normal rate was nearly the opposite: around 20-30% backpatched, 70-80% new development.
If this rate continues, and PG20 has the same number of commits as 19, we'll end up with 1000 new commits, some of them new features, and 2700 backported bugfixes.

## "If this rate continues"

Except that we have to notice one more thing:
the overall height of the columns on the right.
The September-November range appears multiple times on the above graph, for several major releases.

We went from an average of 188, then 215 commits per month during September-November, to 230 and now to 315.
I don't want to extrapolate from the 19 cycle, because that wasn't 'stable' compared to previous releases either.
So let's base this on the 18 cycle, where the average was 215:
we have 46% more commits this autumn compared to that, and if we keep this up, it will result in around 4100 commits (PG18 had 2818): 1150 new development and 2950 backports.

And I will repeat this, to make sure it doesn't get lost:
PG18 had 2818 commits, overall. 559 of those were backports.
This estimate suggests that PG20 might have 2950 **backports**.
That would mean we make more changes to stable back branches in this period, than how many changes we made in the 18 releasy cycle overall for the new major release.

I really hope things change, but let me also show how many reports were sent using the online bug reporting form:

![Bug-form reports per month, around 20 to 50 until mid 2026, then rising to 138 in Nov 2026](blog/2026/12/pg-stood-still-bug-form-reports.svg)

Does that look like it's stopping?

# How much do we talk about features?

Bugs, bugs, everywhere.
So far I only showed statistics about where the messages from committers go.
The overall ratio, including everyone, is somewhat better, but paints a similar picture: everybody focuses more on bugs.

And that's where, unfortunately, it gets even worse:
because if we spend so much effort on bugfixing, then we behave like smart people, and focus our remaining time on getting a few features right, right?

![Feature threads under discussion per month and for Jul to Nov of each cycle: 420, 452, 516 and 591 threads, with the share getting a committer message dropping from 77% to 38%](blog/2026/12/pg-stood-still-feature-threads.svg)

In the past weeks, I've had a similar discussion with multiple people:
that in other projects, everyone wants to submit vibe-coded features, but for PostgreSQL, it seems like everyone wants to report and fix bugs.
That there are some vibe-coded patches, but we can attribute those mostly to a few people, and the overall picture isn't that bad.

I still somewhat agree with that statement:
the quality of the average patch submission isn't that much worse than in previous years.
However, the numbers show that the volume increased a lot, and we didn't really notice it before:
that either means that most people are using LLMs responsibly, or that agents generally got better.

First, the total numbers increased:
in the earlier cycles, people discussed about 400-ish features between July and November, during 19 it went up to 516, and now we have 591 for 20.
That's 40% more than in 17, and this is already alarming if we remember how the committer message numbers changed.

Committers sent messages to fewer threads overall, so the engagement ratio went down from 77% to 38%.
And the graph only shows how many threads they sent messages to, it leaves out the "minor detail" that in earlier years, they also sent many more emails to the threads where they got involved.

![Committer messages per discussed feature thread, Jul to Nov: major threads 11.9, 11.0, 17.5 then 3.4 in PG20, moderate and minor also down to 1.4 and 1.6](blog/2026/12/pg-stood-still-committer-msgs-per-thread.svg)

In every earlier cycle, they sent on average more than 11 messages to every major feature thread.
This year, that number is 3.
This is an average over all threads, including those they didn't post to, so it combines two facts, but even the threads where committers got involved received far fewer messages than before.

And if we go back to the previous graph, I'd like to point out one more minor detail:
all the growth in the number of feature threads is in the major and moderate features.
Which is not that surprising, it is easier to 'dream big' with coding agents, it just makes the overall picture even worse.

# The recipe for burnout

I could close this post with the usual conclusion you can read in many other blogs:
PostgreSQL 20 will be a bugfix release, and now we can see it in the numbers too.

I could also repeat the warning Christophe Pettus already shared for people running older stable versions:

![Brace yourselves, backpatches are coming: a grim elephant lord in a snowy fur cloak with a sword over his shoulder, in a castle courtyard under elephant banners](blog/2026/12/pg-stood-still-brace-yourselves-v2.png)

Both of the above are true, however, I also want to mention a third point, or rather repeat it from my previous post:
PostgreSQL will have to adapt.

The commit workload increased by 46% compared to the same months of the 18 cycle.
The real workload is more than that, since somebody has to read those bug reports, and deal with the generally increased traffic on the mailing lists.
Committers spend most of it working on bugfixes, quite often only merging bugfixes:
in PG20 so far, the share of commits where the committer commits somebody else's code is approaching 50%, from the 33%-ish ratio of 18 and earlier.
It's at 48% at the time of writing this blog post, and slowly rising.

That's a really easy way to burn out:
it's a completely different job from what it used to be.

# I'm trying to adapt and stay positive

Initially, during summer, I was excitedly waiting for the release of 19:
I had many feature ideas in mind, and I was hoping to see people focus more on them once the release was finally over.
Then the delays happened, and now, even weeks after it, there's no end in sight.

Anthropic just released Claude Mythos to the general public, which will most likely make the next months worse, not better, with even more bug reports.

If the flood is ~~imminent~~ already here, you don't pour more water into it, but work on flood and damage control.

These blog posts aim to be part of that:
informing the wider audience about the problems we have to expect, and also other PostgreSQL developers, since not everyone likes to spend their time working on statistics.
Having a feeling about things going sideways isn't the same as having solid numbers about the issue, and solid information is a must if we want to make good plans.

And in the past months, I shifted from feature work to working on bugs and building infrastructure:
the statistics generated by hackorum are only a byproduct of that, not the main feature.

In my next blog post, we'll explore the bug numbers in more detail, and I'll show how some of those features could help you, or somebody you know, get involved in making PostgreSQL better.

![Share of messages per month by thread kind: bug threads go from 20-40% of all messages to over 60% by Nov 2026](blog/2026/12/pg-stood-still-messages-by-kind.svg)
