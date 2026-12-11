---
title: "The idea behind TDE"
date: "2026-05-10T00:00:00+00:00"
tags: ['PostgreSQL', 'Opensource', 'pg_zsolt', 'TDE', 'Security']
categories: ['PostgreSQL']
authors:
  - zsolt_parragi
images:
  - blog/2026/04/oidc-errors.png
---

Transparent data encryption is present in most database servers, and PostgreSQL is a notable exception.
We have our [pg_tde](TODO) extension only works with the Percona Distribution, and other forks have their own solutions, but the upstream community version still doesn't support anything like it.
Recently the discussion about implementing support for it just started again during pgconf.dev, with multiple constructive discussions about it.

But why do we want TDE, what do we want to achieve with it?

### Regulation and/or security?

The push for TDE mainly comes from regulations:
Standards such as PCI DSS dictate specific requirements about how and what data should be encrypted.
Main concerns are usually the financial sector, healthcare, or anything dealing with personal data.

Behind the complex wording in these documents, the goal is simple:
we want to make people gaining unauthorized access to data as difficult as possible.
In an ideal world, everything would be perfectly safe even with one layer of defense.
Maybe not even encryption, just perfectly configured access control.

In the real world however, things are not as simple:
bugs, mistakes, social engineering happen.
The way we can deal with this is by using layered defenses.

### Is there even a spot for TDE?

The above is always a long discussion item, and major counterargument againts TDE:
do we neally need it?

When we think about where and how can we encrypt, there are usually 3 choices:

* Complete file system/disk encryption, such as LUKS or Bitlocker
* Complete database-file encryption, what is usually called TDE
* Application level encryption, where applications write encrypted data directly into the database

These do not exclude each other, and in fact can work together.
But TDE is in a tricky spot from both directions:
it adds relatively little over file system encryption, without the additional benefits of application level encryption.

So is there any advantage of it, otherwise the policy requirement?
Is there any reason to use it, outside being a checkbox item?

And we can answer this question with a very similar answer:
TDE is in a tircky spot between the two other alternatives.

#### vs application level encryption

In an ideal world, application level encryption is the clear winner, nobody questions that.
The problem is, it is **application level**.
If you have 10 different applications, you have to do it ten times, always investing time and resources into it.
If you discover a bug, it's in the application, and your responsibility.
If you have 10 applications, it's your responsibility to discover if the bug is present in the other applications or not.

And all that above ignores the part that application level encryption isn't easy:
it's all nice when you already know which database row you want to retrieve, and all you have to do is decrypt it.

But what if you have to find that row?
Encryption, by definition encrypts, obfuscates your data.
Encrypted data gets ordered differently, and you can't simple search in it -- or at least, not with most encryption algorithms, that's kind of the point: you shouldn't be able to figure things out about the data without first decrypting it.

So in practice you end up either encrypting only parts of the data -- the important part --, or building some kind of index that reveals part of the structure without decrypting records.

And if we go back a bit to the regulation part, it's much more difficult to explain "our application uses a custom built application level encryption schema" than "we are just using what ships with postgres" during an audit.

Compared this, TDE is easy and convinient:
database connections use TLS anyway, data is protected in transit, even if its unencrypted.
The main additional attack vector with it is database users:
with application level encryption, even if somebody gains access to a database user, the data remains unreadable.
It's there, but it doesn't mean anything without an encryption key.

With TDE, if you get access to a database user, you can see the data.
Assuming that it is an user who is allowed to access those tables, and read the data in them.
But other than the permission system, there's no additional protection there.

#### vs file system encryption

This is the main conter-question when people compare it against file system encryption:
that a logged in user can see the data anyway.

But in reality, the two users are different:

* With file system level encryption, any user able to log in to the server can access the data, who has credentials to read the database files.
* With TDE, any user who is able to log in to the database server can access the data, who has credential to read the specific table rows.

That distinction is important:
TDE protects when the database server isn't even running.
If somebody gets access to the files, or a backup, it doesn't matter.
Filesystem encryption only protects if somebody gets access to the actual disk -- physically or the data from it without mounting it, doesn't matter.
When it is mounted and part of the running system, it doesn't offer any protection.


