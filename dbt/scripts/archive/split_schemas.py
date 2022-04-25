from operator import mod
import yaml
import os
from os.path import isfile, join

models_dir = join(os.environ.get("DT_ROOT_DIR"), "dbt", "models")
models = [filename for (_, _, filenames) in os.walk(models_dir) for filename in filenames if isfile(filename)]

schema_models = {}
for (dirpath, _, filenames) in os.walk(models_dir):
    if 'schema.yml' in filenames:
        schema_path = join(dirpath, 'schema.yml')
        with open(schema_path, 'r') as f:
            content = yaml.safe_load(f)
            if "models" in content:
                for model in content["models"]:
                    name = model["name"]
                    schema_models[name] = model


for (dirpath, _, filenames) in os.walk(models_dir):
    for model_name in [filename[:-4] for filename in filenames if filename.endswith(".sql")]:
        if model_name in schema_models:
            model_schema = {
                "version": 2,
                "models": [schema_models[model_name]],
            }
            schema_filename = join(dirpath, f"{model_name}.yml")
            with open(schema_filename, 'w') as schema_file:
                yaml.dump(model_schema, schema_file)
            del schema_models[model_name]
        else:
            print(model_name + "\tNOT FOUND")

if len(schema_models) > 0:
    print("ERROR. Schema found for nonexistent model(s):")
    print(schema_models)
