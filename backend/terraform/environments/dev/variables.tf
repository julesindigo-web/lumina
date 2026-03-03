# Development environment overrides
# These values override defaults in variables.tf

environment = "dev"

# Scale to zero to minimize costs
backend_min_instances = 0
frontend_min_instances = 0

# Smaller resources for dev
backend_cpu = 1
backend_memory = "512Mi"
backend_max_instances = 5

frontend_cpu = 1
frontend_memory = "256Mi"
frontend_max_instances = 5

# Basic Redis for dev
redis_tier = "BASIC"
redis_memory_size_gb = 1

# Firestore in multi-region for dev
firestore_location = "nam5"

# Allow all origins for dev CORS
allowed_origins = ["*"]
