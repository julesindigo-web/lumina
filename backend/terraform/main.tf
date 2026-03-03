# Enable required GCP APIs
resource "google_project_service" "apis" {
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
    "iam.googleapis.com",
    "monitoring.googleapis.com",
    "logging.googleapis.com",
    "cloudtrace.googleapis.com",
    "cloudprofiler.googleapis.com"
  ])

  service = each.key
  disable_on_destroy = false
}

# Cloud Storage bucket for generated assets
resource "google_storage_bucket" "assets" {
  name          = var.storage_bucket_name
  location      = var.storage_location
  storage_class = var.storage_storage_class

  versioning {
    enabled = true
  }

  encryption {
    default_kms_key_name = google_kms_crypto_key.bucket_key.id
  }

  lifecycle_rule {
    condition {
      age = 30
    }
    action {
      type = "Delete"
    }
  }

  depends_on = [google_project_service.apis]
}

# KMS key for bucket encryption
resource "google_kms_key_ring" "bucket_keyring" {
  name     = "${var.service_name}-keyring"
  location = var.region
}

resource "google_kms_crypto_key" "bucket_key" {
  name     = "bucket-key"
  key_ring = google_kms_key_ring.bucket_keyring.id
}

resource "google_kms_key_ring_iam_member" "bucket_keyring_iam" {
  key_ring_id = google_kms_key_ring.bucket_keyring.id
  role        = "roles/cloudkms.cryptoKeyEncrypterDecrypter"
  member      = "serviceAccount:${google_service_account.backend.email}"
}

# Firestore database
resource "google_firestore_database" "database" {
  name        = "(default)"
  location    = var.firestore_location
  type        = var.firestore_type
  concurrency = 100

  depends_on = [google_project_service.apis]
}

# Redis (Memorystore) instance
resource "google_redis_instance" "cache" {
  name               = "${var.service_name}-redis-${random_id.suffix.hex}"
  tier               = var.redis_tier
  memory_size_gb     = var.redis_memory_size_gb
  redis_version      = var.redis_redis_version
  region             = var.region

  authorized_network {
    name = "default"
  }

  depends_on = [google_project_service.apis]
}

# Pub/Sub topics
resource "google_pubsub_topic" "topics" {
  for_each = toset(var.pubsub_topics)

  name = each.key

  message_retention_duration = "600s"
  retention_attributes {
    retained_messages = 100
  }

  depends_on = [google_project_service.apis]
}

# Pub/Sub subscriptions
resource "google_pubsub_subscription" "subscriptions" {
  for_each = {
    for topic_name, subscriptions in var.pubsub_subscriptions :
    topic_name => subscriptions
  }

  name  = "${each.key}-sub"
  topic = "projects/${var.project_id}/topics/${each.key}"

  ack_deadline_seconds = 60
  message_retention_duration = "600s"

  retry_policy {
    minimum_backoff = "10s"
    maximum_backoff = "600s"
  }

  depends_on = [google_pubsub_topic.topics]
}

# Service Accounts
resource "google_service_account" "backend" {
  account_id   = var.backend_service_account_name
  display_name = "Lumina Backend Service Account"
}

resource "google_service_account" "frontend" {
  account_id   = var.frontend_service_account_name
  display_name = "Lumina Frontend Service Account"
}

# IAM roles for backend service account
resource "google_project_iam_member" "backend_roles" {
  for_each = toset([
    "roles/cloudtrace.agent",
    "roles/monitoring.metricWriter",
    "roles/logging.logWriter",
    "roles/secretmanager.secretAccessor",
    "roles/storage.objectAdmin",
    "roles/firestore.user",
    "roles/redis.viewer",
    "roles/pubsub.publisher",
    "roles/pubsub.subscriber"
  ])

  project = var.project_id
  role    = each.key
  member  = "serviceAccount:${google_service_account.backend.email}"
}

# IAM roles for frontend service account
resource "google_project_iam_member" "frontend_roles" {
  for_each = toset([
    "roles/cloudtrace.agent",
    "roles/monitoring.metricWriter",
    "roles/logging.logWriter"
  ])

  project = var.project_id
  role    = each.key
  member  = "serviceAccount:${google_service_account.frontend.email}"
}

# Secret Manager secrets (optional - for API keys)
resource "google_secret_manager_secret" "gemini_api_key" {
  count = var.gemini_api_key != "" ? 1 : 0

  secret_id = "gemini-api-key"
  replication {
    automatic = true
  }
}

resource "google_secret_manager_secret_version" "gemini_api_key" {
  count = var.gemini_api_key != "" ? 1 : 0

  secret      = google_secret_manager_secret.gemini_api_key[0].id
  secret_data = var.gemini_api_key
}

resource "google_secret_manager_secret_iam_member" "gemini_api_key_iam" {
  count = var.gemini_api_key != "" ? 1 : 0

  secret_id = google_secret_manager_secret.gemini_api_key[0].id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.backend.email}"
}

resource "google_secret_manager_secret" "elevenlabs_api_key" {
  count = var.elevenlabs_api_key != "" ? 1 : 0

  secret_id = "elevenlabs-api-key"
  replication {
    automatic = true
  }
}

resource "google_secret_manager_secret_version" "elevenlabs_api_key" {
  count = var.elevenlabs_api_key != "" ? 1 : 0

  secret      = google_secret_manager_secret.elevenlabs_api_key[0].id
  secret_data = var.elevenlabs_api_key
}

resource "google_secret_manager_secret_iam_member" "elevenlabs_api_key_iam" {
  count = var.elevenlabs_api_key != "" ? 1 : 0

  secret_id = google_secret_manager_secret.elevenlabs_api_key[0].id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.backend.email}"
}

# Cloud Run backend service
resource "google_cloud_run_service" "backend" {
  name     = "${var.service_name}-backend-${random_id.suffix.hex}"
  location = var.region

  template {
    spec {
      containers {
        image = var.backend_image

        env {
          name  = "PROJECT_ID"
          value = var.project_id
        }

        env {
          name  = "REGION"
          value = var.region
        }

        env {
          name  = "REDIS_HOST"
          value = google_redis_instance.cache.host
        }

        env {
          name  = "REDIS_PORT"
          value = google_redis_instance.cache.port
        }

        env {
          name  = "FIRESTORE_EMULATOR_HOST"
          value = ""
        }

        env {
          name  = "PUBSUB_EMULATOR_HOST"
          value = ""
        }

        env {
          name  = "STORAGE_BUCKET"
          value = google_storage_bucket.assets.name
        }

        env {
          name  = "GEMINI_API_KEY"
          value = var.gemini_api_key != "" ? data.google_secret_manager_secret_version.gemini[0].secret_data : ""
        }

        env {
          name  = "ELEVENLABS_API_KEY"
          value = var.elevenlabs_api_key != "" ? data.google_secret_manager_secret_version.elevenlabs[0].secret_data : ""
        }

        resources {
          limits = {
            cpu    = var.backend_cpu
            memory = var.backend_memory
          }
        }

        startup_probe {
          initial_delay_seconds = 10
          timeout_seconds       = 4
          period_seconds        = 10
          failure_threshold     = 3

          http_get {
            path = "/healthz"
            port = 8080
          }
        }
      }

      service_account_name = google_service_account.backend.email
    }

    metadata {
      annotations = {
        "autoscaling.knative.dev/maxScale"      = var.backend_max_instances
        "autoscaling.knative.dev/minScale"      = var.backend_min_instances
        "run.googleapis.com/cloudsql-instances" = ""
        "run.googleapis.com/vpc-access-connector" = ""
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }

  depends_on = [
    google_project_service.apis,
    google_redis_instance.cache,
    google_firestore_database.database,
    google_storage_bucket.assets
  ]
}

# Cloud Run frontend service
resource "google_cloud_run_service" "frontend" {
  name     = "${var.service_name}-frontend-${random_id.suffix.hex}"
  location = var.region

  template {
    spec {
      containers {
        image = var.frontend_image

        env {
          name  = "BACKEND_URL"
          value = google_cloud_run_service.backend.status[0].url
        }

        resources {
          limits = {
            cpu    = var.frontend_cpu
            memory = var.frontend_memory
          }
        }
      }

      service_account_name = google_service_account.frontend.email
    }

    metadata {
      annotations = {
        "autoscaling.knative.dev/maxScale" = var.frontend_max_instances
        "autoscaling.knative.dev/minScale" = var.frontend_min_instances
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }

  depends_on = [google_cloud_run_service.backend]
}

# IAM binding for Cloud Run services (public access)
resource "google_cloud_run_service_iam_member" "backend_public" {
  service  = google_cloud_run_service.backend.name
  location = google_cloud_run_service.backend.location
  role     = "roles/run.invoker"
  member   = "allUsers"
}

resource "google_cloud_run_service_iam_member" "frontend_public" {
  service  = google_cloud_run_service.frontend.name
  location = google_cloud_run_service.frontend.location
  role     = "roles/run.invoker"
  member   = "allUsers"
}

# Monitoring alerts
resource "google_monitoring_alert_policy" "backend_high_latency" {
  count = var.enable_monitoring ? 1 : 0

  display_name = "Lumina Backend High Latency"
  combiner     = "OR"

  conditions {
    display_name = "High P95 Latency"

    condition_threshold {
      filter          = "metric.type=\"run.googleapis.com/request_latencies\" AND resource.type=\"cloud_run_revision\" AND resource.label.service_name=\"${google_cloud_run_service.backend.name}\""
      duration        = "300s"
      comparison      = "COMPARISON_GT"
      threshold_value = 1.0
      trigger {
        count = 1
      }

      aggregations {
        alignment_period   = "300s"
        per_series_aligner = "ALIGN_PERCENTILE_95"
      }
    }
  }

  notification_channels = [var.alert_email != "" ? google_monitoring_notification_channel.email[0].id : ""]
  alert_strategy {
    auto_close = "604800s"
  }
}

resource "google_monitoring_notification_channel" "email" {
  count = var.alert_email != "" ? 1 : 0

  display_name = "Lumina Alerts"
  type         = "email"
  labels = {
    email_address = var.alert_email
  }
}

# Data sources for secret manager values
data "google_secret_manager_secret_version" "gemini" {
  count = var.gemini_api_key != "" ? 1 : 0

  secret = google_secret_manager_secret.gemini_api_key[0].id
}

data "google_secret_manager_secret_version" "elevenlabs" {
  count = var.elevenlabs_api_key != "" ? 1 : 0

  secret = google_secret_manager_secret.elevenlabs_api_key[0].id
}
