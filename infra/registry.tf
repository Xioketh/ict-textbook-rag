resource "google_artifact_registry_repository" "rag" {
  project       = var.project_id
  location      = var.region
  repository_id = "rag"
  format        = "DOCKER"
}

import {
  to = google_artifact_registry_repository.rag
  id = "projects/ict-textbook-rag-kr/locations/asia-northeast1/repositories/rag"
}