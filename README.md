# Agentic SOAR + LLM Threat Hunting

"AI-native SOC" platform for autonomous investigation of IDS alerts using:
- LangChain for LLM reasoning and analysis.
- LlamaIndex for knowledge context and retrieval.
- MITRE ATT&CK for tactical and technical mapping.
- Automated response playbook recommendation.

## Objective
Receive IDS alerts, enrich them with MITRE ATT&CK, investigate with an autonomous agent, and return an actionable SOC report.

## Architecture
```mermaid
flowchart LR
    IDS[IDS / SIEM / EDR] --> API[FastAPI Ingestion API]
    API --> ORCH[Threat Hunting Orchestrator]
    ORCH --> MITRE[MITRE Mapper]
    ORCH --> KB[LlamaIndex Knowledge Retriever]
    ORCH --> LLM[LangChain Investigation Agent]
    ORCH --> PB[Playbook Recommender]
    LLM --> RESP[Investigation Report]
    PB --> RESP
```

## Structure
```text
.
|- src/agentic_soar
|  |- main.py
|  |- orchestrator.py
|  |- investigator.py
|  |- knowledge.py
|  |- mitre.py
|  |- playbooks.py
|  |- models.py
|  |- config.py
|- data/
|  |- mitre_techniques.yml
|  |- playbooks.yml
|  |- knowledge/
|- terraform/
|  |- providers.tf
|  |- variables.tf
|  |- main.tf
|  |- outputs.tf
|- docs/
|  |- ARCHITECTURE.md
|  |- OPERATIONS.md
|- tests/
|- docker-compose.yml
|- Dockerfile
|- pyproject.toml
```

## Quickstart
1. Configure variables:
```bash
cp .env.example .env
```
2. Start locally:
```bash
docker compose up --build
```
3. Test the API:
```bash
curl -X POST "http://localhost:8000/v1/alerts/ingest" \
  -H "Content-Type: application/json" \
  -H "x-api-key: change-me" \
  -d '{
    "alert_id":"ids-2026-0001",
    "timestamp":"2026-02-18T14:10:00Z",
    "severity":"high",
    "event_type":"lateral_movement",
    "signature":"SMB brute force from workstation to server",
    "source_ip":"10.10.4.22",
    "destination_ip":"10.10.2.14",
    "raw_event":{"sensor":"suricata","count":47}
  }'
```

## Key features
- End-to-end automated investigation pipeline.
- MITRE ATT&CK mapping by technique and tactic.
- Analysis context using indexed knowledge base.
- Severity and ATT&CK-driven playbook suggestions.
- API ready for IDS, SIEM, or existing SOAR integration.
- Infrastructure as code with Terraform (AWS ECS/Fargate + ALB + CloudWatch).

## Terraform deployment
Files in `terraform/` provision:
- VPC and public subnets.
- Security group.
- ECS Cluster and ECS Service on Fargate.
- Application Load Balancer.
- CloudWatch Log Group.

Workflow:
```bash
cd terraform
terraform init
terraform plan -var="container_image=YOUR_ECR_IMAGE:tag"
terraform apply -var="container_image=YOUR_ECR_IMAGE:tag"
```

## Recommended enterprise roadmap
- Integrate STIX/TAXII for external threat intelligence.
- Connect with Splunk/Elastic/Sentinel for bi-directional collection.
- Add human-in-the-loop validation for auto-remediation.
- Persist cases in a transactional database with immutable audit trails.
