variable "project_id" {
  description = "The GCP project ID to deploy resources in"
  type        = string
  default     = null
}

variable "region" {
  description = "The GCP region for the Cloud SQL instance"
  type        = string
  default     = "us-central1"
}

variable "instance_name" {
  description = "The name of the Cloud SQL instance"
  type        = string
  default     = "my-cloudsql-instance"
}

variable "tier" {
  description = "The machine tier for the Cloud SQL instance"
  type        = string
  default     = "db-custom-2-7680"
}

variable "database_name" {
  description = "The name of the initial database to create"
  type        = string
  default     = "db1"
}
