"""Dependency Agent responsible for detecting GCP resource relationships and execution priority levels."""

from typing import Any, Dict, List


class DependencyAgent:
    """Agent that analyzes dependencies between GCP resources."""

    # Deployment Tier Priorities (lower number = deployed earlier)
    # Tier 0: Foundation / Networking / Storage / Identity / Secrets
    # Tier 1: Databases / Caching
    # Tier 2: Compute / Serverless Applications
    # Tier 3: Networking Entrypoints / Load Balancers / Monitoring
    TIER_MAPPING: Dict[str, int] = {
        "vpc_plugin": 0,
        "cloudstorage_plugin": 0,
        "iam_plugin": 0,
        "secretmanager_plugin": 0,
        "artifactregistry_plugin": 0,
        "cloudsql_plugin": 1,
        "memorystore_plugin": 1,
        "cloudrun_plugin": 2,
        "firebaseauth_plugin": 2,
        "loadbalancer_plugin": 3,
        "logging_plugin": 3,
        "unknown_plugin": 4
    }

    DEPENDENCY_RULES: Dict[str, List[str]] = {
        "cloudrun_plugin": ["cloudsql_plugin", "secretmanager_plugin", "vpc_plugin", "artifactregistry_plugin", "iam_plugin"],
        "loadbalancer_plugin": ["cloudrun_plugin", "vpc_plugin"],
        "cloudsql_plugin": ["vpc_plugin", "secretmanager_plugin"],
        "memorystore_plugin": ["vpc_plugin"],
        "firebaseauth_plugin": ["iam_plugin"]
    }

    def analyze_dependencies(self, resources: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze resources list and return dependency graph with priority ordering.
        """
        available_plugins = {r.get("plugin") for r in resources}

        analyzed_resources = []
        for res in resources:
            plugin = res.get("plugin", "unknown_plugin")
            tier = self.TIER_MAPPING.get(plugin, 4)
            possible_deps = self.DEPENDENCY_RULES.get(plugin, [])
            
            # Filter prerequisites to only include plugins present in current spec
            active_prereqs = [p for p in possible_deps if p in available_plugins]

            analyzed_resources.append({
                "service": res.get("service"),
                "plugin": plugin,
                "configuration": res.get("configuration", {}),
                "tier": tier,
                "prerequisites": active_prereqs
            })

        return {
            "resources": analyzed_resources,
            "has_dependencies": any(len(r["prerequisites"]) > 0 for r in analyzed_resources)
        }
