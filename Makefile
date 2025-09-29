PY=python

mode?=finance

run-core:
	PLATFORM_MODE=${mode} $(PY) api/api_gateway.py

demo:
	bash scripts/run_finance_demo.sh

test:
	$(PY) -m pytest tests/

install:
	pip install -r requirements.txt

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

.PHONY: run-core demo test install clean