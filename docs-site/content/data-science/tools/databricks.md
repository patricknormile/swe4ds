---
title: "Databricks"
date: 2022-04-18T21:52:34-06:00
---

We use Databricks as the central component of our data platform. It is both the
source of truth for our data as well as the service that we use to run most data
science and engineering workloads.

## Conventions

### DBFS

When storing/loading data on DBFS, we tend to use the following naming convention:

```
dbfs:/FileStore/tables/<source>/<project:optional>/<table>
```

- `source`: The owner of this data. This is typically `parsyl`, but it can also
  be the name of a vendor who supplies the data. If this is a vendor, then the
  `project` segment is usually omitted.
- `project`: An identifier for the project that consumes this data.
- `table`: An identifier for this collection of data.

{{< hint info >}}
**Note**\
This naming convention applies only to projects that are shared with others.
During development, feel free to work with data anywhere under your personal
directory at `dbfs:/FileStore/shared_uploads/<email-address>`.
{{< /hint >}}

#### Examples

```
dbfs:/FileStore/tables/parsyl/hf-location/true-locations.csv
```

A CSV table containing true location information for the `hf-location` model that is
developed in-house.

---

```
dbfs:/FileStore/tables/parsyl/device-anomaly-analysis
```

A delta or parquet table containing results of some anomaly detection analysis
that is shared between projects.

---

```
dbfs:/FileStore/tables/carrier/sample_inventory_202204121647.csv
```

A CSV table containing inventory information received from Carrier.
