---
title: "Contributing"
date: 2022-04-18T18:02:34-06:00
---

This document acts as a guide for contributing to the Parsyl Data Team's
[monorepo](https://github.com/parsyl/data-team).

## Getting Access

You will need to be added to Parsyl's GitHub organization as well as the Data
team within this organization. Please contact [Andrew
Meredith](mailto:ameredith@parsyl.com) to get set up.

## Initialization

- Clone the [Data Team repository](https://github.com/parsyl/data-team)
  somewhere on your local machine.
- Open a terminal in the directory where you cloned the repository, and run the
  init script: `./scripts/init`. This script will ensure that your machine is in
  a state where the repository is in a working condition. There may be some
  projects that require additional setup. In this case, the project should
  contain a `README.md` file detailing that project's specific prerequisites.

## Workflow

The following workflow is required for any contributions to this repository,
and there is automation enforcing this workflow:

1. Clone the `https://github.com/parsyl/data-team` repo under your personal
   Databricks repos directory, which is named after your Parsyl email
   address.
2. Check out a new branch that is based on `dev`.
4. When you are satisfied with your work, create a PR from your branch into `dev`.
5. Assign at least 1 reviewer to your PR. It will be eligible to be merged once
   it is approved and any additional PR checks pass. Please follow the
   [DPR](/standards-and-procedures/definition-of-production-readiness)
   applicable to your change to ensure that the code that is merged meets the
   standard for production readiness.

{{< hint type=tip title="Multiple Branches" >}}
Databricks only allows a repo to have a single branch checked out at any given time.
If you plan to have several streams of work running concurrently, you will need to
check out _multiple copies_ of the Data Team repository and name them appropriately.

We recommend having one copy checked out for your typical day-to-day work and an
additional copy for each long-running project that you are working on. When the
project is complete and your work is merged, you can delete the repository.
{{< /hint >}}

Given this process, we assume that under normal circumstances, the `dev` branch
is in a releasable state. In order to create a release from all changes in
`dev`, the `release` script should be run: `./scripts/release
<major|minor|patch>`. This script will bump the version recorded in the
`VERSION` file and create a PR in GitHub with all changes since the last
release.
