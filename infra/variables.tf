variable "project_name" {
  description = "Prefix applied to every resource name (bucket, Lambda function, IAM role, log group)."
  type        = string
  default     = "fannycruz-bankapp"
}

variable "aws_region" {
  description = "AWS region to deploy into. Match your Atlas cluster's region to keep API-to-DB latency low."
  type        = string
  default     = "us-east-1"
}

variable "mongodb_uri" {
  description = "MongoDB Atlas connection string (mongodb+srv://user:pass@cluster-host/...). Set via terraform.tfvars, never committed."
  type        = string
  sensitive   = true
}

variable "jwt_secret" {
  description = "Signing key for the API's JWT session cookies. Generate with `python3 -c \"import secrets; print(secrets.token_urlsafe(48))\"`. Set via terraform.tfvars, never committed. Changing it invalidates every issued token, logging all users out."
  type        = string
  sensitive   = true
}

variable "lambda_execution_role_arn" {
  description = "Pre-existing IAM role ARN for the Lambda function to assume. This account's IAM user cannot create roles (iam:CreateRole is denied), so a role provisioned by the training/sandbox environment must be reused instead."
  type        = string
}
