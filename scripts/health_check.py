import json
import sys, os, asyncio

# Ensure project root on sys.path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from hkpc_platform.api.api_gateway import app  # noqa: E402

async def run_checks():
    from httpx import ASGITransport, AsyncClient

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        print("Running in-process health & metrics checks (ASGI)...")

        health = await client.get('/health')
        print('--- /health status code:', health.status_code)
        try:
            print(json.dumps(health.json(), indent=2))
        except Exception as e:
            print('Failed to parse health JSON:', e)

        metrics = await client.get('/metrics')
        print('\n--- /metrics head (first 25 lines) ---')
        for line in metrics.text.splitlines()[:25]:
            print(line)

    print('\nHealth check script completed.')

if __name__ == '__main__':
    asyncio.run(run_checks())
