#!/usr/bin/env python3

#
# Query Databricks
#
# This scripe executes the SQL query passed on stdin against
# Databricks, connecting using the "parsyl" DBT profile's credentials.
#

import sys
from databricks import sql
from lib.profiles import get_connection_details
from lib.db import query

# TODO: Allow to be changed via flag.
profile_name = "parsyl"
target_name = "dev"

input = ""
for line in sys.stdin:
    input += line

conn = sql.connect(**get_connection_details(profile_name, target_name))

rows = query(conn, input)
# TODO: User better escaping and quoting.
for row in rows:
    print(",".join(['"' + str(col) + '"' for col in row]))
