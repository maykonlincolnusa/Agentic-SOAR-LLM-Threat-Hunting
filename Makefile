.PHONY: run test

run:
	uvicorn agentic_soar.main:app --host 0.0.0.0 --port 8000 --reload

test:
	pytest -q

