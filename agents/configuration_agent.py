"""Configuration Agent responsible for managing dynamic forms and schemas for approved GCP resources."""

from typing import Any, Dict, List


class ConfigurationAgent:
    """Agent that generates dynamic schemas and default configuration for GCP resources."""

    SERVICE_SCHEMAS: Dict[str, Dict[str, Any]] = {
        "cloudrun_plugin": {
            "service_display": "Cloud Run",
            "fields": [
                {"key": "service_name", "label": "Service Name", "type": "text", "default": "my-cloud-run-service"},
                {"key": "region", "label": "Region", "type": "select", "options": ["us-central1", "us-east1", "us-west1", "europe-west1", "asia-east1"], "default": "us-central1"},
                {"key": "container_image", "label": "Container Image", "type": "text", "default": "gcr.io/my-project/my-image:latest"},
                {"key": "cpu", "label": "CPU", "type": "select", "options": ["1", "2", "4", "8"], "default": "1"},
                {"key": "memory", "label": "Memory", "type": "select", "options": ["512Mi", "1Gi", "2Gi", "4Gi", "8Gi"], "default": "512Mi"},
                {"key": "min_instances", "label": "Minimum Instances", "type": "number", "default": 0, "min": 0, "max": 1000},
                {"key": "max_instances", "label": "Maximum Instances", "type": "number", "default": 10, "min": 1, "max": 1000},
                {"key": "ingress", "label": "Ingress", "type": "select", "options": ["all", "internal", "internal-and-cloud-load-balancing"], "default": "all"},
                {"key": "allow_unauthenticated", "label": "Allow Unauthenticated", "type": "checkbox", "default": True},
                {"key": "env_vars", "label": "Environment Variables", "type": "text", "default": "ENV=production, PORT=8080"}
            ]
        },
        "cloudsql_plugin": {
            "service_display": "Cloud SQL",
            "fields": [
                {"key": "instance_name", "label": "Instance Name", "type": "text", "default": "my-cloudsql-instance"},
                {"key": "database_engine", "label": "Database Engine", "type": "select", "options": ["POSTGRESQL", "MYSQL", "SQLSERVER"], "default": "POSTGRESQL"},
                {"key": "version", "label": "Version", "type": "select", "options": ["POSTGRES_15", "POSTGRES_14", "MYSQL_8_0", "SQLSERVER_2019_STANDARD"], "default": "POSTGRES_15"},
                {"key": "region", "label": "Region", "type": "select", "options": ["us-central1", "us-east1", "us-west1", "europe-west1"], "default": "us-central1"},
                {"key": "tier", "label": "Tier", "type": "select", "options": ["db-f1-micro", "db-g1-small", "db-custom-2-7680", "db-n1-standard-1"], "default": "db-custom-2-7680"},
                {"key": "storage_size_gb", "label": "Storage Size (GB)", "type": "number", "default": 20, "min": 10, "max": 64000},
                {"key": "database_name", "label": "Database Name", "type": "text", "default": "app_db"},
                {"key": "high_availability", "label": "High Availability", "type": "checkbox", "default": False},
                {"key": "backups_enabled", "label": "Backups Enabled", "type": "checkbox", "default": True},
                {"key": "deletion_protection", "label": "Deletion Protection", "type": "checkbox", "default": True}
            ]
        },
        "cloudstorage_plugin": {
            "service_display": "Cloud Storage",
            "fields": [
                {"key": "bucket_name", "label": "Bucket Name", "type": "text", "default": "my-app-storage-bucket-unique"},
                {"key": "region", "label": "Region", "type": "select", "options": ["us-central1", "us-east1", "US", "EU", "ASIA"], "default": "us-central1"},
                {"key": "storage_class", "label": "Storage Class", "type": "select", "options": ["STANDARD", "NEARLINE", "COLDLINE", "ARCHIVE"], "default": "STANDARD"},
                {"key": "versioning", "label": "Versioning", "type": "checkbox", "default": False},
                {"key": "public_access", "label": "Public Access", "type": "select", "options": ["enforce-public-access-prevention", "inherited"], "default": "enforce-public-access-prevention"},
                {"key": "lifecycle_rule", "label": "Lifecycle Rule", "type": "text", "default": "Delete objects older than 30 days"}
            ]
        },
        "iam_plugin": {
            "service_display": "IAM",
            "fields": [
                {"key": "principal", "label": "Principal", "type": "text", "default": "serviceAccount:my-sa@my-project.iam.gserviceaccount.com"},
                {"key": "role", "label": "Role", "type": "select", "options": ["roles/editor", "roles/viewer", "roles/storage.admin", "roles/secretmanager.secretAccessor", "roles/run.invoker"], "default": "roles/editor"},
                {"key": "project", "label": "Project", "type": "text", "default": "my-gcp-project-id"},
                {"key": "condition", "label": "Condition (Optional)", "type": "text", "default": ""}
            ]
        },
        "secretmanager_plugin": {
            "service_display": "Secret Manager",
            "fields": [
                {"key": "secret_name", "label": "Secret Name", "type": "text", "default": "my-api-secret-key"},
                {"key": "replication_policy", "label": "Replication Policy", "type": "select", "options": ["automatic", "user-managed"], "default": "automatic"},
                {"key": "labels", "label": "Labels", "type": "text", "default": "env=production, team=backend"}
            ]
        },
        "artifactregistry_plugin": {
            "service_display": "Artifact Registry",
            "fields": [
                {"key": "repository_name", "label": "Repository Name", "type": "text", "default": "my-docker-repo"},
                {"key": "repository_format", "label": "Repository Format", "type": "select", "options": ["DOCKER", "MAVEN", "NPM", "PYTHON"], "default": "DOCKER"},
                {"key": "region", "label": "Region", "type": "select", "options": ["us-central1", "us-east1", "europe-west1"], "default": "us-central1"},
                {"key": "immutable_tags", "label": "Immutable Tags", "type": "checkbox", "default": True}
            ]
        },
        "loadbalancer_plugin": {
            "service_display": "Load Balancer",
            "fields": [
                {"key": "load_balancer_name", "label": "Load Balancer Name", "type": "text", "default": "my-cloud-load-balancer"},
                {"key": "scheme", "label": "External/Internal", "type": "select", "options": ["EXTERNAL", "INTERNAL"], "default": "EXTERNAL"},
                {"key": "protocol", "label": "HTTP/HTTPS", "type": "select", "options": ["HTTP", "HTTPS", "HTTP/2"], "default": "HTTPS"},
                {"key": "backend_service", "label": "Backend Service", "type": "text", "default": "my-backend-service"},
                {"key": "health_check", "label": "Health Check", "type": "text", "default": "my-http-health-check"}
            ]
        },
        "vpc_plugin": {
            "service_display": "VPC",
            "fields": [
                {"key": "network_name", "label": "Network Name", "type": "text", "default": "custom-vpc-network"},
                {"key": "subnet_name", "label": "Subnet Name", "type": "text", "default": "custom-subnet-1"},
                {"key": "cidr", "label": "CIDR", "type": "text", "default": "10.0.0.0/20"},
                {"key": "region", "label": "Region", "type": "select", "options": ["us-central1", "us-east1", "europe-west1"], "default": "us-central1"},
                {"key": "private_google_access", "label": "Private Google Access", "type": "checkbox", "default": True}
            ]
        }
    }

    GENERIC_SCHEMA = {
        "service_display": "Custom Resource",
        "fields": [
            {"key": "resource_name", "label": "Resource Name", "type": "text", "default": "custom-resource-1"},
            {"key": "region", "label": "Region", "type": "select", "options": ["us-central1", "us-east1", "global"], "default": "us-central1"},
            {"key": "description", "label": "Description", "type": "text", "default": "Custom GCP cloud resource"},
            {"key": "notes", "label": "Notes", "type": "text", "default": ""}
        ]
    }

    def get_schema(self, plugin: str) -> Dict[str, Any]:
        """Return form field schema for a given plugin."""
        return self.SERVICE_SCHEMAS.get(plugin, self.GENERIC_SCHEMA)

    def get_default_config(self, plugin: str) -> Dict[str, Any]:
        """Generate default configuration dictionary for a given plugin."""
        schema = self.get_schema(plugin)
        default_config = {}
        for field in schema["fields"]:
            default_config[field["key"]] = field["default"]
        return default_config
