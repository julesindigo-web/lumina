output "project_id" {
  description = "GCP Project ID"
  value       = var.project_id
}

output "region" {
  description = "GCP region"
  value       = var.region
}

output "backend_service_url" {
  description = "Backend Cloud Run service URL"
  value       = google_cloud_run_service.backend.status[0].url
}

output "frontend_service_url" {
  description = "Frontend Cloud Run service URL"
  value       = google_cloud_run_service.frontend.status[0].url
}

output "backend_service_account_email" {
  description = "Backend service account email"
  value       = google_service_account.backend.email
}

output "frontend_service_account_email" {
  description = "Frontend service account email"
  value       = google_service_account.frontend.email
}

output "redis_host" {
  description = "Redis instance host"
  value       = google_redis_instance.cache.host
}

output "redis_port" {
  description = "Redis instance port"
  value       = google_redis_instance.cache.port
}

output "storage_bucket_name" {
  description = "Cloud Storage bucket for assets"
  value       = google_storage_bucket.assets.name
}

output "pubsub_topics" {
  description = "Created Pub/Sub topics"
  value       = { for k, v in google_pubsub_topic.topics : k => v.name }
}

output "firestore_location" {
  description = "Firestore database location"
  value       = google_firestore_database.database.location
}

output "suffix" {
  description = "Random suffix for resource names"
  value       = random_id.suffix.hex
}

output "backend_revision_name" {
  description = "Backend Cloud Run revision name"
  value       = google_cloud_run_service.backend.status[0].latest_created_revision_name
}

output "frontend_revision_name" {
  description = "Frontend Cloud Run revision name"
  value       = google_cloud_run_service.frontend.status[0].latest_created_revision_name
}
