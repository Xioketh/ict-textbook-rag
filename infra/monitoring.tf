# __generated__ by Terraform
# Please review these resources and move them into your main configuration files.

# __generated__ by Terraform from "projects/ict-textbook-rag-kr/dashboards/b68eaaf4-5934-4559-b08f-210234c5231d"
resource "google_monitoring_dashboard" "main" {
  dashboard_json = jsonencode({
    displayName = "ICT RAG - health and AI behaviour"
    etag        = "ef6343694300fb8c08be3d6916ebc3a9"
    mosaicLayout = {
      columns = 48
      tiles = [{
        height = 16
        widget = {
          title = "rag-api requests by status"
          xyChart = {
            chartOptions = {
              mode = "COLOR"
            }
            dataSets = [{
              minAlignmentPeriod = "60s"
              plotType           = "LINE"
              targetAxis         = "Y1"
              timeSeriesQuery = {
                timeSeriesFilter = {
                  aggregation = {
                    alignmentPeriod    = "60s"
                    crossSeriesReducer = "REDUCE_SUM"
                    groupByFields      = ["metric.label.\"response_code_class\""]
                    perSeriesAligner   = "ALIGN_RATE"
                  }
                  filter = "metric.type=\"run.googleapis.com/request_count\" resource.type=\"cloud_run_revision\" resource.label.\"service_name\"=\"rag-api\""
                }
              }
            }]
            yAxis = {
              scale = "LINEAR"
            }
          }
        }
        width = 24
        }, {
        height = 16
        widget = {
          title = "rag-api p95 latency (Cloud Run)"
          xyChart = {
            chartOptions = {
              mode = "COLOR"
            }
            dataSets = [{
              minAlignmentPeriod = "60s"
              plotType           = "LINE"
              targetAxis         = "Y1"
              timeSeriesQuery = {
                timeSeriesFilter = {
                  aggregation = {
                    alignmentPeriod    = "60s"
                    crossSeriesReducer = "REDUCE_PERCENTILE_95"
                    perSeriesAligner   = "ALIGN_DELTA"
                  }
                  filter = "metric.type=\"run.googleapis.com/request_latencies\" resource.type=\"cloud_run_revision\" resource.label.\"service_name\"=\"rag-api\""
                }
              }
            }]
            yAxis = {
              scale = "LINEAR"
            }
          }
        }
        width = 24
        xPos  = 24
        }, {
        height = 16
        widget = {
          title = "Container instances (active vs idle)"
          xyChart = {
            chartOptions = {
              mode = "COLOR"
            }
            dataSets = [{
              minAlignmentPeriod = "60s"
              plotType           = "LINE"
              targetAxis         = "Y1"
              timeSeriesQuery = {
                timeSeriesFilter = {
                  aggregation = {
                    alignmentPeriod    = "60s"
                    crossSeriesReducer = "REDUCE_SUM"
                    groupByFields      = ["metric.label.\"state\"", "resource.label.\"service_name\""]
                    perSeriesAligner   = "ALIGN_MEAN"
                  }
                  filter = "metric.type=\"run.googleapis.com/container/instance_count\" resource.type=\"cloud_run_revision\""
                }
              }
            }]
            yAxis = {
              scale = "LINEAR"
            }
          }
        }
        width = 24
        yPos  = 16
        }, {
        height = 16
        widget = {
          title = "rag-api memory (p95)"
          xyChart = {
            chartOptions = {
              mode = "COLOR"
            }
            dataSets = [{
              minAlignmentPeriod = "60s"
              plotType           = "LINE"
              targetAxis         = "Y1"
              timeSeriesQuery = {
                timeSeriesFilter = {
                  aggregation = {
                    alignmentPeriod    = "60s"
                    crossSeriesReducer = "REDUCE_PERCENTILE_95"
                    perSeriesAligner   = "ALIGN_DELTA"
                  }
                  filter = "metric.type=\"run.googleapis.com/container/memory/utilizations\" resource.type=\"cloud_run_revision\" resource.label.\"service_name\"=\"rag-api\""
                }
              }
            }]
            yAxis = {
              scale = "LINEAR"
            }
          }
        }
        width = 24
        xPos  = 24
        yPos  = 16
        }, {
        height = 16
        widget = {
          title = "Refusals"
          xyChart = {
            chartOptions = {
              mode = "COLOR"
            }
            dataSets = [{
              minAlignmentPeriod = "60s"
              plotType           = "LINE"
              targetAxis         = "Y1"
              timeSeriesQuery = {
                timeSeriesFilter = {
                  aggregation = {
                    alignmentPeriod    = "60s"
                    crossSeriesReducer = "REDUCE_SUM"
                    perSeriesAligner   = "ALIGN_RATE"
                  }
                  filter = "metric.type=\"logging.googleapis.com/user/rag_refusals\" resource.type=\"cloud_run_revision\""
                }
              }
            }]
            yAxis = {
              scale = "LINEAR"
            }
          }
        }
        width = 24
        yPos  = 32
        }, {
        height = 16
        widget = {
          title = "Answer latency p95 (our code)"
          xyChart = {
            chartOptions = {
              mode = "COLOR"
            }
            dataSets = [{
              minAlignmentPeriod = "60s"
              plotType           = "LINE"
              targetAxis         = "Y1"
              timeSeriesQuery = {
                timeSeriesFilter = {
                  aggregation = {
                    alignmentPeriod    = "60s"
                    crossSeriesReducer = "REDUCE_PERCENTILE_95"
                    perSeriesAligner   = "ALIGN_DELTA"
                  }
                  filter = "metric.type=\"logging.googleapis.com/user/rag_latency_ms\" resource.type=\"cloud_run_revision\""
                }
              }
            }]
            yAxis = {
              scale = "LINEAR"
            }
          }
        }
        width = 24
        xPos  = 24
        yPos  = 32
        }, {
        height = 16
        widget = {
          title = "Thinking tokens p95"
          xyChart = {
            chartOptions = {
              mode = "COLOR"
            }
            dataSets = [{
              minAlignmentPeriod = "60s"
              plotType           = "LINE"
              targetAxis         = "Y1"
              timeSeriesQuery = {
                timeSeriesFilter = {
                  aggregation = {
                    alignmentPeriod    = "60s"
                    crossSeriesReducer = "REDUCE_PERCENTILE_95"
                    perSeriesAligner   = "ALIGN_DELTA"
                  }
                  filter = "metric.type=\"logging.googleapis.com/user/rag_thinking_tokens\" resource.type=\"cloud_run_revision\""
                }
              }
            }]
            yAxis = {
              scale = "LINEAR"
            }
          }
        }
        width = 24
        yPos  = 48
      }]
    }
    name = "projects/ict-textbook-rag-kr/dashboards/b68eaaf4-5934-4559-b08f-210234c5231d"
  })
  project = "ict-textbook-rag-kr"
}

# __generated__ by Terraform from "projects/ict-textbook-rag-kr/notificationChannels/18305091040156094277"
resource "google_monitoring_notification_channel" "email" {
  description  = null
  display_name = "Kethaka"
  enabled      = true
  force_delete = false
  labels = {
    email_address = var.alert_email
  }
  project     = "ict-textbook-rag-kr"
  type        = "email"
  user_labels = {}
}

# __generated__ by Terraform from "projects/ict-textbook-rag-kr/uptimeCheckConfigs/rag-ui-health-VK7pST0KJT4"
resource "google_monitoring_uptime_check_config" "ui_health" {
  checker_type       = "STATIC_IP_CHECKERS"
  display_name       = "rag-ui-health"
  log_check_failures = true
  period             = "900s"
  project            = "ict-textbook-rag-kr"
  selected_regions   = ["EUROPE", "ASIA_PACIFIC", "USA_VIRGINIA"]
  timeout            = "30s"
  user_labels        = {}
  content_matchers {
    content = "ok"
    matcher = "CONTAINS_STRING"
  }
  http_check {
    body                = null
    content_type        = null
    custom_content_type = null
    headers             = {}
    mask_headers        = false
    path                = "/_stcore/health"
    port                = 443
    request_method      = "GET"
    use_ssl             = true
    validate_ssl        = true
    accepted_response_status_codes {
      status_class = "STATUS_CLASS_2XX"
      status_value = 0
    }
  }
  monitored_resource {
    labels = {
      host       = "rag-ui-470567302584.asia-northeast1.run.app"
      project_id = "ict-textbook-rag-kr"
    }
    type = "uptime_url"
  }
}

# __generated__ by Terraform from "rag_rate_limited"
resource "google_logging_metric" "rag_rate_limited" {
  bucket_name      = null
  description      = "Questions blocked by the rate limit"
  disabled         = false
  filter           = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"rag-api\" AND jsonPayload.outcome=\"rate_limited\""
  label_extractors = {}
  name             = "rag_rate_limited"
  project          = "ict-textbook-rag-kr"
  value_extractor  = null
  metric_descriptor {
    display_name = null
    metric_kind  = "DELTA"
    unit         = "1"
    value_type   = "INT64"
  }
}

# __generated__ by Terraform from "rag_refusals"
resource "google_logging_metric" "rag_refusals" {
  bucket_name      = null
  description      = "Questions refused by the RAG API"
  disabled         = false
  filter           = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"rag-api\" AND jsonPayload.outcome=\"refused\""
  label_extractors = {}
  name             = "rag_refusals"
  project          = "ict-textbook-rag-kr"
  value_extractor  = null
  metric_descriptor {
    display_name = null
    metric_kind  = "DELTA"
    unit         = "1"
    value_type   = "INT64"
  }
}

# __generated__ by Terraform from "projects/ict-textbook-rag-kr/alertPolicies/9632546279257615516"
resource "google_monitoring_alert_policy" "api_errors" {
  combiner              = "OR"
  display_name          = "rag-api errors"
  enabled               = true
    notification_channels = [google_monitoring_notification_channel.email.name]
  project               = "ict-textbook-rag-kr"
  severity              = null
  user_labels           = {}
  alert_strategy {
    auto_close           = "86400s"
    notification_prompts = ["OPENED"]
  }
  conditions {
    display_name = "Cloud Run Revision - logging/user/rag_errors"
    condition_threshold {
      comparison              = "COMPARISON_GT"
      denominator_filter      = null
      duration                = "60s"
      evaluation_missing_data = null
      filter                  = "resource.type = \"cloud_run_revision\" AND metric.type = \"logging.googleapis.com/user/rag_errors\""
      threshold_value         = 0
      aggregations {
        alignment_period     = "300s"
        cross_series_reducer = null
        group_by_fields      = []
        per_series_aligner   = "ALIGN_SUM"
      }
      trigger {
        count   = 1
        percent = 0
      }
    }
  }
  documentation {
    content   = "The RAG API returned an error. Check Logs Explorer: jsonPayload.outcome=\"error\""
    mime_type = "text/markdown"
    subject   = null
  }
}

# __generated__ by Terraform from "projects/ict-textbook-rag-kr/alertPolicies/5556033287869065265"
resource "google_monitoring_alert_policy" "ui_uptime_failing" {
  combiner              = "OR"
  display_name          = "rag-ui-health uptime failure"
  enabled               = true
  notification_channels = [google_monitoring_notification_channel.email.name]
  project               = "ict-textbook-rag-kr"
  severity              = null
  user_labels           = {}
  conditions {
    display_name = "Failure of uptime check_id rag-ui-health-VK7pST0KJT4"
    condition_threshold {
      comparison              = "COMPARISON_GT"
      denominator_filter      = null
      duration                = "60s"
      evaluation_missing_data = null
      filter                  = "metric.type=\"monitoring.googleapis.com/uptime_check/check_passed\" AND metric.label.check_id=\"rag-ui-health-VK7pST0KJT4\" AND resource.type=\"uptime_url\""
      threshold_value         = 1
      aggregations {
        alignment_period     = "1200s"
        cross_series_reducer = "REDUCE_COUNT_FALSE"
        group_by_fields      = ["resource.label.*"]
        per_series_aligner   = "ALIGN_NEXT_OLDER"
      }
      trigger {
        count   = 1
        percent = 0
      }
    }
  }
}

# __generated__ by Terraform from "rag_errors"
resource "google_logging_metric" "rag_errors" {
  bucket_name      = null
  description      = "Questions that failed with an error"
  disabled         = false
  filter           = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"rag-api\" AND jsonPayload.outcome=\"error\""
  label_extractors = {}
  name             = "rag_errors"
  project          = "ict-textbook-rag-kr"
  value_extractor  = null
  metric_descriptor {
    display_name = null
    metric_kind  = "DELTA"
    unit         = "1"
    value_type   = "INT64"
  }
}

# __generated__ by Terraform from "rag_latency_ms"
resource "google_logging_metric" "rag_latency_ms" {
  bucket_name      = null
  description      = null
  disabled         = false
  filter           = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"rag-api\" AND jsonPayload.event=\"ask\" AND jsonPayload.outcome=\"answered\""
  label_extractors = {}
  name             = "rag_latency_ms"
  project          = "ict-textbook-rag-kr"
  value_extractor  = "EXTRACT(jsonPayload.latency_ms)"
  bucket_options {
    exponential_buckets {
      growth_factor      = 1.5
      num_finite_buckets = 20
      scale              = 100
    }
  }
  metric_descriptor {
    display_name = null
    metric_kind  = "DELTA"
    unit         = "ms"
    value_type   = "DISTRIBUTION"
  }
}

# __generated__ by Terraform from "projects/ict-textbook-rag-kr/alertPolicies/4954838308171452027"
resource "google_monitoring_alert_policy" "api_slow_answers" {
  combiner              = "OR"
  display_name          = "rag-api slow answers"
  enabled               = true
  notification_channels = [google_monitoring_notification_channel.email.name]
  project               = "ict-textbook-rag-kr"
  severity              = null
  user_labels           = {}
  alert_strategy {
    auto_close           = null
    notification_prompts = ["OPENED"]
  }
  conditions {
    display_name = "Cloud Run Revision - logging/user/rag_latency_ms"
    condition_threshold {
      comparison              = "COMPARISON_GT"
      denominator_filter      = null
      duration                = "0s"
      evaluation_missing_data = null
      filter                  = "resource.type = \"cloud_run_revision\" AND metric.type = \"logging.googleapis.com/user/rag_latency_ms\""
      threshold_value         = 15000
      aggregations {
        alignment_period     = "900s"
        cross_series_reducer = null
        group_by_fields      = []
        per_series_aligner   = "ALIGN_PERCENTILE_95"
      }
      trigger {
        count   = 1
        percent = 0
      }
    }
  }
  documentation {
    content   = "Answers are slow. In Logs Explorer filter jsonPayload.latency_ms>15000 and compare retrieval_ms vs generate_ms."
    mime_type = "text/markdown"
    subject   = null
  }
}

# __generated__ by Terraform from "rag_thinking_tokens"
resource "google_logging_metric" "rag_thinking_tokens" {
  bucket_name      = null
  description      = null
  disabled         = false
  filter           = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"rag-api\" AND jsonPayload.event=\"ask\" AND jsonPayload.outcome=\"answered\""
  label_extractors = {}
  name             = "rag_thinking_tokens"
  project          = "ict-textbook-rag-kr"
  value_extractor  = "EXTRACT(jsonPayload.thinking_tokens)"
  bucket_options {
    exponential_buckets {
      growth_factor      = 1.5
      num_finite_buckets = 20
      scale              = 50
    }
  }
  metric_descriptor {
    display_name = null
    metric_kind  = "DELTA"
    unit         = "1"
    value_type   = "DISTRIBUTION"
  }
}
