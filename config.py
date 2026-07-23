"""Global configuration settings for Enterprise Cloud Copilot."""

MODEL_NAME = "gemini-flash-latest"

UNKNOWN_PLUGIN = "unknown_plugin"

SUPPORTED_SERVICES = {
    "Cloud Run": "cloudrun_plugin",
    "Google Cloud Run": "cloudrun_plugin",
    "Cloud SQL": "cloudsql_plugin",
    "Cloud SQL (PostgreSQL)": "cloudsql_plugin",
    "PostgreSQL": "cloudsql_plugin",
    "Cloud Storage": "cloudstorage_plugin",
    "IAM": "iam_plugin",
    "Secret Manager": "secretmanager_plugin",
    "Artifact Registry": "artifactregistry_plugin",
    "Cloud Load Balancing": "loadbalancer_plugin",
    "Load Balancer": "loadbalancer_plugin",
    "VPC": "vpc_plugin",
    "Cloud Logging": "logging_plugin",
    "Memorystore": "memorystore_plugin",
    "Cloud Memorystore": "memorystore_plugin",
    "Memorystore for Redis": "memorystore_plugin",
    "Google Cloud Memorystore": "memorystore_plugin",
    "Google Cloud Memorystore for Redis": "memorystore_plugin",
    "Redis": "memorystore_plugin",
    "Firebase Authentication": "firebaseauth_plugin",
}
