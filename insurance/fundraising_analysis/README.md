---
title: "Investor Slides - Data Driven Advantage in Insurance"
date: 2023-02-03T12:54:00-00:00
---

Create slides for co-founders to use in investor pitch decks displaying how having better data leads to better investments.

## Contributors

Stakeholders: Ben Hubbard, Alex Haar

Data Scientist: Patrick Normile

## Project Scope

Create simulation tools for two purposes:
  - Create value proposition slides for co-founders to use in pitch decks (fundraising simulation)
  - Show ELT how using data can lead to a higher win rate and quantify roughly how much (value of data in underwriting)[1](./value-of-data-in-underwriting.py),[2](./value-of-data-in-underwriting-utils.py)

## Input Data

Key input data is the ARM tree fruit model predictions. Additionally, the distribution of fruits grown worldwide is used based on <a href="https://www.fao.org/faostat/en/#data/QCL">this</a>

## Model
###For the fundraising slide simulation:
A Monte-Carlo simulation where a potential customer has a choice between Parsyl and the market price. The customer will choose 
Parsyl if the rate is sufficiently lower than the market. There are three simulations:
  1. Market uses same rate for all fruits & Parsyl uses internal data
  2. Market has some indication of correct direction of price movement and offers a price in the right direction some random amount, Parsyl does the same as in (1)
  3. Parsyl undercuts Market some amount if they feel it is safe

First iteration assumes a 60% loss ratio, but later the model adjusts to different loss ratios to show how we can more strategically trade off between market share and loss ratio.

###For the underwriting exercise
Parsyl is assumed to be a normal market competitor and wins 10% of the cases they quote. With data, they suddenly get an edge into what the right price should be for various commodities. They begin to offer better prices for under-priced products, and win those x% of the time. The simulation then tracks how many additional cases Parsyl wins if this is the case.

## Outputs

Plots

## Code

[This Repo](./)

## Implementation

Not implemented by DS (Designers to make a appropriate graph for investor pitch decks)

## Miscellaneous

N/A
