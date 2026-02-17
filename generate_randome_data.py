import csv
import random
from datetime import datetime, timedelta
import os

# Define headers
headers = [
    "Last Name", "First Name", "Date of Birth", "Record Type", "E-App Number",
    "Exchange ID", "Client App ID", "Member Count", "Group Number", "Account Number",
    "Status", "Product Type", "Plan Name", "Source", "APTC",
    "Renewal Indicator", "Coverage Effective Date", "Paid To Date", "Termed",
    "Producer Name", "Nine Digit Producer Number", "Client Address 1", "Client Address 2",
    "City", "State", "Zip Code", "Client's Primary Phone", "Email"
]

# Sample data for random generation
last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
first_names = ["John", "Mary", "Robert", "Patricia", "Michael", "Jennifer", "William", "Linda", "David", "Barbara"]
record_types = ["Individual", "Group", "Family"]
exchange_ids = ["EX001", "EX002", "EX003", "EX004"]
product_types = ["HMO", "PPO", "EPO", "POS"]
plan_names = ["Bronze Plan", "Silver Plan", "Gold Plan", "Platinum Plan"]
sources = ["Online", "Broker", "Direct", "Agent"]
statuses = ["Active", "Pending", "Terminated", "On Hold"]
cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia", "San Antonio", "San Diego"]
states = ["NY", "CA", "IL", "TX", "AZ", "PA", "TX", "CA"]
renewal_indicators = ["Yes", "No", "Pending"]

def generate_random_date(start_year=1960, end_year=2005):
    """Generate random date of birth"""
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    random_date = start + timedelta(days=random.randint(0, (end - start).days))
    return random_date.strftime("%m/%d/%Y")

def generate_phone():
    """Generate random phone number"""
    return f"({random.randint(200, 999)}) {random.randint(200, 999)}-{random.randint(1000, 9999)}"

def generate_email(first_name, last_name):
    """Generate random email"""
    domains = ["gmail.com", "yahoo.com", "outlook.com", "example.com"]
    return f"{first_name.lower()}.{last_name.lower()}@{random.choice(domains)}"

def generate_record():
    """Generate a single insurance record"""
    last_name = random.choice(last_names)
    first_name = random.choice(first_names)
    
    record = {
        "Last Name": last_name,
        "First Name": first_name,
        "Date of Birth": generate_random_date(),
        "Record Type": random.choice(record_types),
        "E-App Number": f"EAPP{random.randint(100000, 999999)}",
        "Exchange ID": random.choice(exchange_ids),
        "Client App ID": f"CAP{random.randint(10000, 99999)}",
        "Member Count": random.randint(1, 5),
        "Group Number": f"GRP{random.randint(1000, 9999)}",
        "Account Number": f"ACC{random.randint(100000, 999999)}",
        "Status": random.choice(statuses),
        "Product Type": random.choice(product_types),
        "Plan Name": random.choice(plan_names),
        "Source": random.choice(sources),
        "APTC": round(random.uniform(0, 500), 2),
        "Renewal Indicator": random.choice(renewal_indicators),
        "Coverage Effective Date": (datetime.now() - timedelta(days=random.randint(0, 365))).strftime("%m/%d/%Y"),
        "Paid To Date": (datetime.now() - timedelta(days=random.randint(0, 30))).strftime("%m/%d/%Y"),
        "Termed": random.choice(["Yes", "No"]),
        "Producer Name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "Nine Digit Producer Number": f"{random.randint(100000000, 999999999)}",
        "Client Address 1": f"{random.randint(1, 9999)} Main St",
        "Client Address 2": random.choice(["Apt 1A", "Suite 100", "Floor 2", ""]),
        "City": random.choice(cities),
        "State": random.choice(states),
        "Zip Code": f"{random.randint(10000, 99999)}",
        "Client's Primary Phone": generate_phone(),
        "Email": generate_email(first_name, last_name)
    }
    
    return record

# Create output directory if it doesn't exist
output_dir = "files/input_files"
os.makedirs(output_dir, exist_ok=True)

# Generate 18 random records
records = [generate_record() for _ in range(18)]

# Write to CSV file
output_file = os.path.join(output_dir, "data1.csv")
with open(output_file, mode='w', newline='', encoding='utf-8') as file:
    writer = csv.DictWriter(file, fieldnames=headers)
    writer.writeheader()
    writer.writerows(records)

print(f"Successfully generated {len(records)} insurance records")
print(f"Data saved to: {output_file}")
