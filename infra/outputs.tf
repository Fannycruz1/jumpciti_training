output "site_url" {
  description = "Public URL for the deployed app (front end and /api/* both served from here)."
  value       = "https://${aws_cloudfront_distribution.this.domain_name}"
}

output "distribution_id" {
  description = "CloudFront distribution ID — needed to invalidate the cache after a redeploy."
  value       = aws_cloudfront_distribution.this.id
}

output "frontend_bucket_name" {
  description = "S3 bucket holding the built frontend."
  value       = aws_s3_bucket.frontend.id
}

output "lambda_function_name" {
  description = "Name of the deployed Lambda function running the API."
  value       = aws_lambda_function.api.function_name
}
