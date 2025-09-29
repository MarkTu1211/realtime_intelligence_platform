import asyncio
import random
import time
import json
from core.envelope import wrap_event

async def simulate_iot_device(device_id: str, duration_sec: int = 300):
    """Simulate IoT device sending temperature and vibration data"""
    print(f"Starting IoT simulation for device {device_id}")
    
    # Simulate gradual temperature rise and vibration changes
    base_temp = 25.0
    base_vibration = 2.0
    
    for i in range(duration_sec):
        # Temperature with gradual increase and noise
        temp_trend = i * 0.1  # gradual rise
        temp_noise = random.uniform(-2, 2)
        current_temp = base_temp + temp_trend + temp_noise
        
        # Vibration with occasional spikes
        vibration_base = base_vibration + random.uniform(-0.5, 0.5)
        if random.random() < 0.05:  # 5% chance of vibration spike
            vibration_base += random.uniform(3, 8)
        
        # Create events
        temp_event = wrap_event(
            source="iot_simulator",
            domain="iot",
            entity=device_id,
            event_type="temperature_reading",
            data={
                "temp_c": round(current_temp, 2),
                "sensor_id": f"{device_id}_temp",
                "location": "workshop_floor_1"
            }
        )
        
        vib_event = wrap_event(
            source="iot_simulator",
            domain="iot",
            entity=device_id,
            event_type="vibration_reading",
            data={
                "vibration_rms": round(vibration_base, 2),
                "sensor_id": f"{device_id}_vib",
                "axis": "xyz_combined"
            }
        )
        
        # Print events (in real system would send to Kafka)
        print(f"[{time.strftime('%H:%M:%S')}] {device_id}: temp={current_temp:.1f}°C, vib={vibration_base:.1f}")
        
        # TODO: Send to Kafka instead of print
        # producer.send("iot_events", temp_event.to_json())
        # producer.send("iot_events", vib_event.to_json())
        
        await asyncio.sleep(1)

async def main():
    """Run multiple device simulations"""
    devices = ["dev_001", "dev_002", "dev_003"]
    tasks = []
    
    for device_id in devices:
        task = asyncio.create_task(simulate_iot_device(device_id, 60))
        tasks.append(task)
    
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())