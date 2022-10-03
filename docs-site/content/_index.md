---
title: "Parsyl Data Team"
date: 2022-04-18T14:14:45-06:00
---

This site is a documentation portal for the Parsyl data team. Both team and
technical documentation can be found on this site.

## Useful Links

### Tools

- [Looker](https://parsyl.cloud.looker.com/)
- [Databricks](https://dbc-52ae8aa6-0ea9.cloud.databricks.com/)
- [Data Tools](https://tools.data.parsyl.com/)

### Projects and Documentation

- [Data Team on GitHub](https://github.com/orgs/parsyl/teams/data)
- [DATA Jira Project Board](https://parsyl.atlassian.net/jira/software/projects/DATA/boards/7)
- [DBT Documentation](https://dbt.data.parsyl.com)

### Data Engineering

- [Data Engineering Requests](https://github.com/parsyl/data-eng/issues/new/choose)
- [Project Board](https://github.com/orgs/parsyl/projects/2/views/1)

## Contributing

To edit an existing page, simple click the "Edit Page" button at the top of the
page, and you will be taken to an code editor on GitHub. Once you have made your
changes, please select the option to "Create a new branch for this commit and
start a pull request", and assign at least 1 reviewer. Once your PR is approved,
the documentation will be updated automatically.

### Adding Documentation Pages

To add additional documentation pages, you need to have the repository checked
out locally and
[initialized](/standards-and-procedures/contributing/#initialization).
Additionally, you will need to have the
[Hugo](https://gohugo.io/getting-started/installing/) static site generator
installed.

From the commandline, change into the `docs-site` repository, and use Hugo to
create a new page:

```Shell
hugo new standards-and-procedures/definition-of-production-readiness.md
```

The information structure for pages follows the directory structure of the
content that you create. Thus, the command above will create a file at
`content/standards-and-procedures/definition-of-production-readiness.md` that
defines a page called "Definition of Production Readiness" under a "Standards
and Procedures" heading.

Once you are happy with your new documentation, you can create a new Pull
Request to the `dev` branch and assign at least 1 reviewer. As in the case of
editing an existing page, this documentation will be automatically published
when your pull request is merged.
