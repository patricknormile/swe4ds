# dbt

This repository contains the DBT code that Parsyl uses to define its SQL-based data pipelines.

## Running Locally

### Setup

To run locally, we recommend setting up a virtual environment to install the necessary Python
packages. Additionally, you will need a DBT profile configured with Databricks connection
information. We have provided a script at `scripts/init.sh` that will perform the necessary
configuration for you. You will need to [create a personal access token](https://dbc-52ae8aa6-0ea9.cloud.databricks.com/sql/personal_access_tokens)
in Databricks before running this script, as it will prompt you to enter the token.

#### Example

```
$ ./scripts/init.sh
Virtual Environment not found. Creating in /home/andrew/code/parsyl/dbt/dbt-env.
DBT profile not found. Creating at /home/andrew/.dbt/profiles.yml.

In order to create a DBT profile for parsyl, you need to generate a personal access token from: https://dbc-52ae8aa6-0ea9.cloud.databricks.com/sql/personal_access_tokens

Databricks token: SOME_TOKEN

Done.
```

### Running

After the initial setup, you will need to activate your virtual environment in your terminal before
you can use DBT:

```shell
source ./dbt-env/bin/activate
```

After this, you will be able to run `dbt`.
