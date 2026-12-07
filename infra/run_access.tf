resource "google_cloud_run_v2_service_iam_member" "ui_calls_api" {
  project  = var.project_id
  location = var.region
  name     = google_cloud_run_v2_service.rag_api.name
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_service_account.rag_ui.email}"
}

resource "google_cloud_run_v2_service_iam_member" "public_ui" {
  project  = var.project_id
  location = var.region
  name     = google_cloud_run_v2_service.rag_ui.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}

import {
  to = google_cloud_run_v2_service_iam_member.ui_calls_api
  id = "projects/ict-textbook-rag-kr/locations/asia-northeast1/services/rag-api roles/run.invoker serviceAccount:rag-ui@ict-textbook-rag-kr.iam.gserviceaccount.com"
}

import {
  to = google_cloud_run_v2_service_iam_member.public_ui
  id = "projects/ict-textbook-rag-kr/locations/asia-northeast1/services/rag-ui roles/run.invoker allUsers"
}