<!---
Provide a short summary in the Title above. Examples of good PR titles:
* "Feature: add so-and-so models"
* "Fix: deduplicate such-and-such"
* "Update: Tuning data pipeline xyz"
-->

## Description & motivation
<!---
Describe your changes, and why you're making them. Is this linked to an open
issue, a Jira card, or another pull request? Link it here.
-->

## To-do after merge
<!---
(Optional -- remove this section if not needed)
Include any notes about things that need to happen after this PR is merged, e.g.:
- [ ] Adding any new columns to Looker
- [ ] Modifying column names in Looker (avoid this at all costs! but if you must--keep track of it here)
- [ ] Summary of viz work to be completed-this doesn't need to be a novel, but make the connection between dbt and Looker work where relevant.
- [ ] Dropping old versions of tables in databricks
-->

## Screenshots:
<!---
Include a screenshot of the relevant section of the updated DAG. You can access
your version of the DAG by running `dbt docs generate && dbt docs serve`.
-->

## Validation of models:
<!---
Include any output that confirms that the models do what is expected. This might
be a link to an in-development dashboard in Looker, a note that marks that models 
have been checked against the web app where relevant, or a note that dbt test has passed, or that 
any dbt models that need to match databricks output do indeed match. 
-->

## Changes to existing models:
<!---
Include this section if you are changing any existing models. Link any related
pull requests on your BI tool, or instructions for merge (e.g. whether old
models should be dropped after merge, or whether a full-refresh run is required)
-->

## Checklist:
<!---
This checklist is mostly useful as a reminder of small things that can easily be
forgotten – it is meant as a helpful tool rather than hoops to jump through.
Put an `x` in all the items that apply, make notes next to any that haven't been
addressed, and remove any items that are not relevant to this PR.
-->
- [ ] My pull request represents one logical piece of work.
- [ ] My commits are related to the pull request and look clean.
- [ ] I have materialized my models appropriately.
- [ ] I have added appropriate tests and documentation to any new models.
- [ ] Where available, I have validated model output against the web app.
- [ ] Each model I have made or modified has a corresponding .yml file with complete documentation--only one model per .yml!
- [ ] I have placed new models in the appropriate folders.
- [ ] For incremental models, I have performed dbt run twice and confirmed that it passes both times. 
- [ ] I have linked this PR to the appropriate Jira ticket in additino to linking the Jira ticket in this PR. 
