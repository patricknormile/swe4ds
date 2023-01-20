import requests

how_many=500

res = requests.get(f'https://dbc-52ae8aa6-0ea9.cloud.databricks.com/api/2.0/preview/sql/queries?page_size={how_many}')
data = res.json()

def update_query(query):
    id = query['id']
    options = query['options']
    if 'catalog' in options and options['catalog'] == "parsyl":
        print("Already using UC")
        return

    original_owner = None
    if 'email' in query['user'] and query['user']['email'] != 'ameredith@parsyl.com':
        print(f"Granting admin access to query {id}")
        original_owner = query['user']['email']
        r = requests.post(f'https://dbc-52ae8aa6-0ea9.cloud.databricks.com/api/2.0/preview/sql/permissions/query/{id}/transfer', json={
            'new_owner': 'ameredith@parsyl.com'
        })
        if r.status_code == 200:
            print("\tOK")
        else:
            print(f"\tERROR: {r.json()}")


    options['catalog'] = "parsyl"
    new_query = {
        'data_source_id': query['data_source_id'],
        'description': query['description'],
        'name': query['name'],
        'options': options,
        'query': query['query'],
        'schedule': query['schedule']
    }
    if 'parent' in query:
        new_query['parent'] = query['parent']


    print(f"Updating query {id}")
    r = requests.post(f'https://dbc-52ae8aa6-0ea9.cloud.databricks.com/api/2.0/preview/sql/queries/{id}', json=new_query, headers={'Content-type': 'application/json', 'Accept': 'application/json'})
    if r.status_code == 200:
        print("\tOK")
    else:
        print(f"\tERROR: {r.json()}")

    if original_owner is not None:
        r = requests.post(f'https://dbc-52ae8aa6-0ea9.cloud.databricks.com/api/2.0/preview/sql/permissions/query/{id}/transfer', json={
            'new_owner': original_owner
        })


for query in data['results']:
    update_query(query)
