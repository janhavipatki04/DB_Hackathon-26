"""Plugin Selector Agent responsible for resolving and verifying plugin directory paths."""

import os
from typing import Any, Dict, List


class PluginSelector:
    """Agent that maps resources to plugin directories and ensures directory existence."""

    def __init__(self, plugins_base_dir: str = "plugins"):
        self.plugins_base_dir = plugins_base_dir
        os.makedirs(self.plugins_base_dir, exist_ok=True)

    def verify_and_resolve_plugins(self, resources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Verify plugin folders for each resource and create missing plugin directories if needed.
        """
        resolved_resources = []
        for res in resources:
            plugin = res.get("plugin", "unknown_plugin")
            plugin_dir = os.path.join(self.plugins_base_dir, plugin)

            # Ensure plugin directory exists
            if not os.path.exists(plugin_dir):
                os.makedirs(plugin_dir, exist_ok=True)
                gitkeep_file = os.path.join(plugin_dir, ".gitkeep")
                with open(gitkeep_file, "w", encoding="utf-8") as f:
                    f.write(f"# Plugin directory for {plugin}\n")

            res_copy = dict(res)
            res_copy["plugin_path"] = plugin_dir
            res_copy["plugin_verified"] = True

            resolved_resources.append(res_copy)

        return resolved_resources
