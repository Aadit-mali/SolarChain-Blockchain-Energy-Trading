import random
import pandas as pd
import matplotlib.pyplot as plt

# ------------------------------
# CONFIGURATION
# ------------------------------

NUM_PRODUCERS = 3
NUM_CONSUMERS = 5
TIME_SLOTS = 24  # 24 hours
BASE_PRICE = 5   # wei per kWh (initial reference)

# ------------------------------
# SIMULATE SOLAR GENERATION
# ------------------------------

def simulate_generation():
    data = []
    for hour in range(TIME_SLOTS):
        for producer in range(1, NUM_PRODUCERS + 1):
            
            # More generation during daylight (6am to 6pm)
            if 6 <= hour <= 18:
                energy = random.randint(5, 20)
            else:
                energy = random.randint(0, 3)
            
            data.append({
                "hour": hour,
                "producer_id": producer,
                "energy_generated_kWh": energy
            })
    
    return pd.DataFrame(data)

# ------------------------------
# SIMULATE CONSUMER DEMAND
# ------------------------------

def simulate_demand():
    data = []
    for hour in range(TIME_SLOTS):
        for consumer in range(1, NUM_CONSUMERS + 1):
            
            # Peak demand in evening (6pm to 10pm)
            if 18 <= hour <= 22:
                demand = random.randint(5, 15)
            else:
                demand = random.randint(2, 8)
            
            data.append({
                "hour": hour,
                "consumer_id": consumer,
                "energy_demand_kWh": demand
            })
    
    return pd.DataFrame(data)

# ------------------------------
# DEMAND SPIKE SIMULATION
# ------------------------------

def simulate_demand_spike(demand_df):
    spike_hour = random.randint(18, 22)
    demand_df.loc[demand_df["hour"] == spike_hour, "energy_demand_kWh"] *= 2
    print(f"\n⚡ Demand spike simulated at hour {spike_hour}\n")
    return demand_df

# ------------------------------
# PRICE SIMULATION (OPTIONAL)
# ------------------------------

def dynamic_price(total_supply, total_demand):
    if total_supply == 0:
        return BASE_PRICE * 2
    ratio = total_demand / total_supply
    price = BASE_PRICE * ratio
    return round(price, 2)

# ------------------------------
# MAIN EXECUTION
# ------------------------------

generation_df = simulate_generation()
demand_df = simulate_demand()

demand_df = simulate_demand_spike(demand_df)

# Aggregate per hour
supply_per_hour = generation_df.groupby("hour")["energy_generated_kWh"].sum()
demand_per_hour = demand_df.groupby("hour")["energy_demand_kWh"].sum()

price_per_hour = []

for hour in range(TIME_SLOTS):
    supply = supply_per_hour[hour]
    demand = demand_per_hour[hour]
    price = dynamic_price(supply, demand)
    price_per_hour.append(price)

# ------------------------------
# VISUALIZATION
# ------------------------------

plt.figure(figsize=(12,6))
plt.plot(supply_per_hour, label="Total Supply (kWh)")
plt.plot(demand_per_hour, label="Total Demand (kWh)")
plt.plot(price_per_hour, label="Dynamic Price (wei)", linestyle="--")
plt.legend()
plt.title("Supply vs Demand vs Price")
plt.xlabel("Hour of Day")
plt.ylabel("Energy / Price")
plt.grid()
plt.show()

print("\nSample Generation Data:")
print(generation_df.head())

print("\nSample Demand Data:")
print(demand_df.head())