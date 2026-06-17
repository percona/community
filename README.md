# Percona Community

<img align="left" width="150" src="assets/superhero.png">

We welcome everyone to Percona community for developing, installing, running, optimizing, and learning everything around open source databases and infrastructure. 

This is a repository for [Community Website](https://percona.community/). It contains information about Percona community events, activities, and ways you could contribute to Percona open source software and participate in the life of the community.

### Website Structure

You can find the following information on the website:

- [Community Blog](https://percona.community/blog/) - a technical blog about open source where everyone can post their content.
- [Community Events](https://percona.community/events/) - information about events for community organized by Percona.
- [The HOSS Talks FOSS Podcast](https://percona.community/podcasts/) - videos of the podcast with technical experts talking about open source technologies.
- [Community Meetups for MySQL, MongoDB, Postgres, and PMM (Percona Monitoring and Management)](https://percona.community/events/percona-meetups/) - videos, transcripts and announcements of live-streamed meetups with experts.
- [Surveys](https://percona.community/contribute/surveys/) - fill some of them in and participate in swag giveaway.
- Information about contributing to Percona open source software if you are fond of it:
	a. [MySQL](https://percona.community/mysql/)
	b. [PostgreSQL](https://percona.community/postgresql/)
	c. [MongoDB](https://percona.community/mongodb/)
	d. [PMM](https://percona.community/projects/pmm/) 
- [Articles](https://percona.community/contribute/articles/) - articles by the community. If you have written an article, add a link to it on this page.
- [Videos](https://percona.community/contribute/videos/) - videos by the community. If you recorded a video or gave a talk at an event, add a link to the video to this page.
- [Developer Artifacts and Useful Repositories](https://percona.community/contribute/dev/).

### Contributing

If you are ready to step in and contribute to Percona software or this website, you can start with checking out the website section dedicated to [contributions](https://percona.community/contribute). You may also find more technical information in our [contribution guidelines](CONTRIBUTING.md).

### How to Post an Article

We would love to see more authors of technical content in our [Community Blog](https://percona.community/blog/). We accept any technical posts about databases and open source technologies. Also, we have no requirements for the uniqueness of the article. If your post is published on another resource, you can duplicate it here and get more attention.

> We understand that the process may be a bit complicated for you. So you can simply send us your post in PDF/Google Doc/Markdown format by email at community-team@percona.com.
> 
Here are the quick steps to publish the post. You can find the detailed description of each step in this [article](https://percona.community/blog/2022/02/10/how-to-publish-blog-post/).

The site runs on Hugo engine. It turns Markdown pages into HTML very quickly and easily. We also use GitHub and GitHub Pages for free website hosting.

- Fork our repository ["percona/community"](https://github.com/percona/community/) and git clone that fork on your computer. If you just want to make a simple contribution, consider performing a [shallow clone](https://www.atlassian.com/git/tutorials/big-repositories) instead of a full local clone of the repo. This notably reduces the size of the local repo. Percona employees with write access can skip the fork and push a branch to `percona/community` directly.
- (Optional) install [Hugo engine](https://gohugo.io/getting-started/installing/)
- Run the Hugo server in the source code folder of the site with the command `hugo server -D --disableFastRender` and open a local copy of the site in your browser at `localhost:1313`. Use `--disableFastRender` so SCSS/CSS changes apply without a full rebuild (this site is large and caches per-page styles).
- Create a separate branch for your changes.
- Add your author card as one file: `content/contributors/<your_name>.md` (lowercase, underscores, e.g. `jane_doe.md`). Run `hugo new contributors/jane_doe.md` to start from the template, or copy an existing card. Set `status: community` and `contributor_status: [community]` — Percona employees use `status: current` and `contributor_status: [staff]`.
- Add your photo as `assets/contributors/<your_name>.jpg` (or `.png`).
- If your post contains images, put them in `assets/blog/<YYYY>/<MM>/` (e.g. `assets/blog/2026/11/`). If there is no directory, create one. Reference them relative to `assets/`: `![Diagram](blog/2026/11/diagram.png)`.
- Add your post in Markdown to `content/blog/<YYYY>/`, named `<YYYY-MM-DD>-<slug>.md` (e.g. `content/blog/2026/2026-11-23-how-to-post.md`). Front matter needs `title`, `date`, `tags`, `authors` (your card name), and a cover in `images`.
- Save the changes in Git and create a commit.
- Push changes to your repository on GitHub.
- Open your repository on GitHub and create a pull request.

We will receive your pull request, check it and merge to our site. The post will be published after that. 

A few things we look for in community posts: write from your own experience (AI help with drafting is fine, but the post should read as yours), keep claims you can back up, and feel free to republish something from your own blog. You keep the copyright; community posts are published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

By publishing your post on our blog, you will become a contributor to the repository and community. We will provide you with a special gift.

### Code of Conduct

By contributing, you become a Percona Community member and agree to our [Code of Conduct](content/contribute/coc.md).

### License

Contributors to the Percona Community Blog retain copyright of their work. By submitting content, authors grant Percona a non-exclusive, worldwide, royalty-free license to publish, distribute, and promote the content as part of the Percona Community platform. Unless otherwise specified, all community blog posts submitted on or after May 22nd 2026, are published under the Creative Commons Attribution 4.0 International (CC BY 4.0) license. Legacy blog posts may be subject to different licensing terms.

## Assistance and Support

If you have any questions, please contact us:
- [GitHub Issues](https://github.com/percona/community/issues)
- [Forum](https://forums.percona.com)
- Email: community-team@percona.com 

By the way, you can even just send us the text of the post and we will publish it ourselves for you!


