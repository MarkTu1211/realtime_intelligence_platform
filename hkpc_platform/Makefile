PY=python

mode?=finance

run-core:
	PLATFORM_MODE=$(mode) $(PY) api/api_gateway.py

run-finance:
	PLATFORM_MODE=finance $(PY) api/api_gateway.py

run-industrial:
	PLATFORM_MODE=industrial $(PY) api/api_gateway.py

run-robotics:
	PLATFORM_MODE=robotics $(PY) api/api_gateway.py

run-energy:
	PLATFORM_MODE=energy $(PY) api/api_gateway.py

run-security:
	PLATFORM_MODE=security $(PY) api/api_gateway.py

run-full:
	PLATFORM_MODE=full $(PY) api/api_gateway.py

demo:
	bash scripts/run_finance_demo.sh

replay:
	bash scripts/replay_example.sh

test:
	$(PY) -m pytest tests/

install:
	pip install -r requirements.txt

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -name "*.pyc" -delete

.PHONY: run-core run-finance run-industrial run-robotics run-energy run-security run-full demo replay test install clean