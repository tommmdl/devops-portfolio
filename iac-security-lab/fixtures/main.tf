# Static analysis fixture only. No plan or apply is needed.
resource "aws_s3_bucket_public_access_block" "demo" {
  bucket                  = "synthetic-example-only"
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
