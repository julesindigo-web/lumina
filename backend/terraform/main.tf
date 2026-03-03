# Enable required APIs
resource "google_project_service" "enable_apis" {
  for_each = toset([
    "cloudresourcemanager.googleapis.com",
    "serviceusage.googleapis.com",
    "run.googleapis.com",
    "cloudbuild.googleapis.com",
    "artifactregistry.googleapis.com",
    "firestore.googleapis.com",
    "redis.googleapis.com",
    "pubsub.googleapis.com",
    "storage.googleapis.com",
    "secretmanager.googleapis.com",
    "cloudscheduler.googleapis.com",
    "monitoring.googleapis.com",
    "logging.googleapis.com",
    "iam.googleapis.com"
  ])

  service = each.key
  disable_on_destroy = false
}

# ======================
# Secret Manager
# ======================

resource "random_password" "gemini_api_key" {
  length  = 32
  special = false
}

resource "random_password" "elevenlabs_api_key" {
  length  = 32
  special = false
}

resource "google_secret_manager_secret" "gemini_api_key" {
  secret_id = "gemini-api-key"
  replication {
    automatic = true
  }

  depends_on = [google_project_service.enable_apis]
}

resource "google_secret_manager_secret" "elevenlabs_api_key" {
  secret_id = "elevenlabs-api-key"
  replication {
    automatic = true
  }

  depends_on = [google_project_service.enable_apis]
}

resource "google_secret_manager_secret_version" "gemini_api_key" {
  secret      = google_secret_manager_secret.gemini_api_key.id
  secret_data = var.gemini_api_key != "" ? var.gemini_api_key : random_password.gemini_api_key.result
}

resource "google_secret_manager_secret_version" "elevenlabs_api_key" {
  secret      = google_secret_manager_secret.elevenlabs_api_key.id
  secret_data = var.elevenlabs_api_key != "" ? var.elevenlabs_api_key : random_password.elevenlabs_api_key.result
}

# ======================
# Service Accounts
# ======================

resource "google_service_account" "backend_sa" {
  account_id   = "lumina-backend-sa"
  display_name = "Lumina Backend Service Account"
  description  = "Service account for Lumina backend Cloud Run service"
}

resource "google_service_account" "frontend_sa" {
  account_id   = "lumina-frontend-sa"
  display_name = "Lumina Frontend Service Account"
  description  = "Service account for Lumina frontend Cloud Run service"
}

# ======================
# IAM Roles for Backend SA
# ======================

resource "google_project_iam_member" "backend_sa_roles" {
  for_each = toset([
    "roles/run.invoker",
    "roles/run.admin",
    "roles/secretmanager.secretAccessor",
    "roles/storage.objectAdmin",
    "roles/pubsub.publisher",
    "roles/pubsub.subscriber",
    "roles/redis.viewer",
    "roles/firestore.user",
    "roles/monitoring.viewer",
    "roles/logging.logWriter"
  ])

  project = var.project_id
  role    = each.key
  member  = "serviceAccount:${google_service_account.backend_sa.email}"
}

# ======================
# IAM Roles for Frontend SA
# ======================

resource "google_project_iam_member" "frontend_sa_roles" {
  for_each = toset([
    "roles/run.invoker",
    "roles/run.admin",
    "roles/storage.objectViewer"
  ])

  project = var.project_id
  role    = each.key
  member  = "serviceAccount:${google_service_account.frontend_sa.email}"
}

# ======================
# Cloud Storage Bucket
# ======================

resource "random_id" "storage_bucket_suffix" {
  byte_length = 4
}

resource "google_storage_bucket" "lumina_assets" {
  name          = var.storage_bucket_name != "" ? var.storage_bucket_name : "lumina-assets-${random_id.storage_bucket_suffix.hex}"
  location      = var.region
  force_destroy = var.environment == "dev" ? true : false

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      age = 30
    }
    action {
      type = "Delete"
    }
  }

  depends_on = [google_project_service.enable_apis]
}

# ======================
# Pub/Sub Topics and Subscriptions
# ======================

resource "google_pubsub_topic" "topics" {
  for_each = toset(var.pubsub_topics)

  name = each.key

  message_retention_duration = "600s"
  retention_attributes = {
    retained_messages = 1000
  }

  depends_on = [google_project_service.enable_apis]
}

resource "google_pubsub_subscription" "backend_subscriptions" {
  for_each = google_pubsub_topic.topics

  name  = "${each.key}-backend-sub"
  topic = each.value.name

  ack_deadline_seconds = 60
  message_retention_duration = "600s"

  retry_policy {
    minimum_backoff = "10s"
    maximum_backoff = "600s"
  }

  push_config {
    push_endpoint = "https://${google_cloud_run_service.backend.status[0].url}/pubsub/callback"
    oidc_token {
      service_account_email = google_service_account.backend_sa.email
    }
  }

  depends_on = [google_cloud_run_service.backend]
}

# ======================
# Firestore Database
# ======================

resource "google_firestore_database" "lumina_db" {
  name        = var.firestore_database_name
  location_id = var.region
  type        = "NATIVE"

  depends_on = [google_project_service.enable_apis]
}

# ======================
# Redis (Memorystore)
# ======================

resource "google_redis_instance" "lumina_redis" {
  name               = var.redis_instance_name
  tier               = var.redis_tier
  memory_size_gb     = var.redis_memory_size_gb
  location_id        = var.zone
  redis_version      = "REDIS_7_0"

  authorized_network {
    name = "default"
  }

  display_name = "Lumina Redis instance"

  depends_on = [google_project_service.enable_apis]
}

# ======================
# Cloud Run - Backend Service
# ======================

resource "google_cloud_run_service" "backend" {
  name     = var.backend_service_name
  location = var.region

  template {
    spec {
      containers {
        image = "gcr.io/${var.project_id}/${var.backend_service_name}:latest"

        env {
          name  = "PROJECT_ID"
          value = var.project_id
        }
        env {
          name  = "REGION"
          value = var.region
        }
        env {
          name  = "ENVIRONMENT"
          value = var.environment
        }
        env {
          name  = "REDIS_HOST"
          value = google_redis_instance.lumina_redis.host
        }
        env {
          name  = "REDIS_PORT"
          value = google_redis_instance.lumina_redis.port
        }
        env {
          name  = "FIRESTORE_DATABASE"
          value = google_firestore_database.lumina_db.name
        }
        env {
          name  = "STORAGE_BUCKET"
          value = google_storage_bucket.lumina_assets.name
        }
        env {
          name  = "PUBSUB_TOPICS"
          value = join(",", var.pubsub_topics)
        }
        env {
          name  = "GEMINI_API_KEY"
          value_from {
            secret_key_ref {
              name = google_secret_manager_secret.gemini_api_key.secret_id
              key  = "latest"
            }
          }
        }
        env {
          name  = "ELEVENLABS_API_KEY"
          value_from {
            secret_key_ref {
              name = google_secret_manager_secret.elevenlabs_api_key.secret_id
              key  = "latest"
            }
          }
        }

        resources {
          limits = {
            cpu    = "1"
            memory = "${var.memory_limit_mb}M"
          }
        }

        startup_probe {
          initial_delay_seconds = 10
          timeout_seconds       = 10
          period_seconds        = 10
          failure_threshold     = 3

          http_get {
            path = "/healthz"
            port = 8080
          }
        }
      }

      container_concurrency = var.concurrency
      timeout_seconds       = 3600  # WebSocket connections need long timeout
    }

    metadata {
      annotations = {
        "autoscaling.knative.dev/minScale"      = var.min_instances
        "autoscaling.knative.dev/maxScale"      = var.max_instances
        "run.googleapis.com/cpu-throttling"     = var.cpu_throttle_threshold
        "run.googleapis.com/vpc-access-connector" = ""
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }

  depends_on = [
    google_project_service.enable_apis,
    google_redis_instance.lumina_redis,
    google_firestore_database.lumina_db,
    google_storage_bucket.lumina_assets
  ]
}

resource "google_cloud_run_service_iam_member" "backend_invoker" {
  service  = google_cloud_run_service.backend.name
  location = google_cloud_run_service.backend.location
  role     = "roles/run.invoker"
  member   = "allUsers"
}

# ======================
# Cloud Run - Frontend Service
# ======================

resource "google_cloud_run_service" "frontend" {
  name     = var.frontend_service_name
  location = var.region

  template {
    spec {
      containers {
        image = "gcr.io/${var.project_id}/${var.frontend_service_name}:latest"

        env {
          name  = "BACKEND_URL"
          value = google_cloud_run_service.backend.status[0].url
        }

        resources {
          limits = {
            cpu    = "1"
            memory = "512M"
          }
        }

        startup_probe {
          initial_delay_seconds = 5
          timeout_seconds       = 5
          period_seconds        = 10
          failure_threshold     = 3

          http_get {
            path = "/"
            port = 8080
          }
        }
      }

      container_concurrency = 100
      timeout_seconds       = 300
    }

    metadata {
      annotations = {
        "autoscaling.knative.dev/minScale" = "1"
        "autoscaling.knative.dev/maxScale" = "10"
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }

  depends_on = [
    google_project_service.enable_apis,
    google_cloud_run_service.backend
  ]
}

resource "google_cloud_run_service_iam_member" "frontend_invoker" {
  service  = google_cloud_run_service.frontend.name
  location = google_cloud_run_service.frontend.location
  role     = "roles/run.invoker"
  member   = "allUsers"
}

# ======================
# Cloud Scheduler - Session Cleanup
# ======================

resource "google_cloud_scheduler_job" "session_cleanup" {
  name        = "lumina-session-cleanup"
  description = "Clean up expired sessions"
  schedule    = "0 */6 * * *"  # Every 6 hours
  time_zone   = "UTC"

  http_target {
    http_method = "POST"
    uri         = "${google_cloud_run_service.backend.status[0].url}/admin/cleanup"

    oauth_token {
      service_account_email = google_service_account.backend_sa.email
    }
  }

  depends_on = [google_cloud_run_service.backend]
}

# ======================
# Monitoring Alerts
# ======================

resource "google_monitoring_alert_policy" "backend_high_latency" {
  count = var.enable_monitoring ? 1 : 0

  display_name = "Lumina Backend High Latency"
  combiner     = "OR"

  conditions {
    display_name = "WebSocket latency high"

    condition_threshold {
      filter          = "metric.type=\"run.googleapis.com/request_latencies\" AND resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"${google_cloud_run_service.backend.name}\""
      duration        = "60s"
      comparison      = "COMPARISON_GT"
      threshold_value = 1.0  # 1 second

      trigger {
        count = 1
      }
    }
  }

  notification_channels = []
  documentation {
    content = "WebSocket latency is high (>1s). Check backend performance."
  }

  alert_strategy {
    auto_close = "604800s"  # 7 days
  }
}

resource "google_monitoring_alert_policy" "backend_high_error_rate" {
  count = var.enable_monitoring ? 1 : 0

  display_name = "Lumina Backend High Error Rate"
  combiner     = "OR"

  conditions {
    display_name = "Error rate > 5%"

    condition_threshold {
      filter          = "metric.type=\"run.googleapis.com/request_count\" AND resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"${google_cloud_run_service.backend.name}\" AND metric.labels.response_code_class=\"4xx\" OR metric.labels.response_code_class=\"5xx\""
      duration        = "120s"
      comparison      = "COMPARISON_GT"
      threshold_value = 0.05  # 5%

      denominator_filter = "metric.type=\"run.googleapis.com/request_count\" AND resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"${google_cloud_run_service.backend.name}\""
      denominator_trigger {
        count = 100
      }

      trigger {
        count = 1
      }
    }
  }

  notification_channels = []
  documentation {
    content = "Backend error rate exceeds 5%. Investigate logs."
  }

  alert_strategy {
    auto_close = "604800s"
  }
}

# ======================
# Outputs
# ======================

output "backend_service_url" {
  description = "URL of the backend Cloud Run service"
  value       = google_cloud_run_service.backend.status[0].url
}

output "frontend_service_url" {
  description = "URL of the frontend Cloud Run service"
  value       = google_cloud_run_service.frontend.status[0].url
}

output "redis_host" {
  description = "Redis instance host"
  value       = google_redis_instance.lumina_redis.host
}

output "redis_port" {
  description = "Redis instance port"
  value       = google_redis_instance.lumina_redis.port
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
