---
title: "Looker"
date: 2022-05-16T16:58:11-06:00
---

Parsyl uses Looker as its primary BI/Dashboarding tool. Looker uses a
configuration language called
[LookML](https://docs.looker.com/data-modeling/learning-lookml/what-is-lookml)
to model data, formulate queries, and declare objects like Dashboards. Most
users of Looker need not be aware of LookML, but the data team is responsible
for ensuring that our LookML code presents a pleasant and powerful user
experience for the end users of Looker. The LookML code is jointly maintained by
Data Engineering and Data Analysis at Parsyl.

## Project Structure

Looker is integrated with Git such that it tracks all changes as commits within
our [data-lookml repository](https://github.com/parsyl/data-lookml/). This
repository acts as the source of truth for Looker. However, since the we prefer
to manage our code in a monorepo, we created a synchronization process that uses
GitHub actions to bidirectionally synchronize code in this repository with [a
directory inside our
monorepo](https://github.com/parsyl/data-team/tree/dev/lookml).

### Synchronization

Whenever a change is made to the `main` branch of
[data-lookml](https://github.com/parsyl/data-lookml/), a [Sync
Files](https://github.com/parsyl/data-lookml/blob/main/.github/workflows/sync.yml)
workflow is triggered that checks out the `dev` branch of `data-team` and
updates the `lookml` directory with the latest changes. This can happen when a
user with "deploy" permission in Looker deploys their personal branch to
production or when another user opens a PR from Looker, which is subsequently
merged. GitHub also performs a WebHook request to Looker whenever code is pushed to the `main` branch which causes Looker itself to check out the latest `main` branch to serve production.

On the other side of the sync is the
[data-team](https://github.com/parsyl/data-team/) repository. Whenever a change
is made within the `lookml` directory on the `dev` branch, a similar sync
process occurs whereby this change is committed to the `main` branch of the
`data-lookml` repository.

In order to avoid a circular sync cycle, the synchronization commits contain a special `[NOSYNC]` directive in the commit message, which causes the sync action within the other repository to be skipped.
