variable "project_id" {
  description = "Google Cloud project ID"
  type        = string
  default     = "ict-textbook-rag-kr"
}

variable "region" {
  description = "Default region for resources"
  type        = string
  default     = "asia-northeast1"
}

variable "alert_email" {
  description = "Email address that receives monitoring alerts"
  type        = string
}