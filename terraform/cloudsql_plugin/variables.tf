variable "instance_name" {
  type        = string
  description = "Cloud SQL instance name"
  default     = "my-cloudsql-instance"
}

variable "region" {
  type        = string
  description = "GCP region"
  default     = "us-central1"
}
