import os
from urllib.parse import quote_plus

workspace_id = 'dbc-52ae8aa6-0ea9'
workspace_url = f'https://{workspace_id}.cloud.databricks.com'
cwd_path = os.path.abspath('.')

if not cwd_path.startswith('/Workspace/Repos'):
    raise RuntimeError('Running from unknown location')

environment = cwd_path.split("/")[3]
is_dev = environment == 'Dev'
is_prod = environment == 'Production'
is_user = not is_dev and not is_prod
username = None
if is_user:
    username = environment.split('@')[0]
    environment = "users/" + username
environment = environment.lower()
# environment is now: "dev" | "production" | "users/<username>"


def public_dir(project_name: str) -> str:
    """The path for a directory containing a project's public assets.

    This should be used for files that need to be viewable from a browser such as a plot or HTML file.
    """

    return f"/dbfs/FileStore/projects/{environment}/{project_name}"    


def public_src(project_name: str, *path: 'list[str]'):
    """The source for some public asset belonging to a particular project.

    This can be used, e.g. to get the source for an image to embed an image in
    a notebook. See https://docs.databricks.com/data/filestore.html#embed-static-images-in-notebooks.
    """

    segments = ['files', 'projects', environment, project_name] + list(path)
    return '/'.join([quote_plus(segment, safe='/') for segment in segments])


def public_url(project_name: str, *path: 'list[str]'):
    return workspace_url + '/' + public_src(project_name, *path)


def project_dir(project_name: str) -> str:
    """The path for a directory containing a project's private assets.

    The files stored here will not be accessible via a web browser.
    However, these files will be programmatically accessible and can
    be saved to an MLFlow experiment, etc.
    """

    return f"/dbfs/models/{environment}/{project_name}"


def table_path(table_name: str, source: str = 'parsyl') -> str:
    """The path for a (typically Delta) table that can be shared by multiple projects."""

    return f"/dbfs/tables/{environment}/{source}/{table_name}"


def db_name(base_name: str) -> str:
    """Returns the environment-specific database name.

    Example:
    # In production:
    db_name("silver") # -> "prod_silver"

    # From user-checked-out repo:
    db_name("silver") # -> "dbt_jdoe_silver"
    """

    if is_user:
        return f"dbt_{username}_{base_name}"

    # Note that dev notebooks will use the production DB by default.
    return f"prod_{base_name}"
