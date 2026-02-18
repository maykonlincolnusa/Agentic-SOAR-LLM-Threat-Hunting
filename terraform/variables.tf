variable "project_name" {
  type        = string
  description = "Project identifier."
  default     = "agentic-soar"
}

variable "environment" {
  type        = string
  description = "Environment name."
  default     = "prod"
}

variable "aws_region" {
  type        = string
  description = "AWS region."
  default     = "us-east-1"
}

variable "vpc_cidr" {
  type        = string
  default     = "10.42.0.0/16"
}

variable "public_subnet_cidr_a" {
  type        = string
  default     = "10.42.1.0/24"
}

variable "public_subnet_cidr_b" {
  type        = string
  default     = "10.42.2.0/24"
}

variable "container_image" {
  type        = string
  description = "Container image URI (ECR recommended)."
}

variable "container_port" {
  type        = number
  default     = 8000
}

variable "desired_count" {
  type    = number
  default = 2
}

