terraform {
  required_version = ">= 1.5.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.5"
    }
    tls = {
      source  = "hashicorp/tls"
      version = "~> 4.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
  zone    = var.zone
}

# Random suffix for globally unique resource names
resource "random_id" "suffix" {
  byte_length = 4
  prefix      = ""
}

# Generate service account keys for local development (optional)
resource "tls_private_key" "service_account_key" {
  algorithm = "RSA"
  rsa_bits  = 4096
}
