-- Databricks notebook source
-- Prod schemas
create schema if not exists parsyl.raw_vault;
alter schema parsyl.raw_vault owner to `Data Engineering`;

create schema if not exists parsyl.business_vault;
alter schema parsyl.business_vault owner to `Data Engineering`;

create schema if not exists parsyl.etl;
alter schema parsyl.etl owner to `Data Engineering`;

-- Dev schemas
create schema if not exists parsyl_dev.raw_vault;
alter schema parsyl_dev.raw_vault owner to `Data Engineering`;

create schema if not exists parsyl_dev.business_vault;
alter schema parsyl_dev.business_vault owner to `Data Engineering`;

create schema if not exists parsyl_dev.etl;
alter schema parsyl_dev.etl owner to `Data Engineering`;
