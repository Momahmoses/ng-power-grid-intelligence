import pandas as pd
import numpy as np
import os

DISCOS = [
    ("Eko DisCo", 6.4530, 3.3940, ["Lagos Island", "Lagos Mainland South"]),
    ("Ikeja DisCo", 6.5956, 3.3469, ["Ikeja", "Ikorodu", "Epe", "Badagry"]),
    ("Ibadan DisCo", 7.3775, 3.9470, ["Ibadan", "Oyo", "Osun", "Ogun East"]),
    ("Aba DisCo", 5.1060, 7.3670, ["Abia", "Imo"]),
    ("Benin DisCo", 6.3350, 5.6037, ["Edo", "Delta", "Ondo"]),
    ("Enugu DisCo", 6.4584, 7.5464, ["Enugu", "Anambra", "Ebonyi"]),
    ("Port Harcourt DisCo", 4.8156, 7.0498, ["Rivers", "Bayelsa"]),
    ("Jos DisCo", 9.9285, 8.8921, ["Plateau", "Nassarawa", "Benue"]),
    ("Kaduna DisCo", 10.5222, 7.4383, ["Kaduna", "Kebbi", "Sokoto", "Zamfara"]),
    ("Kano DisCo", 12.0022, 8.5920, ["Kano", "Katsina", "Jigawa"]),
    ("Abuja DisCo", 9.0765, 7.3986, ["Abuja FCT", "Niger", "Kogi"]),
    ("Yola DisCo", 9.2035, 12.4954, ["Adamawa", "Taraba", "Gombe"]),
]

STATES = [
    ("Lagos", 6.5244, 3.3792), ("Kano", 12.0022, 8.5920), ("Abuja FCT", 9.0765, 7.3986),
    ("Kaduna", 10.5222, 7.4383), ("Rivers", 4.8156, 7.0498), ("Oyo", 7.3775, 3.9470),
    ("Anambra", 6.2104, 6.9623), ("Borno", 11.8846, 13.1571), ("Delta", 5.5320, 5.8987),
    ("Edo", 6.3350, 5.6037), ("Plateau", 9.2182, 9.5179), ("Adamawa", 9.3265, 12.3984),
    ("Bauchi", 10.3158, 9.8442), ("Sokoto", 13.0059, 5.2476), ("Enugu", 6.4584, 7.5464),
    ("Imo", 5.4527, 7.0201), ("Niger", 10.0008, 5.5981), ("Kwara", 8.9669, 4.3873),
    ("Benue", 7.3369, 8.7404), ("Nassarawa", 8.4994, 8.1997),
]


def generate_outage_logs(n: int = 3000) -> pd.DataFrame:
    np.random.seed(42)
    records = []
    base_date = pd.Timestamp("2022-01-01")
    for i in range(n):
        disco = DISCOS[np.random.randint(len(DISCOS))]
        disco_name, dlat, dlon, coverage = disco
        state = coverage[np.random.randint(len(coverage))]
        cause = np.random.choice(
            ["Equipment Failure", "Load Shedding", "Vandalism", "Storm/Flood",
             "Transmission Fault", "Distribution Fault", "Billing Dispute"],
            p=[0.25, 0.30, 0.10, 0.12, 0.10, 0.08, 0.05]
        )
        duration = int(np.random.exponential(8))  # hours
        records.append({
            "outage_id": f"OUT-{i+1:05d}",
            "timestamp": base_date + pd.Timedelta(days=int(np.random.randint(730)),
                                                    hours=int(np.random.randint(24))),
            "disco": disco_name,
            "state": state,
            "lat": dlat + np.random.uniform(-0.5, 0.5),
            "lon": dlon + np.random.uniform(-0.5, 0.5),
            "cause": cause,
            "duration_hours": max(0.5, duration),
            "customers_affected": int(np.random.exponential(15000)),
            "mw_lost": round(np.random.exponential(25), 1),
            "severity": np.random.choice(["Minor", "Moderate", "Major"], p=[0.45, 0.35, 0.20]),
            "restored": np.random.choice([True, False], p=[0.88, 0.12]),
        })
    return pd.DataFrame(records)


def generate_power_supply_stats() -> pd.DataFrame:
    np.random.seed(42)
    records = []
    months = pd.date_range("2022-01-01", "2024-12-01", freq="MS")
    for state, slat, slon in STATES:
        for dt in months:
            records.append({
                "state": state, "lat": slat, "lon": slon,
                "month": dt,
                "avg_hours_per_day": round(np.random.uniform(2, 18), 1),
                "generation_mw": round(np.random.uniform(50, 2500), 0),
                "peak_demand_mw": round(np.random.uniform(200, 4000), 0),
                "t_d_losses_pct": round(np.random.uniform(20, 55), 1),
                "collection_efficiency_pct": round(np.random.uniform(40, 85), 1),
            })
    return pd.DataFrame(records)


def generate_renewable_sites() -> pd.DataFrame:
    np.random.seed(42)
    records = []
    for state, slat, slon in STATES:
        records.append({
            "state": state, "lat": slat + np.random.uniform(-0.3, 0.3),
            "lon": slon + np.random.uniform(-0.3, 0.3),
            "solar_irradiance_kwh_m2": round(np.random.uniform(4.5, 6.8), 2),
            "wind_speed_ms": round(np.random.uniform(2.0, 7.5), 2),
            "solar_potential_mw": round(np.random.uniform(50, 500), 0),
            "wind_potential_mw": round(np.random.uniform(10, 200), 0),
            "grid_distance_km": round(np.random.uniform(2, 80), 1),
            "suitability_score": round(np.random.uniform(0.3, 0.95), 3),
        })
    return pd.DataFrame(records)


def save_all(output_dir: str = "data"):
    os.makedirs(output_dir, exist_ok=True)
    generate_outage_logs().to_csv(f"{output_dir}/outage_logs.csv", index=False)
    generate_power_supply_stats().to_csv(f"{output_dir}/supply_stats.csv", index=False)
    generate_renewable_sites().to_csv(f"{output_dir}/renewable_sites.csv", index=False)
    print("Power grid data generated.")


if __name__ == "__main__":
    save_all()
