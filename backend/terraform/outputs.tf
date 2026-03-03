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

output "backend_service_name" {
  description = "Backend service name"
  value       = google_cloud_run_service.backend.name
}

output "frontend_service_name" {
  description = "Frontend service name"
  value       = google_cloud_run_service.frontend.name
}

output "redis_host" {
  description = "Redis instance host"
  value       = google_redis_instance.lumina_redis.host
}

output "redis_port" {
  description = "Redis instance port"
  value       = google_redis_instance.lumina_redis.port
}

output "redis_connection_name" {
  description = "Redis connection name for VPC connector"
  value       = google_redis_instance.lumina_redis.connection_info[0].redis_connection_name
}

output "storage_bucket_name" {
  description = "Cloud Storage bucket for assets"
  value       = google_storage_bucket.lumina_assets.name
}

output "pubsub_topics" {
  description = "Created Pub/Sub topics"
  value       = { for k, v in google_pubsub_topic.topics : k => v.name }
}

output "backend_service_account_email" {
  description = "Backend service account email"
  value       = google_service_account.backend_sa.email
}

output "frontend_service_account_email" {
  description = "Frontend service account email"
  value       = google_service_account.frontend_sa.email
}

output "secret_manager_gemini_key" {
  description = "Secret Manager secret for Gemini API key"
  value       = google_secret_manager_secret.gemini_api_key.secret_id
  sensitive   = true
}

output "secret_manager_elevenlabs_key" {
  description = "Secret Manager secret for ElevenLabs API key"
  value       = google_secret_manager_secret.elevenlabs_api_key.secret_id
  sensitive   = true
}

output "firestore_database_name" {
  description = "Firestore database name"
  value       = google_firestore_database.lumina_db.name
}

output "monitoring_enabled" {
  description = "Whether monitoring is enabled"
  value       = var.enable_monitoring
}
