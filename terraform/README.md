# Terraform deployment (AWS)

## What this stack provisions
- Networking: VPC + 2 public subnets + internet gateway.
- Security: dedicated security groups for ALB and ECS service.
- Compute: ECS cluster + Fargate service.
- Edge: Application Load Balancer.
- Logs: CloudWatch Log Group.

## Usage
```bash
terraform init
terraform plan -var="container_image=<account>.dkr.ecr.<region>.amazonaws.com/agentic-soar:latest"
terraform apply -var="container_image=<account>.dkr.ecr.<region>.amazonaws.com/agentic-soar:latest"
```

## Notes
- Configure runtime secrets (API_KEY, OPENAI_API_KEY) via ECS task definition env vars or AWS Secrets Manager.
- For production finance/industrial workloads, prefer private subnets + NAT + WAF + IAM boundaries.

