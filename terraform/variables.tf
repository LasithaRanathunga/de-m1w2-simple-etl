variable "aws_region" {
  description = "AWS region used by the local environment"
  type        = string
  default     = "us-east-1"
}

variable "localstack_endpoint" {
  description = "LocalStack endpoint"
  type        = string
  default     = "http://localhost:4566"
}

variable "bucket_name" {
  description = "Name of the data lake S3 bucket"
  type        = string
  default     = "de-c1w2-data-lake"
}
