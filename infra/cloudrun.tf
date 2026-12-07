resource "google_cloud_run_v2_service" "rag_api" {
  project             = var.project_id
  name                = "rag-api"
  location            = var.region
  ingress             = "INGRESS_TRAFFIC_ALL"
  deletion_protection = true

  template {
    service_account                  = google_service_account.rag_api.email
    timeout                          = "60s"
    max_instance_request_concurrency = 8

    scaling {
      min_instance_count = 0
      max_instance_count = 1
    }

    containers {
      image = "asia-northeast1-docker.pkg.dev/ict-textbook-rag-kr/rag/api:v2"

      ports {
        name           = "http1"
        container_port = 8080
      }

      env {
        name = "GEMINI_API_KEY"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.gemini_api_key.secret_id
            version = "latest"
          }
        }
      }

      env {
        name = "SUPABASE_DB_URL"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.supabase_db_url.secret_id
            version = "latest"
          }
        }
      }

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
        cpu_idle          = true
        startup_cpu_boost = true
      }

      startup_probe {
        failure_threshold = 1
        period_seconds    = 240
        timeout_seconds   = 240
        tcp_socket {
          port = 8080
        }
      }
    }
  }

  traffic {
    type    = "TRAFFIC_TARGET_ALLOCATION_TYPE_LATEST"
    percent = 100
  }

  lifecycle {
    ignore_changes = [
      template[0].containers[0].image,
      client,
      client_version,
      scaling,
    ]
  }
}

resource "google_cloud_run_v2_service" "rag_ui" {
  project             = var.project_id
  name                = "rag-ui"
  location            = var.region
  ingress             = "INGRESS_TRAFFIC_ALL"
  deletion_protection = true

  template {
    service_account                  = google_service_account.rag_ui.email
    timeout                          = "900s"
    max_instance_request_concurrency = 20
    session_affinity                 = true

    scaling {
      min_instance_count = 0
      max_instance_count = 1
    }

    containers {
      image = "asia-northeast1-docker.pkg.dev/ict-textbook-rag-kr/rag/ui:v3"

      ports {
        name           = "http1"
        container_port = 8080
      }

      env {
        name  = "API_URL"
        value = "https://rag-api-6axepasvdq-an.a.run.app"
      }

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
        cpu_idle          = true
        startup_cpu_boost = true
      }

      startup_probe {
        failure_threshold = 1
        period_seconds    = 240
        timeout_seconds   = 240
        tcp_socket {
          port = 8080
        }
      }
    }
  }

  traffic {
    type    = "TRAFFIC_TARGET_ALLOCATION_TYPE_LATEST"
    percent = 100
  }

  lifecycle {
    ignore_changes = [
      template[0].containers[0].image,
      client,
      client_version,
      scaling,
    ]
  }
}

import {
  to = google_cloud_run_v2_service.rag_api
  id = "projects/ict-textbook-rag-kr/locations/asia-northeast1/services/rag-api"
}

import {
  to = google_cloud_run_v2_service.rag_ui
  id = "projects/ict-textbook-rag-kr/locations/asia-northeast1/services/rag-ui"
}