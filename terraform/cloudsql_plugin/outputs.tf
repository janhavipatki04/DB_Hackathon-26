output "connection_name" {
  description = "Cloud SQL connection name"
  value       = google_sql_database_instance.main.connection_name
}

output "public_ip_address" {
  description = "Public IP of Cloud SQL instance"
  value       = google_sql_database_instance.main.public_ip_address
}
