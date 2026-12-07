resource "google_secret_manager_secret_iam_member" "api_reads_gemini_key" {
  project   = var.project_id
  secret_id = google_secret_manager_secret.gemini_api_key.secret_id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.rag_api.email}"
}

resource "google_secret_manager_secret_iam_member" "api_reads_supabase_url" {
  project   = var.project_id
  secret_id = google_secret_manager_secret.supabase_db_url.secret_id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.rag_api.email}"
}

import {
  to = google_secret_manager_secret_iam_member.api_reads_gemini_key
  id = "projects/ict-textbook-rag-kr/secrets/gemini-api-key roles/secretmanager.secretAccessor serviceAccount:rag-api@ict-textbook-rag-kr.iam.gserviceaccount.com"
}

import {
  to = google_secret_manager_secret_iam_member.api_reads_supabase_url
  id = "projects/ict-textbook-rag-kr/secrets/supabase-db-url roles/secretmanager.secretAccessor serviceAccount:rag-api@ict-textbook-rag-kr.iam.gserviceaccount.com"
}