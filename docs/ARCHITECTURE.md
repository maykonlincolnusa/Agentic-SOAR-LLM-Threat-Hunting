# System Architecture

## Core capabilities
- Alert ingestion from IDS/SIEM/EDR via secure API.
- MITRE ATT&CK mapping for tactics/techniques classification.
- Context retrieval using LlamaIndex over internal security knowledge.
- Investigation reasoning using LangChain + LLM.
- Automated playbook recommendation for SOC analysts.

## Component design
- `main.py`: FastAPI entrypoint and API-key gate.
- `orchestrator.py`: execution pipeline coordinator.
- `mitre.py`: ATT&CK candidate mapping engine.
- `knowledge.py`: retrieval layer with LlamaIndex and fallback mode.
- `investigator.py`: LangChain investigation agent with deterministic fallback.
- `playbooks.py`: scoring and ranking of response playbooks.

## Data flow
1. IDS sends webhook alert.
2. API validates key and schema.
3. Orchestrator enriches with MITRE mapping.
4. Retrieval fetches relevant security context.
5. Investigation agent creates triage finding.
6. Playbook engine suggests response actions.
7. API returns structured investigation report.

## Security controls
- API key authentication by default.
- Structured logs for auditability.
- Deterministic fallback path when LLM unavailable.
- Recommended production controls:
  - Secrets Manager for credentials.
  - Private subnets + WAF.
  - Human approval for destructive actions.

