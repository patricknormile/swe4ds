from pathlib import Path
import yaml
from common import exit_with_error

profiles_path = Path.home() / ".dbt" / "profiles.yml"

def get_connection_details(profile_name = "parsyl", target = None):
    with open(profiles_path, "r") as stream:
        try:
            profiles = yaml.safe_load(stream)
            if profile_name not in profiles:
                exit_with_error(f"Cannot get credentials. DBT Profile not found: {profile_name}")
            
            profile = profiles[profile_name]
            if target is None:
                target = profile["target"]
            config = profile["outputs"][target]
            
            return {
                "server_hostname": config["host"],
                "http_path": config["http_path"],
                "access_token": config["token"]
            }
        except yaml.YAMLError as exc:
            exit_with_error(exc)
