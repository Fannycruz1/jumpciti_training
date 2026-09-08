terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.4"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }

  # This bucket must exist before `terraform init` — create it by hand once:
  #   aws s3api create-bucket --bucket fannycruz-bankapp-tfstate --region us-east-1
  #   aws s3api put-bucket-versioning --bucket fannycruz-bankapp-tfstate \
  #     --versioning-configuration Status=Enabled
  #   aws s3api put-bucket-encryption --bucket fannycruz-bankapp-tfstate \
  #     --server-side-encryption-configuration \
  #     '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'
  backend "s3" {
    bucket       = "fannycruz-bankapp-tfstate"
    key          = "bankapp/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}
