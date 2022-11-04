# Databricks notebook source
one_hour = 60 * 60
dbutils.notebook.run("../../other/shipments/non-gh/notebooks/03 End Time Predictions", one_hour, {})
