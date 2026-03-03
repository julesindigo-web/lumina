variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "region" {
  description = "GCP region"
  type        = string
  default     = "us-central1"
}

variable "zone" {
  description = "GCP zone"
  type        = string
  default     = "us-central1-a"
}

variable "environment" {
  description = "Environment (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "service_name" {
  description = "Base name for all services"
  type        = string
  default     = "lumina"
}

# Backend Cloud Run configuration
variable "backend_image" {
  description = "Docker image for backend service"
  type        = string
}

variable "backend_cpu" {
  description = "CPU count for backend Cloud Run service"
  type        = number
  default     = 1
}

variable "backend_memory" {
  description = "Memory for backend Cloud Run service (MiB)"
  type        = string
  default     = "512Mi"
}

variable "backend_min_instances" {
  description = "Minimum number of backend instances"
  type        = number
  default     = 0
}

variable "backend_max_instances" {
  description = "Maximum number of backend instances"
  type        = number
  default     = 10
}

variable "backend_timeout" {
  description = "Backend request timeout (seconds)"
  type        = number
  default     = 300
}

# Frontend Cloud Run configuration
variable "frontend_image" {
  description = "Docker image for frontend service"
  type        = string
}

variable "frontend_cpu" {
  description = "CPU count for frontend Cloud Run service"
  type        = number
  default     = 1
}

variable "frontend_memory" {
  description = "Memory for frontend Cloud Run service (MiB)"
  type        = string
  default     = "256Mi"
}

variable "frontend_min_instances" {
  description = "Minimum number of frontend instances"
  type        = number
  default     = 1
}

variable "frontend_max_instances" {
  description = "Maximum number of frontend instances"
  type        = number
  default     = 10
}

# Redis (Memorystore) configuration
variable "redis_tier" {
  description = "Redis tier (BASIC, STANDARD_HA)"
  type        = string
  default     = "BASIC"
}

variable "redis_memory_size_gb" {
  description = "Redis memory size in GB"
  type        = number
  default     = 1
}

variable "redis_redis_version" {
  description = "Redis version"
  type        = string
  default     = "REDIS_7_0"
}

# Firestore configuration
variable "firestore_type" {
  description = "Firestore database type (NATIVE or DATABASE)"
  type        = string
  default     = "NATIVE"
}

variable "firestore_location" {
  description = "Firestore location"
  type        = string
  default     = "nam5"
}

# Pub/Sub configuration
variable "pubsub_topics" {
  description = "List of Pub/Sub topics to create"
  type        = list(string)
  default = [
    "presence-events",
    "chronicle-events",
    "conductor-actions",
    "session-updates"
  ]
}

variable "pubsub_subscriptions" {
  description = "Map of topic to subscription names"
  type        = map(list(string))
  default = {
    "presence-events"    = ["presence-subscription"],
    "chronicle-events"   = ["chronicle-subscription"],
    "conductor-actions"  = ["conductor-subscription"],
    "session-updates"    = ["session-updates-subscription"]
  }
}

# Cloud Storage configuration
variable "storage_bucket_name" {
  description = "Name of the Cloud Storage bucket for generated assets"
  type        = string
}

variable "storage_location" {
  description = "Storage bucket location"
  type        = string
  default     = "US"
}

variable "storage_storage_class" {
  description = "Storage class for bucket"
  type        = string
  default     = "STANDARD"
}

# Service Accounts
variable "backend_service_account_name" {
  description = "Backend service account name"
  type        = string
  default     = "lumina-backend-sa"
}

variable "frontend_service_account_name" {
  description = "Frontend service account name"
  type        = string
  default     = "lumina-frontend-sa"
}

# API Keys and Secrets (optional, for external services)
variable "gemini_api_key" {
  description = "Gemini API key (optional - can use service account)"
  type        = string
  default     = ""
  sensitive   = true
}

variable "elevenlabs_api_key" {
  description = "ElevenLabs API key"
  type        = string
  default     = ""
  sensitive   = true
}

# Monitoring and alerting
variable "alert_email" {
  description = "Email address for alerts"
  type        = string
}

variable "enable_monitoring" {
  description = "Enable Cloud Monitoring alerts"
  type        = bool
  default     = true
}

# CORS configuration
variable "allowed_origins" {
  description = "List of allowed CORS origins"
  type        = list(string)
  default     = ["*"]
}

variable "cors_max_age" {
  description = "CORS max age in seconds"
  type        = number
  default     = 86400
}
