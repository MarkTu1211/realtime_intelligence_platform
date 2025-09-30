import asyncio
import random
import time
import json
from hkpc_platform.core.envelope import wrap_event

DEVICES = [f"dev_{i:03d}" for i in range(10)]

async def simulate_device(device_id: str, output_file=None):
    """Simulate IoT device telemetry data"""
    
    # Base values for realistic simulation
    base_temp = 45.0 + random.uniform(-5, 5)
    base_vibration = 2.5 + random.uniform(-0.5, 0.5) 
    base_power = 10.0 + random.uniform(-2, 2)
    
    while True:
        # Add some noise and occasional spikes
        temp_noise = random.gauss(0, 1.2)
        vib_noise = random.gauss(0, 0.3)
        power_noise = random.gauss(0, 0.8)
        
        # Occasional anomalies (5% chance)
        if random.random() < 0.05:
            temp_noise += random.uniform(10, 20)  # Temperature spike
            vib_noise += random.uniform(3, 8)     # Vibration spike
            power_noise += random.uniform(5, 12)  # Power spike
        
        temp_c = max(0, base_temp + temp_noise)
        vibration_rms = max(0, base_vibration + vib_noise)
        power_kw = max(0, base_power + power_noise)
        
        # Determine if this is anomalous
        is_anomaly = (temp_c > base_temp + 15 or 
                     vibration_rms > base_vibration + 5 or
                     power_kw > base_power + 10)
        
        # Create event
        event_data = {
            "ts": int(time.time() * 1000),
            "temp_c": round(temp_c, 1),
            "vibration_rms": round(vibration_rms, 2),
            "power_kw": round(power_kw, 1),
            "is_anomaly": is_anomaly,
            "error_code": None if not is_anomaly else f"E{random.randint(100,999)}",
            "good_units": random.randint(8, 12) if not is_anomaly else random.randint(2, 6),
            "energy_kwh": round(power_kw * (60/3600), 3)  # Energy per minute
        }
        
        event = wrap_event(
            source="iot_simulator",
            domain="iot", 
            entity_type="device",
            entity_id=device_id,
            data=event_data
        )
        
        if output_file:
            with open(output_file, 'a') as f:
                f.write(json.dumps(event_data) + "\n")
        else:
            print(f"[{device_id}] Temp: {temp_c:.1f}°C, Vib: {vibration_rms:.2f}, Power: {power_kw:.1f}kW, Anomaly: {is_anomaly}")
        
        # Sleep for realistic interval
        await asyncio.sleep(random.uniform(2, 8))

async def main():
    """Run multiple device simulators concurrently"""
    print("Starting IoT device simulator...")
    print(f"Simulating {len(DEVICES)} devices")
    
    # Create tasks for all devices
    tasks = []
    for device in DEVICES:
        task = asyncio.create_task(simulate_device(device))
        tasks.append(task)
    
    try:
        # Run all simulators concurrently
        await asyncio.gather(*tasks)
    except KeyboardInterrupt:
        print("\nShutting down IoT simulator...")
        for task in tasks:
            task.cancel()

if __name__ == "__main__":
    asyncio.run(main())