// Databricks notebook source
dbutils.notebook.run("../../insurance/lineage/ingest/Ingest Shared Tables", 900, Map("incremental" -> "Yes", "tables" -> "all"))
