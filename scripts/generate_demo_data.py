#!/usr/bin/env python3
"""Generate demo data for various domains"""

import json
import time
import random
import sys
from pathlib import Path

def generate_finance_data(count=100):
    """Generate sample finance data"""
    data = []
    base_price = 45000.0
    
    for i in range(count):
        # Random walk price
        change = random.gauss(0, 500)
        base_price += change
        base_price = max(base_price, 1000)  # floor price
        
        timestamp = int(time.time() * 1000) + (i * 1000)  # 1 second intervals
        
        data.append({
            "timestamp": timestamp,
            "symbol": "BTCUSDT",
            "price": round(base_price, 2),
            "volume": random.randint(100, 2000),
            "source": "demo_generator"
        })
    
    return data

def generate_iot_data(device_count=5, readings_per_device=50):
    """Generate sample IoT sensor data"""
    data = []
    
    for device_id in range(1, device_count + 1):
        base_temp = 25.0
        base_vibration = 2.0
        
        for reading in range(readings_per_device):
            # Gradual temperature increase with noise
            temp_trend = reading * 0.2
            temp_noise = random.gauss(0, 2)
            current_temp = base_temp + temp_trend + temp_noise
            
            # Vibration with occasional spikes
            vib_base = base_vibration + random.gauss(0, 0.3)
            if random.random() < 0.1:  # 10% spike chance
                vib_base += random.uniform(2, 5)
            
            timestamp = int(time.time() * 1000) + (reading * 2000)  # 2 second intervals
            
            data.append({
                "timestamp": timestamp,
                "device_id": f"device_{device_id:03d}",
                "temp_c": round(current_temp, 1),
                "vibration_rms": round(vib_base, 2),
                "pressure_bar": round(random.uniform(1.0, 3.0), 2),
                "source": "iot_simulator"
            })
    
    return data

def generate_security_data(event_count=200):
    """Generate sample security events"""
    data = []
    
    users = [f"user_{i:03d}" for i in range(1, 21)]  # 20 users
    ip_addresses = [f"192.168.1.{i}" for i in range(10, 250)]
    
    for i in range(event_count):
        event_type = random.choice(["login_attempt", "auth_success", "auth_failed", "suspicious_activity"])
        user = random.choice(users)
        ip = random.choice(ip_addresses)
        
        timestamp = int(time.time() * 1000) + (i * 5000)  # 5 second intervals
        
        event_data = {
            "timestamp": timestamp,
            "event_type": event_type,
            "user_id": user,
            "ip_address": ip,
            "source": "security_monitor"
        }
        
        # Add specific fields based on event type
        if event_type == "suspicious_activity":
            event_data["threat_level"] = random.choice(["low", "medium", "high"])
            event_data["details"] = random.choice([
                "Multiple failed logins",
                "Unusual access pattern", 
                "Geolocation anomaly"
            ])
        
        data.append(event_data)
    
    return data

def save_data_to_file(data, domain, output_dir="demo_data"):
    """Save generated data to JSON file"""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    filename = output_path / f"{domain}_demo_data.json"
    
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"✅ Generated {len(data)} {domain} records → {filename}")

def main():
    """Generate demo data for all domains"""
    print("🎲 Generating demo data for all domains...")
    
    # Generate data for each domain
    domains = {
        "finance": lambda: generate_finance_data(100),
        "iot": lambda: generate_iot_data(3, 60),
        "security": lambda: generate_security_data(150)
    }
    
    for domain, generator in domains.items():
        try:
            data = generator()
            save_data_to_file(data, domain)
        except Exception as e:
            print(f"❌ Error generating {domain} data: {e}")
    
    print("\n📈 Demo data generation completed!")
    print("💡 Use this data to test ingestion and replay functionality")

if __name__ == "__main__":
    main()