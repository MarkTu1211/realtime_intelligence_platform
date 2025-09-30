import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fastapi.testclient import TestClient
from hkpc_platform.api.api_gateway import app

def test_recent_events():
    client = TestClient(app)
    # 先注入事件
    r = client.post('/api/ingest/simple?domain=finance&entity=DEMOCOIN&value=101&field=price')
    assert r.status_code == 200
    # 查询最近事件
    r2 = client.get('/api/features/finance/DEMOCOIN/recent?limit=5')
    assert r2.status_code == 200
    data = r2.json()
    assert 'events' in data and len(data['events']) > 0

def test_reset_and_simulate():
    client = TestClient(app)
    # 批量模拟
    r = client.post('/api/admin/simulate?domain=finance&entity=DEMOCOIN&count=5')
    assert r.status_code == 200
    # 重置
    r2 = client.post('/api/admin/reset?entity=DEMOCOIN')
    assert r2.status_code == 200
    # 查询事件应为空
    r3 = client.get('/api/features/finance/DEMOCOIN/recent?limit=5')
    assert r3.status_code == 200
    data = r3.json()
    assert data['count'] == 0

if __name__ == '__main__':
    test_recent_events()
    test_reset_and_simulate()
    print('✅ Admin endpoints tests passed!')
