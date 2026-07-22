variable "service_name" {
  type        = string
  description = "Name of the Cloud Run service"
  default     = "my-cloud-run-service"
}

variable "region" {
  type        = string
  description = "GCP region"
  default     = "us-central1"
}

variable "container_image" {
  type        = string
  description = "Container image URL"
  default     = "gcr.io/my-project/my-image:latest"
}
