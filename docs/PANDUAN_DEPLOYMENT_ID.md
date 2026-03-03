# 📖 Panduan Deployment LUMINA - Bahasa Indonesia

**Versi**: 1.0  
**Tanggal**: 3 Maret 2026  
**Target**: Google Cloud Platform (GCP) dengan Cloud Run, Firestore, Redis, Pub/Sub

---

## 📋 Daftar Isi

1. [Persiapan Awal](#persiapan-awal)
2. [Setup Project GCP](#setup-project-gcp)
3. [Konfigurasi Environment](#konfigurasi-environment)
4. [Build Docker Images](#build-docker-images)
5. [Deploy Infrastructure dengan Terraform](#deploy-infrastructure-dengan-terraform)
6. [Post-Deployment Configuration](#post-deployment-configuration)
7. [Verifikasi Deployment](#verifikasi-deployment)
8. [Testing Aplikasi](#testing-aplikasi)
9. [Troubleshooting](#troubleshooting)
10. [Production Hardening](#production-hardening)

---

## 1. Persiapan Awal

### 1.1. Akun dan Tools yang Diperlukan

#### ✅ Akun Google Cloud Platform (GCP)

1. **Buat akun GCP** di [cloud.google.com](https://cloud.google.com) jika belum memiliki
2. **Aktifkan billing** pada project (diperlukan untuk menggunakan layanan)
3. **Pastikan Anda memiliki akses** sebagai:
   - Project Owner (untuk setup awal)
   - atau kombinasi roles: Editor + Billing Account User

#### ✅ Install Tools di Komputer Anda

**Untuk Windows (PowerShell/CMD):**

```powershell
# 1. Install Google Cloud SDK (gcloud)
# Download installer dari: https://cloud.google.com/sdk/docs/install
# Setelah install, restart terminal

# 2. Install Terraform (versi 1.5+)
# Download dari: https://developer.hashicorp.com/terraform/downloads
# Ekstrak ke folder yang ada di PATH (misal: C:\Terraform)

# 3. Install Docker Desktop
# Download dari: https://www.docker.com/products/docker-desktop
# Setelah install, start Docker Desktop

# 4. Install Node.js 20+
# Download dari: https://nodejs.org (LTS version)
# Verifikasi: node --version (harus v20.x atau lebih)

# 5. Install Python 3.12+
# Download dari: https://www.python.org/downloads/
# Pastikan "Add Python to PATH" dicentang saat install
# Verifikasi: python --version (harus 3.12.x atau lebih)
```

**Untuk macOS/Linux:**

```bash
# 1. Install gcloud CLI
curl https://sdk.cloud.google.com | bash
exec -l $SHELL
gcloud init

# 2. Install Terraform
brew install terraform  # macOS
# atau
sudo apt-get install terraform  # Ubuntu/Debian

# 3. Install Docker
# Download dari docker.com atau gunakan package manager

# 4. Install Node.js 20+
curl -fsSL https://fnm.vercel.app/install | bash  # atau nvm
fnm install 20
fnm use 20

# 5. Install Python 3.12+
# Sudah tersedia di macOS/Linux, atau gunakan pyenv
```

#### ✅ Verifikasi Installasi

```bash
# Cek semua tools terinstall dengan benar
gcloud --version
terraform version
docker --version
node --version
python --version
npm --version

# Expected output:
# Google Cloud SDK 456.0.0
# Terraform v1.5.0
# Docker version 24.0.0
# v20.10.0
# Python 3.12.0
# npm 10.2.0
```

---

## 2. Setup Project GCP

### 2.1. Login ke GCP

```bash
# Login ke Google Cloud
gcloud auth login

# Browser akan terbuka, pilih akun Google Anda dan authorize
```

### 2.2. Buat Project Baru

```bash
# Ganti YEAR dengan tahun saat ini (2026)
PROJECT_ID="lumina-2026"

# Buat project
gcloud projects create $PROJECT_ID --name="LUMINA"

# Set project sebagai default
gcloud config set project $PROJECT_ID

# Output yang diharapkan:
# Updated property [core/project] to [lumina-2026].
```

**Catatan**: `PROJECT_ID` harus **unik global**. Jika `lumina-2026` sudah terpakai, gunakan format lain seperti `lumina-YYYY-XXXX` (XXXX = random numbers).

### 2.3. Enable Billing

```bash
# Cari billing account ID Anda
gcloud beta billing accounts list

# Output contoh:
# ACCOUNT_ID          NAME                OPEN
# 012345-6789AB-CDEF  My Billing Account  Yes

# Link project ke billing account
gcloud beta billing projects link $PROJECT_ID --billing-account=012345-6789AB-CDEF
```

### 2.4. Enable Required APIs

Terraform akan otomatis enable APIs, tetapi untuk kecepatan, enable manual terlebih dahulu:

```bash
gcloud services enable \
  cloudresourcemanager.googleapis.com \
  serviceusage.googleapis.com \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  firestore.googleapis.com \
  redis.googleapis.com \
  pubsub.googleapis.com \
  storage.googleapis.com \
  secretmanager.googleapis.com \
  iam.googleapis.com \
  monitoring.googleapis.com \
  logging.googleapis.com

# Output yang diharapkan:
# Operation "operations/..." finished successfully
```

**APIs yang di-enable:**
- `cloudresourcemanager.googleapis.com` - Project management
- `serviceusage.googleapis.com` - Service enablement
- `run.googleapis.com` - Cloud Run (backend & frontend hosting)
- `cloudbuild.googleapis.com` - CI/CD builds
- `artifactregistry.googleapis.com` - Docker image storage
- `firestore.googleapis.com` - Database
- `redis.googleapis.com` - Memorystore for Redis
- `pubsub.googleapis.com` - Messaging
- `storage.googleapis.com` - Cloud Storage untuk assets
- `secretmanager.googleapis.com` - API keys management
- `iam.googleapis.com` - Access control
- `monitoring.googleapis.com` - Monitoring & alerts
- `logging.googleapis.com` - Log aggregation

---

## 3. Konfigurasi Environment

### 3.1. Persiapan Repository

```bash
# Clone repository (jika belum)
git clone https://github.com/julesindigo-web/lumina.git
cd lumina

# Pastikan di branch main
git checkout main
git pull origin main
```

### 3.2. Dapatkan API Keys

#### 🔑 Gemini API Key (untuk PRESENCE & CHRONICLE)

**Opsi A - API Key (lebih sederhana untuk development):**

1. Kunjungi [Google AI Studio](https://aistudio.google.com/)
2. Login dengan akun Google yang sama dengan GCP project
3. Klik "Get API Key" di sidebar
4. Copy API key-nya

**Opsi B - Service Account (lebih aman untuk production):**

Terraform akan membuat service account otomatis. API key tidak diperlukan jika menggunakan service account dengan IAM roles yang tepat.

#### 🎤 ElevenLabs API Key (untuk Text-to-Speech)

1. Sign up di [ElevenLabs](https://elevenlabs.io/)
2. Login dan masuk ke Profile → API
3. Copy API key-nya

#### 📝 Simpan API Keys ke Secret Manager (Recommended)

```bash
# Buat secret untuk Gemini API key
echo -n "YOUR_GEMINI_API_KEY_HERE" | gcloud secrets create gemini-api-key --replication-policy="automatic" --data-file=-

# Buat secret untuk ElevenLabs
echo -n "YOUR_ELEVENLABS_API_KEY_HERE" | gcloud secrets create elevenlabs-api-key --replication-policy="automatic" --data-file=-
```

**Atau** simpan sementara di environment variable untuk testing:

```bash
# Windows PowerShell
$env:GEMINI_API_KEY="AIza..."
$env:ELEVENLABS_API_KEY="..."

# macOS/Linux
export GEMINI_API_KEY="AIza..."
export ELEVENLABS_API_KEY="..."
```

### 3.3. Konfigurasi Backend Environment

```bash
# Copy template .env.example ke .env
cd backend
cp .env.example .env
```

**Edit file `.env`** dengan text editor (VS Code, Notepad++, dll):

```env
# ============================================
# LUMINA Backend Configuration
# ============================================

# GCP Configuration
PROJECT_ID=lumina-2026  # Ganti dengan project ID Anda
REGION=us-central1

# Redis Configuration (akan diisi setelah Terraform deploy)
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# Firestore (gunakan emulator untuk local development)
FIRESTORE_EMULATOR_HOST=
# Untuk production, biarkan kosong (gunakan service account)

# Pub/Sub (topics akan dibuat otomatis)
PUBSUB_EMULATOR_HOST=

# Cloud Storage
STORAGE_BUCKET=lumina-assets-lumina-2026  # Must be globally unique

# API Keys (isi jika menggunakan API key method)
GEMINI_API_KEY=AIzaSy...  # dari Google AI Studio
ELEVENLABS_API_KEY=...    # dari ElevenLabs

# CORS Configuration (untuk development, allow all)
CORS_ORIGINS=*

# Logging
LOG_LEVEL=INFO
```

**Catatan penting:**
- `STORAGE_BUCKET` harus **unik global** di seluruh GCP. Format: `lumina-assets-<project-id>`
- Untuk production, gunakan service account credentials instead of API keys
- `CORS_ORIGINS` untuk production: ganti dengan domain frontend Anda, contoh: `https://lumina-frontend-xxxx-uc.a.run.app`

### 3.4. Konfigurasi Frontend Environment

```bash
cd ../frontend
```

Buat file `.env.production`:

```env
# Backend API URL (akan diisi setelah backend deploy)
VITE_BACKEND_URL=https://lumina-backend-xxxx-uc.a.run.app
```

**Saat development lokal**, gunakan `.env.development`:

```env
VITE_BACKEND_URL=http://localhost:8080
```

### 3.5. Konfigurasi Terraform Variables

```bash
cd ../backend/terraform
cp terraform.tfvars.example terraform.tfvars
```

**Edit `terraform.tfvars`**:

```hcl
# ============================================
# LUMINA Terraform Configuration
# ============================================

# GCP Project
project_id              = "lumina-2026"          # Ganti dengan project ID Anda
region                  = "us-central1"
environment             = "dev"                  # "dev" atau "prod"

# Storage Bucket (must be globally unique)
storage_bucket_name     = "lumina-assets-lumina-2026"  # Ganti sesuai project

# Alert Configuration
alert_email             = "your-email@example.com"  # Email untuk monitoring alerts

# Optional: API Keys (jika tidak pakai Secret Manager)
# gemini_api_key        = "AIza..."
# elevenlabs_api_key    = "..."

# Backend Cloud Run Configuration
backend_cpu             = 1                      # 1, 2, 4 (vCPU)
backend_memory          = "512Mi"                # "512Mi", "1Gi", "2Gi"
backend_min_instances   = 0                      # 0 untuk dev, 2 untuk production
backend_max_instances   = 10                     # Max concurrent instances
backend_timeout         = 300                    # Request timeout (seconds)

# Frontend Cloud Run Configuration
frontend_cpu            = 1
frontend_memory         = "256Mi"
frontend_min_instances  = 1                      # 1 untuk always warm
frontend_max_instances  = 10
frontend_timeout        = 300

# Redis Configuration
redis_tier              = "BASIC"                # "BASIC" atau "STANDARD"
redis_memory_size_gb    = 1                      # 1, 2, 4, 8, 16, 32
redis_region            = "us-central1"

# VPC Connector (untuk Redis private access)
# Buat VPC connector terlebih dahulu (lihat Production Hardening)
vpc_connector          = ""                     # Kosongkan jika belum ada
```

**Resource sizing recommendations:**
- **Development**: `backend_min_instances = 0` (scale to zero, hemat biaya), `backend_cpu = 1`, `backend_memory = "512Mi"`
- **Production**: `backend_min_instances = 2` (prevent cold starts), `backend_cpu = 2`, `backend_memory = "1Gi"`

---

## 4. Build Docker Images

### 4.1. Prerequisites untuk Build

```bash
# Pastikan Docker Desktop berjalan
docker ps  # Should show empty list or running containers, not error

# Login ke Google Container Registry (GCR)
gcloud auth configure-docker

# Output:
# Docker credential helper already configured for gcr.io.
# Docker credential helper already configured for us.gcr.io.
# ...
```

### 4.2. Build Backend Image

```bash
# Dari root project (lumina/)
cd backend

# Build backend image
docker build \
  --build-arg PYTHON_VERSION=3.12 \
  -t gcr.io/$PROJECT_ID/lumina-backend:latest \
  -f Dockerfile .

# Output contoh:
# [+] Building 45.2s (20/20) FINISHED
# => [internal] load build definition from Dockerfile
# => => transferring dockerfile: 1.2kB
# => [internal] load .dockerignore
# => => transferring context: 2B
# ...
# => exporting to image
# => => exporting layers
# => => writing image sha256:abc123...
# => => naming to gcr.io/lumina-2026/lumina-backend:latest

# Verifikasi image terbuat
docker images | grep lumina-backend

# Output:
# gcr.io/lumina-2026/lumina-backend   latest   abc123def456   2 weeks ago   156MB
```

**Build arguments yang tersedia:**
- `PYTHON_VERSION`: Default `3.12` (ganti jika perlu Python 3.11 atau 3.13)

### 4.3. Build Frontend Image

```bash
# Dari root project
cd ../frontend

# Build frontend image
docker build \
  -t gcr.io/$PROJECT_ID/lumina-frontend:latest \
  -f Dockerfile .

# Output:
# [+] Building 38.7s (25/25) FINISHED
# => [internal] load build definition from Dockerfile
# => => transferring dockerfile: 1.5kB
# ...

# Verifikasi
docker images | grep lumina-frontend

# Output:
# gcr.io/lumina-2026/lumina-frontend   latest   xyz789abc123   2 weeks ago   89MB
```

**Optimization notes:**
- Frontend build menggunakan multi-stage: `node:20-alpine` builder + `nginx:alpine` runtime
- Build time: ~30-60 seconds depending on CPU
- Image size: ~80-100MB (production optimized)

### 4.4. Test Images Locally (Optional tapi Recommended)

```bash
# Test backend
docker run -p 8080:8080 \
  -e PROJECT_ID=$PROJECT_ID \
  -e REDIS_HOST=localhost \
  -e REDIS_PORT=6379 \
  -e LOG_LEVEL=DEBUG \
  gcr.io/$PROJECT_ID/lumina-backend:latest

# Di terminal lain, test health endpoint:
curl http://localhost:8080/healthz
# Expected: {"status":"healthy"}

# Stop container (Ctrl+C)

# Test frontend
docker run -p 3000:80 \
  -e VITE_BACKEND_URL=http://localhost:8080 \
  gcr.io/$PROJECT_ID/lumina-frontend:latest

# Buka browser: http://localhost:3000
# Harus menampilkan LUMINA interface
```

### 4.5. Push Images ke Google Container Registry

```bash
# Push backend
docker push gcr.io/$PROJECT_ID/lumina-backend:latest

# Output:
# The push refers to repository [gcr.io/lumina-2026/lumina-backend]
# latest: digest: abc123... size: 156MB
# ...

# Push frontend
docker push gcr.io/$PROJECT_ID/lumina-frontend:latest

# Verifikasi images di GCR
gcloud container images list-tags gcr.io/$PROJECT_ID/lumina-backend
gcloud container images list-tags gcr.io/$PROJECT_ID/lumina-frontend
```

**Catatan**: Push pertama mungkin lambat (tergantung internet). Subsequent push lebih cepat karena layer caching.

---

## 5. Deploy Infrastructure dengan Terraform

### 5.1. Initialize Terraform

```bash
cd backend/terraform

# Initialize Terraform (download providers, setup backend)
terraform init

# Output yang diharapkan:
# Initializing the backend...
# Initializing provider plugins...
# - Finding hashicorp/google versions...
# - Installing hashicorp/google v5.0.0...
# Terraform has been successfully initialized!
```

**Troubleshooting:**
- Jika error `Failed to install provider`, cek koneksi internet atau gunakan `terraform init -upgrade`
- Pastikan `~/.terraform.d/` tidak corrupt (hapus dan re-init jika perlu)

### 5.2. Plan Infrastructure

```bash
# Buat execution plan
terraform plan \
  -var="project_id=$PROJECT_ID" \
  -var="region=us-central1" \
  -var="backend_image=gcr.io/$PROJECT_ID/lumina-backend:latest" \
  -var="frontend_image=gcr.io/$PROJECT_ID/lumina-frontend:latest" \
  -out=tfplan

# Output akan menampilkan:
# Terraform will perform the following actions:
#   # google_cloud_run_service.lumina-backend will be created
#   # google_cloud_run_service.lumina-frontend will be created
#   # google_redis_instance.lumina-redis will be created
#   # google_firestore_database.lumina-db will be created
#   # google_pubsub_topic.presence-events will be created
#   # google_pubsub_topic.chronicle-events will be created
#   # google_pubsub_topic.conductor-actions will be created
#   # google_pubsub_topic.session-updates will be created
#   # google_storage_bucket.lumina-assets will be created
#   # google_service_account.lumina-backend-sa will be created
#   # google_service_account.lumina-frontend-sa will be created
#   # google_cloud_run_service_iam_member will be created (multiple)
#   # google_monitoring_alert_policy will be created (if email configured)
#
# Plan: 25 to add, 0 to change, 0 to destroy.
```

**Review dengan seksama:**
- Pastikan semua resource akan dibuat (25 resources)
- Cek region: `us-central1` (atau region lain yang Anda pilih)
- Pastikan image tags benar: `gcr.io/lumina-2026/lumina-backend:latest`

**Jika ada error:**
- `Error: Invalid project ID`: Pastikan `project_id` sudah di-set dengan benar
- `Error: Billing not enabled`: Enable billing terlebih dahulu
- `Error: API not enabled`: Enable APIs (lihat step 2.4)

### 5.3. Apply Infrastructure

```bash
# Apply plan (akan meminta konfirmasi)
terraform apply tfplan

# Terraform akan menampilkan semua resource yang akan dibuat
# Ketik "yes" untuk konfirmasi

# Proses akan memakan waktu 10-15 menit
# Output akan menampilkan progress untuk setiap resource

# Setelah selesai, output seperti:
# Apply complete! Resources: 25 added, 0 changed, 0 destroyed.

# Outputs:
backend_service_url = "https://lumina-backend-abcde-uc.a.run.app"
frontend_service_url = "https://lumina-frontend-abcde-uc.a.run.app"
redis_host = "10.0.0.3"
redis_port = 6379
storage_bucket_name = "lumina-assets-lumina-2026"
```

**📝 SIMPAN OUTPUT INI!** Anda akan membutuhkan:
- `backend_service_url` - untuk frontend configuration
- `frontend_service_url` - untuk akses aplikasi
- `redis_host` dan `redis_port` - untuk debugging
- `storage_bucket_name` - untuk upload assets

**Monitoring progress:**
```bash
# Lihat logs Terraform jika perlu
terraform apply tfplan  # di terminal lain

# Atau lihat progress di GCP Console:
# - Cloud Run: https://console.cloud.google.com/run
# - Redis: https://console.cloud.google.com/memorystore/redis
# - Firestore: https://console.cloud.google.com/firestore
```

---

## 6. Post-Deployment Configuration

### 6.1. Konfigurasi Frontend Environment

```bash
cd ../../frontend  # Kembali ke root project, lalu ke frontend/

# Edit .env.production
nano .env.production  # atau VS Code, Notepad++, dll

# Isi dengan backend URL dari Terraform output:
VITE_BACKEND_URL=https://lumina-backend-abcde-uc.a.run.app
```

### 6.2. Rebuild dan Push Frontend Image

```bash
# Build ulang frontend dengan environment production
docker build \
  -t gcr.io/$PROJECT_ID/lumina-frontend:latest \
  -f Dockerfile .

# Push ke GCR
docker push gcr.io/$PROJECT_ID/lumina-frontend:latest
```

### 6.3. Trigger Redeployment Frontend

Terraform akan mendeteksi image tag baru dan otomatis redeploy:

```bash
cd ../backend/terraform

# Cek apakah ada perubahan
terraform plan \
  -var="project_id=$PROJECT_ID" \
  -var="frontend_image=gcr.io/$PROJECT_ID/lumina-frontend:latest"

# Jika ada perubahan (image digest berubah), apply lagi
terraform apply tfplan
```

**Atau** trigger manual via gcloud:

```bash
gcloud run deploy lumina-frontend-xxxx \
  --image=gcr.io/$PROJECT_ID/lumina-frontend:latest \
  --region=us-central1 \
  --platform=managed
```

### 6.4. Set Up Custom Domain (Optional)

```bash
# 1. Verifikasi domain ownership di GCP Console
# Console → Cloud Run → lumina-frontend-xxxx → Manage Custom Domains

# 2. Atau via CLI:
gcloud run domain-mappings add \
  --service=lumina-frontend-xxxx \
  --domain=yourdomain.com

# 3. Ikuti instruksi untuk verify domain (TXT record di DNS)
# 4. Setelah verified, tambahkan mapping:
gcloud run domain-mappings add \
  --service=lumina-frontend-xxxx \
  --domain=www.yourdomain.com
```

### 6.5. Configure VPC Connector (Untuk Redis Private Access)

Redis Memorystore berada di VPC privat. Cloud Run membutuhkan VPC connector untuk mengakses:

```bash
# Buat VPC connector
gcloud compute networks vpc-access connectors create lumina-connector \
  --network=default \
  --region=us-central1 \
  --range=10.8.0.0/28

# Output:
# Created connector [lumina-connector].
```

**Update Terraform configuration:**

Edit `backend/terraform/main.tf`:

```hcl
resource "google_cloud_run_service" "lumina-backend" {
  # ... existing config ...

  template {
    spec {
      containers {
        # ... container config ...
      }
      vpc_access {
        connector = "lumina-connector"  # Tambahkan ini
        egress = "ALL_TRAFFIC"
      }
    }
  }
}
```

 Kemudian re-apply:

```bash
terraform apply tfplan
```

---

## 7. Verifikasi Deployment

### 7.1. Health Checks

```bash
# Backend health
curl https://lumina-backend-abcde-uc.a.run.app/healthz

# Expected output:
# {"status":"healthy"}

# Frontend health
curl -I https://lumina-frontend-abcde-uc.a.run.app

# Expected output:
# HTTP/2 200
# content-type: text/html
# ...
```

### 7.2. WebSocket Connection Test

Buka browser console (F12) di frontend URL:

```javascript
// Test WebSocket connection
const ws = new WebSocket('wss://lumina-backend-abcde-uc.a.run.app/ws/presence/test-session');

ws.onopen = () => {
  console.log('✅ WebSocket connected');
  ws.send(JSON.stringify({type: 'presence_event', data: {test: true}}));
};

ws.onmessage = (event) => {
  console.log('📩 Received:', JSON.parse(event.data));
  ws.close();
};

ws.onerror = (e) => {
  console.error('❌ WebSocket error', e);
};

ws.onclose = () => {
  console.log('WebSocket closed');
};
```

**Expected behavior:**
- `✅ WebSocket connected` - connection successful
- `📩 Received: {...}` - echo response from backend
- `WebSocket closed` - clean close

### 7.3. Redis Connection

```bash
# Get Redis connection info
gcloud redis instances describe lumina-redis-xxxx --region us-central1

# Output:
# name: projects/lumina-2026/regions/us-central1/instances/lumina-redis-xxxx
# host: 10.0.0.3
# port: 6379
# state: READY

# Test connection from Cloud Run (via logs):
gcloud run services logs tail lumina-backend-xxxx --region us-central1 | grep -i redis

# Should show: "Redis connection established" atau "Redis client initialized"
```

### 7.4. Firestore Database

1. Buka GCP Console → Firestore
2. Pastikan database dalam mode **Native mode** (default)
3. Cek collection `sessions` dan `users` setelah aplikasi digunakan

### 7.5. Pub/Sub Topics

```bash
# List topics
gcloud pubsub topics list --filter="name:lumina"

# Expected output:
# NAME
# projects/lumina-2026/topics/presence-events
# projects/lumina-2026/topics/chronicle-events
# projects/lumina-2026/topics/conductor-actions
# projects/lumina-2026/topics/session-updates

# Test publish (dari backend logs):
# Setelah user connect ke WebSocket, cek logs:
gcloud run services logs tail lumina-backend-xxxx --region us-central1 | grep "Pub/Sub"
```

### 7.6. Cloud Storage Bucket

```bash
# List bucket contents
gsutil ls -l gs://lumina-assets-lumina-2026/

# Expected: (empty atau ada file jika sudah ada upload)
# TOTAL: 0 objects
```

### 7.7. Monitoring Alerts

```bash
# List alert policies
gcloud monitoring policies list --filter="displayName:LUMINA"

# Output:
# NAME                                   TYPE
# projects/lumina-2026/alertPolicies/1234567890  Cloud Run

# Test alert (optional):
# Kirim test notification via:
gcloud monitoring policies describe <policy-id> --format=json
```

### 7.8. Run Automated Verification Script

```bash
cd backend/scripts

# Make script executable (Linux/macOS)
chmod +x verify-deployment.sh

# Run verification
./verify-deployment.sh \
  --backend-url=https://lumina-backend-abcde-uc.a.run.app \
  --frontend-url=https://lumina-frontend-abcde-uc.a.run.app \
  --redis-host=10.0.0.3 \
  --redis-port=6379

# Script akan check:
# ✅ Backend health endpoint
# ✅ Frontend HTTP response
# ✅ WebSocket connection
# ✅ Redis connection
# ✅ CORS headers
# ✅ HTTPS enforcement
# ✅ Response time < 2s
```

**Output expected:**
```
✅ All checks passed!
Deployment is healthy and ready to use.
```

---

## 8. Testing Aplikasi

### 8.1. Access Frontend

Buka browser dan kunjungi:

```
https://lumina-frontend-abcde-uc.a.run.app
```

**Expected UI:**
- Dark theme dengan aurora background (gradasi warna)
- Three SoulOrb indicators (PRESENCE, CHRONICLE, CONDUCTOR)
- Camera feed preview (meminta permission)
- Voice waveform visualization
- Message log dan action log
- Connection status indicators

### 8.2. Test WebSocket Connection

1. Klik tombol **"Start Session"** (jika ada) atau
2. Browser akan otomatis connect ke 3 WebSocket endpoints
3. Perhatikan SoulOrb indicators:
   - **Green** = Connected
   - **Red** = Disconnected
   - **Yellow** = Connecting

### 8.3. Test Camera & Microphone

1. Klik **"Enable Camera"** → browser minta permission → Allow
2. Klik **"Enable Microphone"** → browser minta permission → Allow
3. **Expected:**
   - Camera feed muncul di component
   - Voice waveform animasi sesuai audio input
   - PRESENCE soul aktivitas meningkat (SoulOrb glow)

### 8.4. Test Screen Sharing

1. Klik **"Share Screen"**
2. Pilih screen/window yang ingin share
3. **Expected:** Screen preview muncul (jika ada UI element detection)

### 8.5. Test Gemini Live API (PRESENCE)

1. Setelah camera & microphone aktif, PRESENCE soul mulai listen
2. **Speak** atau tunjukkan objek di kamera
3. **Expected:**
   - Message log menampilkan transcription
   - PRESENCE soul memberikan response (text atau audio)
   - CHRONICLE mungkin generate image berdasarkan scene
   - CONDUCTOR mungkin memberikan action suggestion

### 8.6. Test Imagen 3 (CHRONICLE)

1. Ketik di chat (jika ada text input): "Generate image of a sunset"
2. **Expected:**
   - CHRONICLE soul memproses
   - Image muncul di UI (base64 atau URL)
   - Asset disimpan ke Cloud Storage

### 8.7. Test ElevenLabs TTS

1. Ketik: "Read this text aloud"
2. **Expected:**
   - Audio output diputar melalui speaker
   - VoiceWaveform animasi
   - Audio file disimpan ke Cloud Storage

### 8.8. Test Pub/Sub Messaging

```bash
# Subscribe ke topic untuk melihat messages
gcloud pubsub subscriptions pull lumina-presence-subscription --limit=10 --auto-ack

# Output akan menampilkan messages dari PRESENCE soul
```

### 8.9. Check Logs

```bash
# Backend logs
gcloud run services logs tail lumina-backend-xxxx --region us-central1

# Frontend logs (jika ada error)
gcloud run services logs tail lumina-frontend-xxxx --region us-central1

# Filter by severity
gcloud run services logs tail lumina-backend-xxxx --region us-central1 --filter="severity>=ERROR"
```

### 8.10. Performance Testing

```bash
# Test latency
time curl https://lumina-backend-abcde-uc.a.run.app/healthz

# Expected: < 100ms

# Test WebSocket latency (dari browser console):
const start = Date.now();
ws.send(JSON.stringify({type: 'ping'}));
ws.onmessage = (e) => {
  const latency = Date.now() - start;
  console.log(`Latency: ${latency}ms`);
};
```

---

## 9. Troubleshooting

### 9.1. Cloud Run Deployment Fails

**Symptom:** `terraform apply` gagal di resource `google_cloud_run_service`

**Diagnosis:**

```bash
# Lihat detailed error
gcloud run services describe lumina-backend-xxxx --region us-central1 --format=json | jq '.status'

# Atau lihat build logs
gcloud builds list --limit=10
gcloud builds log <BUILD_ID>
```

**Common causes & solutions:**

| Error | Cause | Solution |
|-------|-------|----------|
| `Image not found` | Image tidak ada di GCR | Pastikan `docker push` berhasil, tag benar |
| `Service account permissions` | IAM role tidak cukup | Tambah role: `roles/run.invoker`, `roles/cloudtasks.enqueuer` |
| `Memory/CPU limits exceeded` | Container OOM/kill | Increase `backend_memory` di `terraform.tfvars` |
| `Startup probe failing` | `/healthz` tidak return 200 dalam 10s | Check backend logs, ensure `/healthz` endpoint fast |
| `Quota exceeded` | GCP quota habis | Request quota increase di GCP Console |

### 9.2. Redis Connection Refused

**Symptom:** Backend logs: `Redis connection error: Connection refused`

**Diagnosis:**

```bash
# Check Redis instance status
gcloud redis instances describe lumina-redis-xxxx --region us-central1

# Pastikan state = READY
# Cek host dan port
```

**Solutions:**

1. **VPC Connector belum dibuat** (see section 6.5)
2. **Redis authorized network tidak include Cloud Run**:
   ```bash
   # Redis Memorystore hanya bisa diakses dari VPC network
   # Pastikan Cloud Run menggunakan VPC connector
   ```
3. **Redis firewall rules**:
   ```bash
   # Cek authorized network
   gcloud redis instances describe lumina-redis-xxxx --region us-central1 --format="value(authorizedNetwork)"
   # Harus sama dengan VPC network default
   ```

### 9.3. Firestore Permission Denied

**Symptom:** Backend logs: `403 Permission denied on resource`

**Diagnosis:**

```bash
# Check service account IAM roles
gcloud projects get-iam-policy $PROJECT_ID \
  --flatten="bindings[].members" \
  --format='table(bindings.role)' \
  --filter="bindings.members:serviceAccount:lumina-backend-sa@$PROJECT_ID.iam.gserviceaccount.com"
```

**Expected roles:**
- `roles/firestore.user`
- `roles/run.invoker`
- `roles/pubsub.subscriber`
- `roles/pubsub.publisher`
- `roles/redis.viewer` (jika akses Redis via service account)

**Add missing roles:**

```bash
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:lumina-backend-sa@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/firestore.user"
```

### 9.4. Pub/Sub Not Receiving Messages

**Symptom:** Messages tidak sampai ke subscriber (soul agents)

**Diagnosis:**

```bash
# Check topic exists
gcloud pubsub topics describe presence-events

# Check subscription
gcloud pubsub subscriptions describe lumina-presence-subscription

# Pull messages manually
gcloud pubsub subscriptions pull lumina-presence-subscription --limit=10 --auto-ack
```

**Common issues:**
- Subscription tidak ada → Terraform belum apply atau gagal
- IAM permission denied → Service account perlu `roles/pubsub.subscriber`
- Topic tidak ada → Terraform belum apply

**Fix IAM:**

```bash
gcloud pubsub subscriptions add-iam-policy-binding lumina-presence-subscription \
  --member="serviceAccount:lumina-backend-sa@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/pubsub.subscriber"
```

### 9.5. 502 Bad Gateway on Cloud Run

**Symptom:** Browser menampilkan `502 Bad Gateway` saat akses Cloud Run URL

**Causes:**
1. Container crashed on startup
2. Health check failing (`/healthz` tidak return 200)
3. Request timeout (default 300s)
4. No available instances (min_instances = 0 dan cold start)

**Diagnosis:**

```bash
# View recent logs
gcloud run services logs tail lumina-backend-xxxx --region us-central1 --limit=100

# Look for:
# - "Traceback" (Python exception)
# - "OSError" (missing dependency)
# - "ImportError" (missing module)
# - "Timeout" (startup too slow)
```

**Fix:**
- **ImportError**: Pastikan semua dependencies ada di `pyproject.toml` dan `poetry install` di Dockerfile
- **Timeout**: Increase `backend_timeout` di `terraform.tfvars` (default 300s, bisa 600s)
- **Health check**: Ensure `/healthz` endpoint returns 200 quickly (< 5s). Check Redis/Firestore connection in health check.

### 9.6. CORS Errors

**Symptom:** Browser console: `Access to fetch at '...' from origin 'http://localhost:3000' has been blocked by CORS policy`

**Solution:**

Update backend CORS configuration di `app/main.py`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),  # Sudah ada
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Untuk production, set `CORS_ORIGINS` di Cloud Run environment variables:

```bash
gcloud run services update lumina-backend-xxxx \
  --region us-central1 \
  --update-env-vars=CORS_ORIGINS="https://lumina-frontend-abcde-uc.a.run.app"
```

### 9.7. WebSocket Connection Fails

**Symptom:** `WebSocket connection to 'wss://...' failed`

**Diagnosis:**

```bash
# Check Cloud Run service requires HTTPS (WebSocket only works on HTTPS)
# Cloud Run automatically provides HTTPS

# Check if WebSocket endpoint exists
curl -I https://lumina-backend-abcde-uc.a.run.app/ws/presence/test

# Should return: 404 (because GET not allowed on WS endpoint) but not 502
```

**Common causes:**
- **Wrong URL**: Pastikan menggunakan `wss://` (not `ws://`)
- **Session ID invalid**: Gunakan session ID yang valid (bisa test dengan `test-session`)
- **CORS preflight failed**: WebSocket tidak menggunakan CORS, tapi handshake HTTP. Check backend logs.
- **Load balancer timeout**: Cloud Run default timeout 300s, WebSocket connection akan timeout jika idle > 300s. Implement ping/pong.

### 9.8. Gemini API Errors

**Symptom:** Backend logs: `google.api_core.exceptions.PermissionDenied: API key not valid`

**Solution:**

1. **Verify API key**:
   ```bash
   # Test API key
   curl "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent?key=$GEMINI_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{"contents":[{"parts":[{"text":"Hello"}]}]}'
   ```

2. **Check API key restrictions**:
   - Pastikan API key tidak restricted ke specific IP/referrer
   - Atau gunakan service account (recommended for production)

3. **Enable Gemini API**:
   ```bash
   gcloud services enable generativelanguage.googleapis.com
   ```

### 9.9. ElevenLabs TTS Fails

**Symptom:** `ElevenLabs API error: 401 Unauthorized`

**Solution:**
- Verify API key di ElevenLabs dashboard
- Check if account has credits remaining
- Ensure using correct API endpoint (v1 vs v2)

### 9.10. Cloud Storage Upload Fails

**Symptom:** `403 Permission denied on bucket`

**Solution:**

```bash
# Give service account storage admin role
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:lumina-backend-sa@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/storage.admin"

# Atau minimal:
# --role="roles/storage.objectCreator" (jika hanya upload)
# --role="roles/storage.objectViewer" (jika hanya read)
```

---

## 10. Production Hardening

### 10.1. Enable VPC Connector (Jika belum)

Redis Memorystore berada di VPC privat. Cloud Run harus melalui VPC connector:

```bash
# Create VPC connector (jika belum)
gcloud compute networks vpc-access connectors create lumina-connector \
  --network=default \
  --region=us-central1 \
  --range=10.8.0.0/28

# Update Terraform variables
# di backend/terraform/variables.tf:
vpc_connector = "lumina-connector"

# Re-apply
terraform apply tfplan
```

### 10.2. Set Minimum Instances (Warm Containers)

Prevent cold starts dengan set minimum instances:

```bash
# Update terraform.tfvars
backend_min_instances = 2   # Minimal 2 instance selalu running
frontend_min_instances = 1  # Minimal 1 instance

# Re-apply
terraform apply tfplan
```

**Cost implication:**
- Backend: 2 instances × 1 vCPU × 512Mi × ~$0.000024/vCPU-second ≈ $4-5/month
- Frontend: 1 instance × 1 vCPU × 256Mi ≈ $2-3/month

### 10.3. Enable Cloud CDN for Frontend

```bash
# Create backend bucket untuk static assets (optional, jika tidak pakai Cloud Run untuk frontend)
# Atau enable CDN di Cloud Run via:

gcloud run services update lumina-frontend-xxxx \
  --region us-central1 \
  --no-allow-unauthentged  # Jika ingin private + CDN

# Atau gunakan Cloud CDN dengan Cloud Storage backend:
# 1. Upload frontend build ke GCS bucket
# 2. Create Cloud CDN backend bucket
# 3. Create URL map dan load balancer
# (Lihat: https://cloud.google.com/cdn/docs/setting-up-cdn-with-buckets)
```

### 10.4. Configure Cloud Armor (DDoS Protection)

```bash
# Create security policy
gcloud compute security-policies create lumina-security-policy \
  --description="LUMINA DDoS protection"

# Add rule to allow all (default)
gcloud compute security-policies rules create 1000 \
  --security-policy=lumina-security-policy \
  --action=allow \
  --description="Allow all traffic" \
  --preview  # Remove --preview to enforce

# Attach ke Cloud Run backend service
gcloud compute backend-services update \
  --global \
  --security-policy=lumina-security-policy \
  lumina-frontend-xxxx-backend
```

**Advanced rules** (recommended for production):
- Rate limiting: 100 requests per IP per minute
- Block known bad IPs
- WAF rules (SQL injection, XSS)

### 10.5. Set Up Budget Alerts

```bash
# Create budget alert
gcloud billing budgets create \
  --billing-account=012345-6789AB-CDEF \
  --display-name="LUMINA Budget" \
  --budget-amount=100 \
  --threshold-rule=percent=0.5,spend_basis=CURRENT_SPEND \
  --threshold-rule=percent=0.8,spend_basis=CURRENT_SPEND \
  --threshold-rule=percent=0.9,spend_basis=CURRENT_SPEND \
  --notification-channel=your-email@example.com

# Output:
# Created budget: projects/lumina-2026/budgets/12345678-1234-1234-1234-123456789012
```

**Budget calculation:**
- Cloud Run (backend): ~$25-50/month (2 instances min, 1000 req/s)
- Cloud Run (frontend): ~$10-20/month (1 instance min)
- Redis: ~$15-30/month (1GB)
- Firestore: ~$5-20/month ( tergantung read/write)
- Pub/Sub: ~$5-10/month (1M messages)
- Cloud Storage: ~$1-5/month (assets)
- **Total estimate**: $60-135/month

### 10.6. Enable Cloud Trace and Profiler

Sudah di-enable via IAM roles. Akses via Console:

- **Cloud Trace**: https://console.cloud.google.com/traces
- **Cloud Profiler**: https://console.cloud.google.com/profiler
- **Cloud Logging**: https://console.cloud.google.com/logs

**Instrumentasi tambahan di code:**

Backend (`app/main.py`):

```python
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor

# Initialize OpenTelemetry
FastAPIInstrumentor.instrument_app(app)
RequestsInstrumentor().instrument()
```

### 10.7. Backup Firestore

```bash
# Export Firestore ke Cloud Storage
gcloud firestore export gs://lumina-assets-lumina-2026/firestore-backup-$(date +%Y%m%d)

# Output:
# Operation "operations/..." finished successfully.
# Export written to gs://lumina-assets-lumina-2026/firestore-backup-20260303/all_namespaces/...

# Schedule daily backup via Cloud Scheduler
gcloud scheduler jobs create http firestore-daily-backup \
  --schedule="0 2 * * *" \
  --uri="https://firestore.googleapis.com/v1/projects/$PROJECT_ID/databases/(default):exportDocuments?outputUriPrefix=gs://lumina-assets-lumina-2026/firestore-backups" \
  --http-method=POST \
  --headers="Authorization=Bearer $(gcloud auth print-access-token)" \
  --time-zone="Asia/Jakarta"

# Verify
gcloud scheduler jobs list
```

### 10.8. Enable Secret Rotation (Optional)

```bash
# Rotate Gemini API key
# 1. Generate new API key di Google AI Studio
# 2. Update secret:
echo -n "NEW_API_KEY" | gcloud secrets versions add gemini-api-key --data-file=-
# 3. Restart backend service (Cloud Run auto-restart jika env var dari secret manager)
```

### 10.9. Set Up Error Reporting

```bash
# Enable Error Reporting API
gcloud services enable clouderrorreporting.googleapis.com

# Backend automatically reports errors if using Google Cloud logging
# View errors: https://console.cloud.google.com/errors
```

### 10.10. Configure Autoscaling

Edit `backend/terraform/main.tf` untuk fine-tune autoscaling:

```hcl
template {
  spec {
    containers {
      # ...
    }
    autoscaling {
      min_instance_count = 2
      max_instance_count = 50  # Increase untuk traffic tinggi
      cpu_utilization {
        target_utilization = 0.7  # Scale up jika CPU > 70%
      }
    }
    timeout_seconds = 300
  }
}
```

---

## 📊 Monitoring & Maintenance

### Daily Checks

```bash
# 1. Check service health
curl https://lumina-backend-abcde-uc.a.run.app/healthz
curl -I https://lumina-frontend-abcde-uc.a.run.app

# 2. Check error rate
gcloud run services logs read lumina-backend-xxxx --region us-central1 --limit=100 | grep -i error | wc -l

# 3. Check Redis memory usage
gcloud redis instances describe lumina-redis-xxxx --region us-central1 --format="value(memoryUsage)"

# 4. Check Firestore reads/writes
gcloud firestore operations list --limit=10
```

### Weekly Checks

```bash
# 1. Review logs untuk errors
gcloud logging read "resource.type=cloud_run_revision AND severity>=ERROR" --limit=50 --project=$PROJECT_ID

# 2. Check budget dan cost
gcloud billing budgets list
# Atau via Console: https://console.cloud.google.com/billing

# 3. Verify backups
gsutil ls -l gs://lumina-assets-lumina-2026/firestore-backups/

# 4. Update dependencies (security patches)
cd backend
poetry update  # atau pip install --upgrade
docker build ... && docker push ...
terraform apply tfplan
```

### Monthly Checks

- Review IAM permissions (remove unused service accounts)
- Check Redis memory usage trends, resize if needed
- Audit Cloud Run logs untuk cold starts (increase min_instances jika perlu)
- Update Terraform providers: `terraform init -upgrade`
- Review and update security policies

---

## 🚨 Emergency Procedures

### Rollback Deployment

```bash
# 1. Identify previous working image tag
gcloud container images list-tags gcr.io/$PROJECT_ID/lumina-backend

# 2. Rollback ke previous image
gcloud run deploy lumina-backend-xxxx \
  --image=gcr.io/$PROJECT_ID/lumina-backend:previous-tag \
  --region=us-central1

# 3. Atau via Terraform (jika menggunakan image tag di variable)
# Edit terraform.tfvars, ubah backend_image ke previous digest
terraform apply tfplan
```

### Restart Services

```bash
# Backend
gcloud run services replace backend/service.yaml  # dengan config lama
# Atau
gcloud run services update lumina-backend-xxxx --region us-central1 --no-allow-unauthenticated && gcloud run services update lumina-backend-xxxx --region us-central1 --allow-unauthenticated

# Frontend
gcloud run services update lumina-frontend-xxxx --region us-central1 --clear-platform
```

### Disable Service (Emergency Stop)

```bash
# Stop all traffic to backend
gcloud run services update lumina-backend-xxxx \
  --region us-central1 \
  --no-allow-unauthenticated

# Atau delete service (data akan hilang!):
gcloud run services delete lumina-backend-xxxx --region us-central1
```

### Restore Firestore from Backup

```bash
# List backups
gsutil ls -l gs://lumina-assets-lumina-2026/firestore-backups/

# Restore
gcloud firestore import gs://lumina-assets-lumina-2026/firestore-backups/backup-20260303
```

---

## 📞 Support Resources

### Documentation
- **Project README**: `README.md`
- **Architecture**: `docs/ARCHITECTURE_C4.md`
- **Terraform Docs**: `backend/terraform/README.md`
- **Deployment Scripts**: `backend/scripts/README.md`

### GCP Support
- **Cloud Run Docs**: https://cloud.google.com/run/docs
- **Firestore Docs**: https://cloud.google.com/firestore/docs
- **Redis Docs**: https://cloud.google.com/memorystore/docs/redis
- **Terraform Provider**: https://registry.terraform.io/providers/hashicorp/google/latest/docs

### Debugging Commands Cheatsheet

```bash
# Quick health check
curl -s https://lumina-backend-xxxx.a.run.app/healthz | jq

# Live logs
gcloud run services logs tail lumina-backend-xxxx --region us-central1

# Service status
gcloud run services describe lumina-backend-xxxx --region us-central1 --format="value(status.url)"

# Redis info
gcloud redis instances describe lumina-redis-xxxx --region us-central1 --format="json(host,port,state)"

# Pub/Sub topics
gcloud pubsub topics list --filter="name:lumina"

# Firestore stats
gcloud firestore databases describe --region=us-central1

# Cloud Storage
gsutil du -s gs://lumina-assets-lumina-2026/

# Billing
gcloud billing budgets list
gcloud billing accounts list
```

---

## ✅ Deployment Checklist

Before considering deployment complete, verify:

- [ ] **GCP Project** created dan billing enabled
- [ ] **APIs** enabled (15+ APIs)
- [ ] **Service Accounts** created dengan proper IAM roles
- [ ] **API Keys** configured (Gemini, ElevenLabs) di Secret Manager atau env vars
- [ ] **Docker Images** built dan pushed ke GCR
- [ ] **Terraform** initialized dan plan successful
- [ ] **Terraform apply** completed (25 resources created)
- [ ] **Frontend .env.production** updated dengan backend URL
- [ ] **Frontend image** rebuilt dan pushed
- [ ] **VPC Connector** created (untuk Redis access)
- [ ] **Health checks** passing (backend `/healthz`, frontend HTTP 200)
- [ ] **WebSocket** connection successful
- [ ] **Redis** connection established
- [ ] **Firestore** database accessible
- [ ] **Pub/Sub** topics created
- [ ] **Cloud Storage** bucket accessible
- [ ] **Monitoring alerts** configured
- [ ] **Custom domain** (optional) configured
- [ ] **Budget alerts** set up
- [ ] **Backup schedule** configured (Firestore daily)
- [ ] **All three souls** connecting dan functioning
- [ ] **Camera/Microphone** permissions working
- [ ] **Sentient Glass UI** responsive dan animating
- [ ] **Accessibility** features working (keyboard nav, screen reader)

---

## 🎉 Deployment Complete!

Jika semua checklist ✅, LUMINA telah berhasil di-deploy ke Google Cloud Platform.

**Akses aplikasi:**
- **Frontend**: https://lumina-frontend-xxxx-uc.a.run.app
- **Backend API**: https://lumina-backend-abcde-uc.a.run.app
- **Health Check**: https://lumina-backend-abcde-uc.a.run.app/healthz

**Next steps:**
1. Test semua fitur (camera, microphone, screen share, Gemini responses)
2. Setup custom domain
3. Configure monitoring dashboards di GCP Console
4. Set up CI/CD untuk otomatis deploy saat ada code changes
5. Prepare demo video untuk hackathon submission
6. Submit ke Devpost dengan link deployment

---

## 📝 Catatan Penting

### Keamanan
- **Jangan commit** API keys ke repository
- Gunakan **Secret Manager** untuk production
- Set **CORS_ORIGINS** secara spesifik (bukan `*`)
- Enable **Cloud Armor** untuk DDoS protection
- Gunakan **VPC Connector** untuk Redis private access

### Cost Management
- Set **budget alerts** di GCP Billing
- Monitor **Cloud Run instance hours**
- Use **min_instances = 0** untuk dev, **= 2** untuk production
- Firestore **read/write operations** dapat mahal jika tinggi traffic
- **Pub/Sub** messages di-charge per 1M messages

### Scalability
- Cloud Run auto-scale hingga `max_instances` (default 100)
- Redis Memorystore single node: max 30-50k connections
- Firestore: unlimited connections, tapi rate limited per project
- Pub/Sub: 10GB/s throughput per topic

### Maintenance
- **Weekly**: Check logs untuk errors, review cost
- **Monthly**: Update dependencies, rotate secrets, audit IAM
- **Quarterly**: Review architecture, optimize queries, backup verification

---

**Panduan ini dibuat untuk LUMINA v1.0 - Gemini Live Agent Challenge 2026**

*Dibuat dengan ❤️ oleh Tim LUMINA*
