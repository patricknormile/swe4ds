import sys


def query(conn, sql):
    with conn.cursor() as cursor:
        cursor.execute(sql)
        return cursor.fetchall()


def list_tables(conn, database):
    table_names = []
    with conn.cursor() as cursor:
        cursor.execute(f"SHOW TABLES IN {database}")
        result = cursor.fetchall()

        for row in result:
            name = row[1]
            is_temp = row[2]
            if not is_temp:
                table_names.append(name)
    return table_names


def describe_table(conn, database, table):
    print(f"Getting info for {database}.{table}", file=sys.stderr)
    info = {
        'name': table,
        'columns': [],
    }

    with conn.cursor() as cursor:
        cursor.execute(f"DESCRIBE TABLE EXTENDED {database}.{table}")
        result = cursor.fetchall()

        state = 'reading_columns'
        for row in result:
            if row[0] == "":
                continue
            elif row[0] == "# Detailed Table Information":
                state = 'reading_details'
                continue
            elif row[0] == "# Partitioning":
                state = 'reading_partitioning'
                continue

            if state == 'reading_columns':
                col = {
                    'name': row[0],
                    'data_type': row[1],
                }
                parse_column_comment(row[2], col)
                info["columns"].append(col)

            elif state == 'reading_details':
                key = row[0]
                val = row[1]
                if key == "Comment":
                    info["description"] = val
                elif key == "Table Properties":
                    parse_properties(val, info)

    return info


def create_view(conn, schema, view_name, query, tblproperties={}):
    properties_clause = ""
    if tblproperties:
        # TODO: handle non-string properties.
        proplist = ",".join(f"'{k}'='{v}'" for (k, v) in tblproperties.items())
        properties_clause = f'TBLPROPERTIES ({proplist})'

    with conn.cursor() as cursor:
        cursor.execute(
            f"CREATE VIEW `{schema}`.`{view_name}` {properties_clause} AS {query}")


def parse_column_comment(comment, out):
    # TODO: Parse details from comment and add fields to `out`.
    # See NOTE: [additional metadata].
    return


def parse_properties(properties, out):
    # TODO: Parse properties and add fields to `out``.
    # See NOTE: [additional metadata].
    return
