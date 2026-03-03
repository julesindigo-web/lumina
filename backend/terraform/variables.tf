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
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "backend_service_name" {
  description = "Name for the Cloud Run backend service"
  type        = string
  default     = "lumina-backend"
}

variable "frontend_service_name" {
  description = "Name for the Cloud Run frontend service"
  type        = string
  default     = "lumina-frontend"
}

variable "redis_instance_name" {
  description = "Name for the Redis instance"
  type        = string
  default     = "lumina-redis"
}

variable "redis_tier" {
  description = "Redis tier (BASIC, STANDARD_HA, etc.)"
  type        = string
  default     = "BASIC"
}

variable "redis_memory_size_gb" {
  description = "Redis memory size in GB"
  type        = number
  default     = 1
}

variable "firestore_database_name" {
  description = "Firestore database name"
  type        = string
  default     = "(default)"
}

variable "pubsub_topics" {
  description = "List of Pub/Sub topics to create"
  type        = list(string)
  default = [
    "presence-events",
    "chronicle-outputs",
    "conductor-actions",
    "user-messages"
  ]
}

variable "storage_bucket_name" {
  description = "Name for the Cloud Storage bucket"
  type        = string
}

variable "enable_monitoring" {
  description = "Enable Cloud Monitoring and logging"
  type        = bool
  default     = true
}

variable "allowed_cors_origins" {
  description = "List of allowed CORS origins"
  type        = list(string)
  default     = ["*"]
}

variable "gemini_api_key" {
  description = "Gemini API key (stored in Secret Manager)"
  type        = string
  sensitive   = true
}

variable "elevenlabs_api_key" {
  description = "ElevenLabs API key (stored in Secret Manager)"
  type        = string
  sensitive   = true
}

variable "max_websocket_connections" {
  description = "Maximum concurrent WebSocket connections per instance"
  type        = number
  default     = 100
}

variable "min_instances" {
  description = "Minimum number of Cloud Run instances"
  type        = number
  default     = 1
}

variable "max_instances" {
  description = "Maximum number of Cloud Run instances"
  type        = number
  default     = 10
}

variable "cpu_throttle_threshold" {
  description = "CPU throttle threshold percentage"
  type        = number
  default     = 80
}

variable "memory_limit_mb" {
  description = "Memory limit for Cloud Run instances in MB"
  type        = number
  default     = 2048
}

variable "concurrency" {
  description = "Concurrency per Cloud Run instance"
  type        = number
  default     = 80
}

variable "session_ttl_seconds" {
  description = "Redis session TTL in seconds"
  type        = number
  default     = 3600
}

variable "enable_https" {
  description = "Enable HTTPS only traffic"
  type        = bool
  default     = true
}
