resource "google_service_account" "rag_api" {
  project      = var.project_id
  account_id   = "rag-api"
  display_name = "RAG API"
}

resource "google_service_account" "rag_ui" {
  project      = var.project_id
  account_id   = "rag-ui"
  display_name = "RAG UI"
}

import {
  to = google_service_account.rag_api
  id = "projects/ict-textbook-rag-kr/serviceAccounts/rag-api@ict-textbook-rag-kr.iam.gserviceaccount.com"
}

import {
  to = google_service_account.rag_ui
  id = "projects/ict-textbook-rag-kr/serviceAccounts/rag-ui@ict-textbook-rag-kr.iam.gserviceaccount.com"
}