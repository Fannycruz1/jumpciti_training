# Requires build.sh to have staged main.py, service.py, repo.py, db.py, models.py,
# auth.py, security.py, and lambda_handler.py (plus installed dependencies) into
# build/lambda before `terraform apply`.
data "archive_file" "lambda_zip" {
  type        = "zip"
  source_dir  = "${path.module}/build/lambda"
  output_path = "${path.module}/build/lambda.zip"
}

# Declared explicitly (rather than left to auto-create) so retention is bounded
# and `terraform destroy` cleans the log group up with everything else.
resource "aws_cloudwatch_log_group" "lambda" {
  name              = "/aws/lambda/${var.project_name}-api"
  retention_in_days = 14
}

resource "aws_lambda_function" "api" {
  function_name = "${var.project_name}-api"
  role          = var.lambda_execution_role_arn
  handler       = "lambda_handler.handler"
  runtime       = "python3.12"
  architectures = ["arm64"]
  memory_size   = 512
  timeout       = 30

  filename         = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256

  environment {
    variables = {
      MONGODB_URI = var.mongodb_uri
      JWT_SECRET  = var.jwt_secret

      # CloudFront serves the site and proxies /api/* to this Lambda, so the
      # session cookie is same-site over https — lax is enough, and secure
      # keeps it off any plain-http request.
      COOKIE_SECURE   = "true"
      COOKIE_SAMESITE = "lax"
    }
  }

  depends_on = [aws_cloudwatch_log_group.lambda]
}

# IAM-authenticated so it can't be invoked directly — only CloudFront (via OAC + the
# permission below) can call it. The distribution's /api/* behavior is the only front door.
resource "aws_lambda_function_url" "api" {
  function_name      = aws_lambda_function.api.function_name
  authorization_type = "AWS_IAM"
}

resource "aws_lambda_permission" "cloudfront_invoke" {
  statement_id        = "AllowCloudFrontInvokeFunctionUrl"
  action              = "lambda:InvokeFunctionUrl"
  function_name       = aws_lambda_function.api.function_name
  principal           = "cloudfront.amazonaws.com"
  source_arn          = aws_cloudfront_distribution.this.arn
  function_url_auth_type = "AWS_IAM"
}
