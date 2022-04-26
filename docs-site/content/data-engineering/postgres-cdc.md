---
title: "Postgres CDC"
date: 2022-04-26T11:29:03-06:00
draft: true
---

This document gives an overview of the Change Data Capture (CDC) agent that runs
the process of migrating data from our Postgres database into the data platform.

This process is currently an agent embedded in the Data Tools server that runs
on an EC2 instance with access to RDS, S3 and Databricks. The instance does not
have the server exposed, so it must be accessed via an SSH tunnel.

The `pgcdc` agent connects to a source Postgres database that is configured for
logical replication, and it creates the necessary database objects to enable
replication (replication slot and publications). It then adds the desired tables
to the appropriate publication - one that replicates `UPDATE` and `DELETE`
statements, and one that replicates only `INSERT` statements for tables without
a primary key or unique index.

It decodes the changes from the Postgres logical replication stream, transforms
them into JSON objects describing the change, and buffers them to local files.
Periodically, these files are uploaded to [an S3
bucket](https://github.com/parsyl/data-eng/blob/main/terraform/pgcdc/main.tf)
that is accessible to Databricks and runs an `INSERT` or `MERGE` statement that
copies the newly-collected batch of data into a _bronze_ Delta table. These
tables all contain two additional columns: `__as_of` and `__until`. `__as_of`
contains the minimum timestamp for which the record should be considered valid,
and `__until` contains the maximum timstamp (exclusive) for which it should be
considered valid. All current rows have `__until IS NULL`. This scheme allows us
to maintain history and query data at any point in history (after we started the
CDC process). DBT maintains [silver
tables](https://github.com/parsyl/data-team/tree/dev/dbt/models/silver/parsyldb)
for each of these history tables that retain only active rows.

---

### Alternatives Considered

#### AWS DMS

[AWS DMS](https://aws.amazon.com/dms/) is and AWS service for migrating data
from sources to sinks on a one-time basis or continually. Our initial tests for
the CDC process used DMS, but there were a number of significant shortcomings:

- Tables without primary keys are not well supported
- Data type support is subpar
- Found a scenario where DMS prevented writes into a table
- Numerous other limitations are [documented](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Source.PostgreSQL.html#CHAP_Source.PostgreSQL.Limitations)

#### Fivetran

Since we already use Fivetran to manage HubSpot synchronization, we considered
it for Postgres as well. However, Fivetran's connector faced some of the same
limitations as AWS DMS, particularly surrounding table without primary keys or
with compound primary keys. Additionally, Fivetran's pricing would not scale
well with our growth and would likely end up costing close to $1,000/mo within
the first year.

#### Debezium

[Debezium](https://debezium.io/) is a complete CDC solution that is widely used
in the Kafka ecosystem. However, it is Kafka-specific, and our current streaming
architecture runs on Kinesis. The TCO of introducing Kafka was deemed to be not
worth the return.

While a [standalone
version](https://debezium.io/documentation/reference/stable/operations/debezium-server.html)
of Debezium exists, it was immature at the time we evaluated it, and it did not
appear to be widely used or supported in the community.
