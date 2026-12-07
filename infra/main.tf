provider "google" {
  project = var.project_id
  region  = var.region
}

# Read-only lookup: asks Google for details about the project. Creates nothing.
data "google_project" "this" {}