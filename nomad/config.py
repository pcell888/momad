import os
import yaml
from pathlib import Path


class Config:
    def __init__(self, config_path=None):
        if config_path is None:
            # Default to config.yaml in the same directory as the package
            self.path = Path(__file__).parent.parent / "config.yaml"
        else:
            self.path = Path(config_path)
        self.data = self._load()

    def _load(self):
        if not self.path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.path}")
        with open(self.path) as f:
            return yaml.safe_load(f)

    def get_server(self, env):
        servers = self.data.get("servers", {})
        if env not in servers:
            raise ValueError(f"Server '{env}' not found in configuration.")
        return servers[env]

    def get_project(self, name, env):
        projects = self.data.get("projects", {})
        if name not in projects:
            raise ValueError(f"Project '{name}' not found in configuration.")

        proj = projects[name]
        env_config = proj.get(env)
        if not env_config:
            raise ValueError(f"Project '{name}' has no configuration for environment '{env}'.")

        # Merge default excludes with project-specific excludes
        default_excludes = self.data.get("defaults", {}).get("exclude", [])
        proj_excludes = proj.get("exclude", [])
        all_excludes = list(dict.fromkeys(default_excludes + proj_excludes))  # Deduplicate while preserving order

        return {
            "name": name,
            "local_path": os.path.expanduser(proj["local_path"]),
            "remote_path": env_config["remote_path"],
            "exclude": all_excludes,
        }
