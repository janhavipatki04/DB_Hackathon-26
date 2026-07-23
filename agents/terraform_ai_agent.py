"""AI-Powered Terraform Generator Agent translating execution plans into Terraform HCL files."""

import json
import os
import re
from typing import Any, Dict, List
from config import MODEL_NAME
from services.gemini_service import get_gemini_client


class TerraformAIAgent:
    """Agent that translates approved execution plan into valid Terraform HCL files using Gemini."""

    def __init__(self, spec_path: str = "generated/infrastructure_spec.json", exec_plan_path: str = "generated/execution_plan.json"):
        self.spec_path = spec_path
        self.exec_plan_path = exec_plan_path

    def _load_inputs(self) -> tuple[Dict[str, Any], Dict[str, Any]]:
        """Load infrastructure spec and execution plan files."""
        if not os.path.exists(self.spec_path):
            raise FileNotFoundError(f"Infrastructure spec file not found at: {self.spec_path}")
        if not os.path.exists(self.exec_plan_path):
            raise FileNotFoundError(f"Execution plan file not found at: {self.exec_plan_path}")

        with open(self.spec_path, "r", encoding="utf-8") as f:
            spec_data = json.load(f)
        with open(self.exec_plan_path, "r", encoding="utf-8") as f:
            exec_plan = json.load(f)

        return spec_data, exec_plan

    def generate_terraform(self, observer: Any = None) -> Dict[str, Dict[str, Any]]:
        """
        Generate Terraform files grouped by service plugin.
        Returns:
            {
                "cloudrun_plugin": {
                    "service_name": "Cloud Run",
                    "files": {
                        "main.tf": "...",
                        "variables.tf": "...",
                        "outputs.tf": "..."
                    }
                },
                ...
            }
        """
        if observer:
            observer.log("Terraform AI Started")

        spec_data, exec_plan = self._load_inputs()
        execution_list: List[Dict[str, Any]] = exec_plan.get("execution", [])

        # Map specs by plugin for fast lookup
        specs_by_plugin = {r["plugin"]: r.get("configuration", {}) for r in spec_data.get("resources", [])}

        client = None
        try:
            client = get_gemini_client()
        except Exception as e:
            # Client fallback to local template generation if API key is not configured
            pass

        generated_results: Dict[str, Dict[str, Any]] = {}

        for item in execution_list:
            plugin = item.get("plugin", "unknown_plugin")
            service = item.get("service", "Cloud Service")
            config = item.get("configuration", specs_by_plugin.get(plugin, {}))

            if observer:
                observer.log(f"Generating {service} Terraform")

            # Try generating with Gemini if client available
            tf_files = None
            if client:
                try:
                    tf_files = self._call_gemini_for_service(client, service, plugin, config)
                except Exception as e:
                    tf_files = None

            # If Gemini call was not executed or returned invalid structure, use deterministic template builder
            if not tf_files:
                tf_files = self._generate_template_terraform(service, plugin, config)

            generated_results[plugin] = {
                "service_name": service,
                "plugin": plugin,
                "files": tf_files
            }

        if observer:
            observer.log("Terraform Generation Complete")

        return generated_results

    def _call_gemini_for_service(self, client: Any, service: str, plugin: str, config: Dict[str, Any]) -> Dict[str, str]:
        """Construct deterministic prompt and call Gemini for Terraform generation."""
        prompt = f"""
You are an expert GCP Terraform engineer.
Translate the following cloud resource configuration into production-ready Terraform HCL code.

Service: {service}
Plugin: {plugin}
Configuration Parameters:
{json.dumps(config, indent=2)}

Rules:
1. Generate valid Terraform HCL only.
2. Use the official Google Terraform Provider (`google`).
3. Return ONLY a valid JSON object mapping file names to raw HCL content strings.
4. Required JSON keys: "main.tf", "variables.tf" (if variables are used), "outputs.tf" (if outputs exist).
5. Do NOT include markdown wrapping or explanation text outside the JSON object.
6. Follow Terraform naming conventions and best practices.

Expected JSON output format:
{{
  "main.tf": "resource \\"google_...\\" \\"main\\" {{ ... }}",
  "variables.tf": "variable \\"...\\" {{ ... }}",
  "outputs.tf": "output \\"...\\" {{ ... }}"
}}
"""
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt]
        )

        raw_text = response.text or ""
        cleaned = self._clean_markdown(raw_text)
        return json.loads(cleaned)

    @staticmethod
    def _clean_markdown(text: str) -> str:
        """Strip markdown fences."""
        text = text.strip()
        text = re.sub(r"^```(?:json|hcl)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)
        return text.strip()

    def _generate_template_terraform(self, service: str, plugin: str, config: Dict[str, Any]) -> Dict[str, str]:
        """Deterministic GCP HCL template generator fallback for all supported plugins."""
        files = {}

        if plugin == "cloudrun_plugin":
            s_name = config.get("service_name", "cloud-run-app")
            reg = config.get("region", "us-central1")
            img = config.get("container_image", "gcr.io/google-samples/hello-app:1.0")

            files["main.tf"] = f"""resource "google_cloud_run_v2_service" "main" {{
  name     = var.service_name
  location = var.region
  ingress  = "{config.get('ingress', 'all').upper()}"

  template {{
    containers {{
      image = var.container_image
      resources {{
        limits = {{
          cpu    = "{config.get('cpu', '1')}"
          memory = "{config.get('memory', '512Mi')}"
        }}
      }}
    }}
    scaling {{
      min_instance_count = {config.get('min_instances', 0)}
      max_instance_count = {config.get('max_instances', 10)}
    }}
  }}
}}
"""
            files["variables.tf"] = f"""variable "service_name" {{
  type        = string
  description = "Name of the Cloud Run service"
  default     = "{s_name}"
}}

variable "region" {{
  type        = string
  description = "GCP region"
  default     = "{reg}"
}}

variable "container_image" {{
  type        = string
  description = "Container image URL"
  default     = "{img}"
}}
"""
            files["outputs.tf"] = """output "service_url" {
  description = "URL of the deployed Cloud Run service"
  value       = google_cloud_run_v2_service.main.uri
}
"""

        elif plugin == "cloudsql_plugin":
            inst_name = config.get("instance_name", "cloudsql-db-instance")
            reg = config.get("region", "us-central1")
            engine = config.get("version", "POSTGRES_15")
            db_name = config.get("database_name", "app_db")

            files["main.tf"] = f"""resource "google_sql_database_instance" "main" {{
  name             = var.instance_name
  database_version = "{engine}"
  region           = var.region
  deletion_protection = {str(config.get('deletion_protection', True)).lower()}

  settings {{
    tier              = "{config.get('tier', 'db-custom-2-7680')}"
    disk_size         = {config.get('storage_size_gb', 20)}
    availability_type = "{'REGIONAL' if config.get('high_availability') else 'ZONAL'}"

    backup_configuration {{
      enabled = {str(config.get('backups_enabled', True)).lower()}
    }}
  }}
}}

resource "google_sql_database" "database" {{
  name     = "{db_name}"
  instance = google_sql_database_instance.main.name
}}
"""
            files["variables.tf"] = f"""variable "instance_name" {{
  type        = string
  description = "Cloud SQL instance name"
  default     = "{inst_name}"
}}

variable "region" {{
  type        = string
  description = "GCP region"
  default     = "{reg}"
}}
"""
            files["outputs.tf"] = """output "connection_name" {
  description = "Cloud SQL connection name"
  value       = google_sql_database_instance.main.connection_name
}

output "public_ip_address" {
  description = "Public IP of Cloud SQL instance"
  value       = google_sql_database_instance.main.public_ip_address
}
"""

        elif plugin == "cloudstorage_plugin":
            b_name = config.get("bucket_name", "app-storage-bucket-unique")
            reg = config.get("region", "us-central1")

            files["main.tf"] = f"""resource "google_storage_bucket" "main" {{
  name          = var.bucket_name
  location      = var.region
  storage_class = "{config.get('storage_class', 'STANDARD')}"
  force_destroy = false

  versioning {{
    enabled = {str(config.get('versioning', False)).lower()}
  }}

  public_access_prevention = "{'enforced' if config.get('public_access') == 'enforce-public-access-prevention' else 'inherited'}"
}}
"""
            files["variables.tf"] = f"""variable "bucket_name" {{
  type        = string
  description = "Cloud Storage bucket name"
  default     = "{b_name}"
}}

variable "region" {{
  type        = string
  description = "GCP bucket location"
  default     = "{reg}"
}}
"""
            files["outputs.tf"] = """output "bucket_url" {
  description = "GCS Bucket URL"
  value       = google_storage_bucket.main.url
}
"""

        elif plugin == "iam_plugin":
            principal = config.get("principal", "serviceAccount:my-sa@gcp.iam.gserviceaccount.com")
            role = config.get("role", "roles/editor")
            project = config.get("project", "my-gcp-project")

            files["main.tf"] = f"""resource "google_project_iam_member" "binding" {{
  project = "{project}"
  role    = "{role}"
  member  = "{principal}"
}}
"""
            files["outputs.tf"] = """output "iam_role" {
  description = "Assigned IAM role"
  value       = google_project_iam_member.binding.role
}
"""

        elif plugin == "secretmanager_plugin":
            s_name = config.get("secret_name", "my-app-secret")

            files["main.tf"] = f"""resource "google_secret_manager_secret" "secret" {{
  secret_id = var.secret_id

  replication {{
    auto {{}}
  }}
}}
"""
            files["variables.tf"] = f"""variable "secret_id" {{
  type        = string
  description = "Secret Manager secret ID"
  default     = "{s_name}"
}}
"""
            files["outputs.tf"] = """output "secret_id" {
  description = "Secret Manager secret ID"
  value       = google_secret_manager_secret.secret.secret_id
}
"""

        elif plugin == "artifactregistry_plugin":
            repo_name = config.get("repository_name", "docker-repository")
            reg = config.get("region", "us-central1")
            fmt = config.get("repository_format", "DOCKER")

            files["main.tf"] = f"""resource "google_artifact_registry_repository" "repo" {{
  location      = var.region
  repository_id = var.repository_id
  format        = "{fmt}"

  docker_config {{
    immutable_tags = {str(config.get('immutable_tags', True)).lower()}
  }}
}}
"""
            files["variables.tf"] = f"""variable "repository_id" {{
  type        = string
  description = "Artifact Registry repository ID"
  default     = "{repo_name}"
}}

variable "region" {{
  type        = string
  description = "GCP location"
  default     = "{reg}"
}}
"""
            files["outputs.tf"] = """output "repository_name" {
  description = "Artifact Registry repository name"
  value       = google_artifact_registry_repository.repo.name
}
"""

        elif plugin == "loadbalancer_plugin":
            lb_name = config.get("load_balancer_name", "app-load-balancer")

            files["main.tf"] = f"""resource "google_compute_global_forwarding_rule" "http" {{
  name       = "{lb_name}-forwarding-rule"
  target     = google_compute_target_http_proxy.proxy.id
  port_range = "80"
}}

resource "google_compute_target_http_proxy" "proxy" {{
  name    = "{lb_name}-target-proxy"
  url_map = google_compute_url_map.url_map.id
}}

resource "google_compute_url_map" "url_map" {{
  name            = "{lb_name}-url-map"
  default_service = google_compute_backend_service.backend.id
}}

resource "google_compute_backend_service" "backend" {{
  name        = "{lb_name}-backend-service"
  protocol    = "{config.get('protocol', 'HTTP')}"
  port_name   = "http"
  timeout_sec = 30
}}
"""
            files["outputs.tf"] = """output "external_ip" {
  description = "Load balancer global IP address"
  value       = google_compute_global_forwarding_rule.http.ip_address
}
"""

        elif plugin == "vpc_plugin":
            net_name = config.get("network_name", "vpc-network")
            sub_name = config.get("subnet_name", "vpc-subnet")
            cidr = config.get("cidr", "10.0.0.0/20")
            reg = config.get("region", "us-central1")

            files["main.tf"] = f"""resource "google_compute_network" "vpc" {{
  name                    = var.network_name
  auto_create_subnetworks = false
}}

resource "google_compute_subnetwork" "subnet" {{
  name                     = var.subnet_name
  ip_cidr_range            = var.ip_cidr_range
  region                   = var.region
  network                  = google_compute_network.vpc.id
  private_ip_google_access = {str(config.get('private_google_access', True)).lower()}
}}
"""
            files["variables.tf"] = f"""variable "network_name" {{
  type        = string
  description = "VPC network name"
  default     = "{net_name}"
}}

variable "subnet_name" {{
  type        = string
  description = "Subnet name"
  default     = "{sub_name}"
}}

variable "ip_cidr_range" {{
  type        = string
  description = "IP CIDR range for subnet"
  default     = "{cidr}"
}}

variable "region" {{
  type        = string
  description = "Subnet region"
  default     = "{reg}"
}}
"""
            files["outputs.tf"] = """output "network_id" {
  description = "VPC network ID"
  value       = google_compute_network.vpc.id
}

output "subnet_id" {
  description = "Subnet ID"
  value       = google_compute_subnetwork.subnet.id
}
"""

        else:
            res_name = config.get("resource_name", "custom-resource")
            files["main.tf"] = f"""# Custom resource plugin for {service} ({plugin})
# Resource Name: {res_name}
"""
            files["outputs.tf"] = """# Outputs placeholder
"""

        return files
