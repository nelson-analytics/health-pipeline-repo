terraform {
  required_version = ">= 1.4"
}
provider "aws" {
  region = var.aws_region
}

variable "aws_region" { default = "us-east-1" }
