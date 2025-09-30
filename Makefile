PY=python

mode?=finance

run-core:
	PLATFORM_MODE=${mode} $(PY) api/api_gateway.py

dashboard:
	PLATFORM_MODE=${mode} $(PY) hkpc_platform/api/api_gateway.py

test-fast:
	$(PY) tests/test_feature_engine_dsl_ext.py
	$(PY) tests/test_admin_endpoints.py

demo:
	bash scripts/run_finance_demo.sh

test:
	$(PY) -m pytest tests/

install:
	pip install -r requirements.txt

run-platform:
	$(PY) run_platform.py --mode=$(mode)

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

.PHONY: run-core demo test install clean