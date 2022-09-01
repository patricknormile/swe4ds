---
title: "Definition of Production Readiness"
date: 2022-04-18T14:34:27-06:00
---

For all projects that include a component that is tracked in the `data-team`
repository, a PR should be reviewed by the appropriate code owner(s) (as defined
by the [CODEOWNERS](https://github.com/parsyl/data-team/blob/dev/CODEOWNERS)
file). If no code owner is assigned, then any individual on the data team should
be able to provide a review. Trivial changes such as fixing a typo or removing unused variables do not need a review and may be merged immediately.

Functional area-specific guidelines are given below:

## Data Science

- [ ] Scope meeting held with internal stakeholders prior to beginning work.
- [ ] Any input datasets should be ingested into prod-bronze prior to model training.
- [ ] Any notebooks or code should be done in a new folder on a new branch of the repo.
- [ ] A master run notebook should be created for any code that is intended to run more than once. The notebook should be fully reproducible, facilitated by any input data being called from prod-bronze and any intermediate data stored in the running user's public dbfs directory.
- [ ] For code that is too computatinally expensive to be run more than once or code that depends on time dependent data, the code should be referenced in the run notebook but not included as active code.
- [ ] Project level README created and monorepo master README updated before the PR is merged.
- [ ] PR is reviewed by at least one relevant data team member before it is merged.
- [ ] Data site documentation page created following the template before a peer review.
- [ ] Dbt documentation is completed for any input tables and output tables created in dbt.
- [ ] Any final output tables created as part of a project are elevated to prod-silver and dbt documentation is completed.
- [ ] Create links to any external presentations in [this](https://drive.google.com/drive/folders/1PuEVs73PR92sYoF8uSPo0ATCPFYIHobk) folder.
- [ ] Technical peer review is held with relevant data team members. All prior steps are evaluated for completeness.


## Analytics

- [ ] Specs and scope meeting held with internal stakeholders prior to beginning
  work.
- [ ] Any dbt work should be done first, on a new branch, and in dev.
- [ ] dbt documentation is completed prior to seeking review.
- [ ] dbt work is reviewed by [Andrew](/people/andrew-meredith), then PR is
  merged and branch deleted.
- [ ] Looker work begins after dbt work is done.
- [ ] After Looker vizzes/dashboards are complete, construct Looker documentation.
- [ ] Review Looker work according to more detailed quality control checks in
  [this Monday board.](https://parsyl.monday.com/boards/1712819685/)
- [ ] Review Looker vizzes/dashboards with internal stakeholders for completeness of content.
- [ ] Make any necessary revisions following internal stakeholder review.
- [ ] Schedule accuracy/technical review with relevant data team
  member--generally [Matt](/people/matt-mollerus) for GH work,
  [Patrick](/people/patrick-normile) for insurance work.

## Engineering

- [ ] For any effort that will take more than ~2 days of effort, a scope
  document is created, and one or more tickets in Jira are created.
- [ ] End user documentation is created and published to this site or a more
  appropriate location to the following standard of quality:
  - [ ] All primary use cases are documented, using visuals where helpful.
  - [ ] A user should be able to complete an identified use case without
    consulting any other materials unless explicitly referenced by the
    documentation.
  - [ ] The technical owner/operator of the project is identified, and it is
    clear how to contact them.
- [ ] Technical documentation is created and published to this site or a
  README/docs file in its repository. It adheres to the following standard of quality:
  - [ ] The architecture of the project is documented, and - except in trivially
    simple cases - one or more diagrams are included.
- [ ] The following project type-specific guidelines are followed
  - Notebook/Notebook workflow
    - [ ] Notebook is added to a PR, and logic is reviewed by an appropriate
      team member.
    - [ ] Notebook is merged to `dev` and subsequently released to `main`.
    - [ ] If the notebook is run as part of a job/workflow, the appropriate
      cluster is used. Job compute should be preferred, and shared clusters
      should be used where possible.
    - [ ] If the notebook should be run periodically, the notebook is scheduled
      to run from the `Production` environment.
  - DBT modeling
    - [ ] PR is opened, reviewed by [Faith](/people/faith-lierheimer), and
      merged to `dev`.
