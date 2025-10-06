resource "aws_s3_bucket" "data_bucket" {
  bucket = var.bucket_name
  acl    = "private"
  force_destroy = true
  versioning { enabled = true }
}

resource "aws_kinesis_stream" "ingest_stream" {
  name        = "health-ingest-stream"
  shard_count = 2
}

data "aws_iam_policy_document" "glue_assume" {
  statement { actions = ["sts:AssumeRole"] principals { type = "Service" identifiers = ["glue.amazonaws.com"] } }
}

resource "aws_iam_role" "glue_role" {
  name = "health-glue-role"
  assume_role_policy = data.aws_iam_policy_document.glue_assume.json
}
