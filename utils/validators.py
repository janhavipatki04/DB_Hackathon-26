"""Validation utility module for Enterprise Cloud Copilot Phase 2."""

import ipaddress
import re
from typing import Any, Dict, List, Optional


def validate_required(value: Any, field_name: str) -> Optional[str]:
    """Validate that a required field is not empty."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return f"{field_name} is required."
    return None


def validate_gcp_name(value: str, field_name: str) -> Optional[str]:
    """Validate GCP resource naming rules (1-63 chars, lowercase alphanumeric and hyphens)."""
    if not value or not isinstance(value, str):
        return f"{field_name} must be a non-empty string."
    cleaned = value.strip()
    if len(cleaned) < 1 or len(cleaned) > 63:
        return f"{field_name} must be between 1 and 63 characters long."
    
    if len(cleaned) == 1:
        if not (cleaned.isalpha() and cleaned.islower()):
            return f"{field_name} must be a lowercase letter."
    else:
        if not re.match(r"^[a-z][a-z0-9-]*[a-z0-9]$", cleaned):
            return f"{field_name} ('{cleaned}') must start with a lowercase letter and contain only lowercase letters, numbers, and hyphens."
    return None


def validate_bucket_name(value: str) -> Optional[str]:
    """Validate Cloud Storage bucket naming rules."""
    if not value or not isinstance(value, str):
        return "Bucket Name must be a non-empty string."
    cleaned = value.strip()
    if len(cleaned) < 3 or len(cleaned) > 63:
        return "Bucket Name must be between 3 and 63 characters long."
    if not re.match(r"^[a-z0-9][a-z0-9._-]*[a-z0-9]$", cleaned):
        return f"Bucket Name ('{cleaned}') must start/end with lowercase letter or number and contain valid characters."
    if "goog" in cleaned or "google" in cleaned:
        return "Bucket Name cannot contain 'goog' or 'google'."
    return None


def validate_cidr(value: str) -> Optional[str]:
    """Validate CIDR network notation."""
    if not value or not isinstance(value, str):
        return "CIDR must be a valid network notation string."
    cleaned = value.strip()
    try:
        ipaddress.ip_network(cleaned, strict=False)
    except ValueError:
        return f"CIDR block ('{cleaned}') is not a valid IP network notation (e.g. 10.0.0.0/16)."
    return None


def validate_numeric(value: Any, field_name: str, min_val: Optional[int] = None, max_val: Optional[int] = None) -> Optional[str]:
    """Validate integer numeric value constraints."""
    try:
        val = int(value)
    except (ValueError, TypeError):
        return f"{field_name} must be an integer number."
    if min_val is not None and val < min_val:
        return f"{field_name} must be at least {min_val}."
    if max_val is not None and val > max_val:
        return f"{field_name} must be at most {max_val}."
    return None


def validate_resource_config(plugin: str, config: Dict[str, Any]) -> List[str]:
    """
    Validate a single resource configuration dictionary.
    Returns a list of error messages (empty if completely valid).
    """
    errors: List[str] = []

    if plugin == "cloudrun_plugin":
        if err := validate_gcp_name(config.get("service_name", ""), "Service Name"):
            errors.append(err)
        if err := validate_required(config.get("container_image"), "Container Image"):
            errors.append(err)
        min_inst = config.get("min_instances", 0)
        max_inst = config.get("max_instances", 10)
        if err := validate_numeric(min_inst, "Minimum Instances", min_val=0):
            errors.append(err)
        if err := validate_numeric(max_inst, "Maximum Instances", min_val=1):
            errors.append(err)
        try:
            if int(min_inst) > int(max_inst):
                errors.append("Minimum Instances cannot exceed Maximum Instances.")
        except Exception:
            pass

    elif plugin == "cloudsql_plugin":
        if err := validate_gcp_name(config.get("instance_name", ""), "Instance Name"):
            errors.append(err)
        if err := validate_gcp_name(config.get("database_name", ""), "Database Name"):
            errors.append(err)
        if err := validate_numeric(config.get("storage_size_gb", 10), "Storage Size (GB)", min_val=10):
            errors.append(err)

    elif plugin == "cloudstorage_plugin":
        if err := validate_bucket_name(config.get("bucket_name", "")):
            errors.append(err)

    elif plugin == "iam_plugin":
        if err := validate_required(config.get("principal"), "Principal"):
            errors.append(err)
        if err := validate_required(config.get("role"), "Role"):
            errors.append(err)
        if err := validate_required(config.get("project"), "Project"):
            errors.append(err)

    elif plugin == "secretmanager_plugin":
        if err := validate_gcp_name(config.get("secret_name", ""), "Secret Name"):
            errors.append(err)

    elif plugin == "artifactregistry_plugin":
        if err := validate_gcp_name(config.get("repository_name", ""), "Repository Name"):
            errors.append(err)

    elif plugin == "loadbalancer_plugin":
        if err := validate_gcp_name(config.get("load_balancer_name", ""), "Load Balancer Name"):
            errors.append(err)
        if err := validate_required(config.get("backend_service"), "Backend Service"):
            errors.append(err)

    elif plugin == "vpc_plugin":
        if err := validate_gcp_name(config.get("network_name", ""), "Network Name"):
            errors.append(err)
        if err := validate_gcp_name(config.get("subnet_name", ""), "Subnet Name"):
            errors.append(err)
        if err := validate_cidr(config.get("cidr", "")):
            errors.append(err)

    else:
        if err := validate_required(config.get("resource_name"), "Resource Name"):
            errors.append(err)

    return errors
