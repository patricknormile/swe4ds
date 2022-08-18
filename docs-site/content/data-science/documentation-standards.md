---
title: "Documentation Standards"
date: 2022-08-16T09:49:26-06:00
---
See also [Definition of Production Readiness](/standards-and-procedures/definition-of-production-readiness) for when these documentation steps should be completed over the course of a project.

## Data Team [Github](https://github.com/parsyl/data-team)
- Standardized folder structure. Organized by business area / application then by project.
- Top-level README with basic explanation of folder structure. What each folder contains.
	- Top-level README must be updated with new project info when branch is merged into dev.
- Project-level READMEs within each project folder. 
	- In general, focused on high level description and technical details relevant to running / maintaining the project.
	- Gives information about any subfolders and outlines individual files.
	- Includes high-level description of the project and its results (2-3 sentences).
	 - Description of and how to find any outputs of the project.
	- Link to the data team documentation site project page.
	- README required when a branch is merged into dev.
- Example structure: 
```
     |- README.md (folder-level readme)
     |- Insurance
	|- project 1
	|   |- README.md (project level readme)
	|   |- subfolder1
	|   |  |-code.py
	|   |- subfolder 2
	|   |  |-code2.py
	|- project 2
	|   |- README.md (project level readme)
	|   |- code3.py
```		

## Data Team Documentation Site 
- Master location for project documentation.
- One page per project, organized by business area / application.
- Contains links to the github project subfolder, google drive documents.
- [Template](/data-science/project-template)
- Does not need to contain repeat information if it is already addressed in the linked documentation. Template sections can be addressed via links.
- Project page is reviewed as part of final peer review.

## Data Lakehouse
[Documentation page](https://dbt.data.parsyl.com/#!/overview)

- Any tables created related to a project should be referenced in the data team documentation project page.
- At final peer review, all tables that are deliverables or necessary for continued project operation must be elevated to prod_silver and their metadata documentation must be filled out on the dbt documentation website.

## Data Team Google [Drive](https://drive.google.com/drive/u/0/folders/0AOu57tXkG_reUk9PVA)
- Any documentation or presentations saved here should be linked in the data team documentation project page.






