resource "google_sql_database_instance" "main" {
  name             = var.instance_name
  database_version = "POSTGRES_15"
  region           = var.region
  deletion_protection = true

  settings {
    tier              = "db-custom-2-7680"
    disk_size         = 20
    availability_type = "ZONAL"

    backup_configuration {
      enabled = true
    }
  }
}

resource "google_sql_database" "database" {
  name     = "db1"
  instance = google_sql_database_instance.main.name
}
