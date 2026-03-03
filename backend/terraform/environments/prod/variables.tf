# Production environment overrides
# These values override defaults in variables.tf

environment = "prod"

# Keep instances warm for production
backend_min_instances = 2
frontend_min_instances = 1

# Larger resources for production
backend_cpu = 2
backend_memory = "1024Mi"
backend_max_instances = 50

frontend_cpu = 1
frontend_memory = "512Mi"
frontend_max_instances = 20

# Standard Redis for production (HA)
redis_tier = "STANDARD_HA"
redis_memory_size_gb = 4

# Firestore in multi-region for production
firestore_location = "nam5"

# Restrictive CORS for production
allowed_origins = [
  "https://lumina.yourdomain.com",
  "https://app.lumina.yourdomain.com"
]

# Enable monitoring
enable_monitoring = true
