# Operations Runbook

## Local run
```bash
cp .env.example .env
docker compose up --build
```

## Health check
```bash
curl http://localhost:8000/health
```

## Ingest test alert
```bash
curl -X POST "http://localhost:8000/v1/alerts/ingest" \
  -H "Content-Type: application/json" \
  -H "x-api-key: change-me" \
  -d @sample_alert.json
```

## Production checklist
- Rotate API keys and LLM secrets.
- Restrict source IPs for ingestion endpoint.
- Define SOC severity-to-SLA mapping.
- Enable centralized log retention and SIEM forwarding.
- Test playbooks quarterly with purple-team simulations.

