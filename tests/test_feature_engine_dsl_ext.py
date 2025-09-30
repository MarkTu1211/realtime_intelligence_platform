import sys, os, time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.registry_loader import FeatureDefinition
from core.feature_engine import SlidingWindowFeatureEngine
from core.envelope import wrap_event

def test_ema_and_rolling_sum():
    defs = [
        FeatureDefinition(name='ema_3_price', domain='finance', entity='symbol', window='5m', agg='ema_3(price)'),
        FeatureDefinition(name='rolling_sum_2_price', domain='finance', entity='symbol', window='5m', agg='rolling_sum_2(price)')
    ]
    engine = SlidingWindowFeatureEngine(defs)
    prices = [100, 102, 98, 105]
    for p in prices:
        event = wrap_event('test', 'finance', 'DEMOCOIN', 'price_update', {'price': p})
        engine.add_event(event)
        time.sleep(0.01)
    feats = engine.get_features('DEMOCOIN', 'finance')
    print('EMA:', feats.get('ema_3_price'))
    print('RollingSum:', feats.get('rolling_sum_2_price'))
    assert abs(feats.get('ema_3_price') - prices[-1]) < 10  # Should be close to last price
    assert feats.get('rolling_sum_2_price') == sum(prices[-2:])

if __name__ == '__main__':
    test_ema_and_rolling_sum()
    print('✅ DSL extension tests passed!')
