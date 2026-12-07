resource "google_secret_manager_secret" "gemini_api_key" {
  project   = var.project_id
  secret_id = "gemini-api-key"

  replication {
    auto {}
  }
}

resource "google_secret_manager_secret" "supabase_db_url" {
  project   = var.project_id
  secret_id = "supabase-db-url"

  replication {
    auto {}
  }
}

import {
  to = google_secret_manager_secret.gemini_api_key
  id = "projects/ict-textbook-rag-kr/secrets/gemini-api-key"
}

import {
  to = google_secret_manager_secret.supabase_db_url
  id = "projects/ict-textbook-rag-kr/secrets/supabase-db-url"
}