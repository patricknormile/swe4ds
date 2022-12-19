<!---
Provide a short summary in the Title above. Examples of good PR titles:
* "Feature: add so-and-so models"
* "Fix: named columns incorrectly, fixing"
* "Update: adding new fields to table X"
-->

## Description & motivation
<!---
Describe your changes, and why you're making them. One sentence or two is more than sufficient.
-->

## Explore Changes/Additions:
<!---
Populate this section if you are making changes that are modifying an existing explore, explain those here. If you’re making a new explore, just write : “New explore [NAME] created from table [LIST OF TABLES]. 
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
- [ ] I have double-checked that any views are referencing real models in Databricks (i.e.--my table references are not misspelled).
- [ ] I have double-checked that any calculated sql fields in my measure/dimension definitions are following appropriate SQL logic, as this will throw an error in an explore and Validate LookML won’t catch it.
- [ ] If this is a fix to an existing Explore, I have checked for potential breaks in the QA model first. I am also using the In-use dashboards [checklist](https://docs.google.com/document/d/1cCAg0hbt9gK98p_qX4MSVY7nfVvJTmVYWrfZv8VQa_0/edit?usp=sharing) to guide changes and minimize breakage where appropriate.
- [ ] I have turned on suggestions in my model where appropriate.
- [ ] New fields in a view have been added to the correct Explore, and have the correctly formatted labels where appropriate.
- [ ] I have hidden unnecessary fields where appropriate. 



