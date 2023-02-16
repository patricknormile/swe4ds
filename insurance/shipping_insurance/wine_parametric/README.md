---
title: "Wine Parametric Pricing"
date: 2023-02-03T12:21:02-06:00
---

Munich RE is considering using Parsyl to offer a parametric insurance for wine growers/shippers. The policy will be based on research linked below. 

### As of now - 
We are wating to hear back from Munich on why the TTE formula I made does not match the paper, as well as seeing if they will share additional data. 

## Contributors

Stakeholders: Mike Linton, Gavin Spencer, Mike Cantrell

Data Scientist: Patrick Normile


## Project Scope

Munich RE launched a parametric wine policy for parital claims. 

<a href="https://drive.google.com/drive/folders/1HE4gjT19bUgdl9TG3vXh2cxSXBo6oYM0">Drive Folder</a>

<a href="https://www.sciencedirect.com/science/article/pii/S2214289421000740?via%3Dihub">Whitepaper</a>

## Input Data

TBD

## Model

### Models from Jung et all
The key model (from Parsyl's perspective) is the relation between temperature-time equivalence and quality. To achieve this,
the authors used PCA to correlate the 16 sommelier scores and used linear regression on temperature-time equivalence. 
They found an increase in temperature-time equivalence (more time/higher temperature) corresponded to an increase
in the score's PCA1 vector (ostensibly higher deviation from control).

## Outputs

TBD

## Code

[This repo](./)

## Implementation

TBD, need to hear back from Munich RE. Requesting additional data and clarity. 

## Miscellaneous

### Sources

<a href="https://www.sciencedirect.com/science/article/pii/S2214289421000740?via%3Dihub">
Jung, R., Kumar, K., Patz, C., Rauhut, D., Tarasov, A., & Schüßler, C. (2021). Influence of transport temperature profiles on wine quality. Food Packaging and Shelf Life, 29, 100706. https://doi.org/10.1016/j.fpsl.2021.100706
</a>
