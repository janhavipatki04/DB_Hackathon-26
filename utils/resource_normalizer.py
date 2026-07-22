from typing import Any, Dict, List
from config import SUPPORTED_SERVICES, UNKNOWN_PLUGIN


def normalize_service_name(service_name: str) -> str:
    """
    Convert a detected GCP service name into the corresponding plugin.

    Matching order:
    1. Exact match
    2. Case-insensitive match
    3. Remove common prefixes (Google)
    4. Partial/substring match
    5. Unknown plugin
    """

    if not service_name:
        return UNKNOWN_PLUGIN

    cleaned_name = service_name.strip()

    # Remove common prefixes
    prefixes = [
        "Google ",
        "Google Cloud "
    ]

    for prefix in prefixes:
        if cleaned_name.startswith(prefix):
            cleaned_name = cleaned_name.replace(prefix, "").strip()

    # ----------------------------------------------------
    # Exact Match
    # ----------------------------------------------------
    if cleaned_name in SUPPORTED_SERVICES:
        return SUPPORTED_SERVICES[cleaned_name]

    # ----------------------------------------------------
    # Case Insensitive Match
    # ----------------------------------------------------
    cleaned_lower = cleaned_name.lower()

    for key, plugin in SUPPORTED_SERVICES.items():
        if key.lower() == cleaned_lower:
            return plugin

    # ----------------------------------------------------
    # Partial Match
    # Handles:
    # Cloud Memorystore
    # Memorystore for Redis
    # Google Cloud Memorystore
    # Redis
    # etc.
    # ----------------------------------------------------
    for key, plugin in SUPPORTED_SERVICES.items():
        if key.lower() in cleaned_lower or cleaned_lower in key.lower():
            return plugin

    return UNKNOWN_PLUGIN


def normalize_resources(resources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Normalize detected resources into a standard format.

    Output:

    [
        {
            "service": "...",
            "plugin": "...",
            "count": 1,
            "confidence": 0.95,
            "reason": "..."
        }
    ]
    """

    normalized_list = []

    for item in resources:

        service_name = item.get("service", "Unknown Service").strip()

        plugin = normalize_service_name(service_name)

        normalized_list.append(
            {
                "service": service_name,
                "plugin": plugin,
                "count": int(item.get("count", 1)),
                "confidence": float(item.get("confidence", 1.0)),
                "reason": item.get(
                    "reason",
                    "Detected from architecture diagram"
                )
            }
        )

    return normalized_list