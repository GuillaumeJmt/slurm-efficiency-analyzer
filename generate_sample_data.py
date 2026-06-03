"""
Generate realistic simulated sacct data for testing.
"""
import csv
import random

jobs = [
    {"JobID": str(i), "JobName": random.choice(["gaussian", "gromacs", "python_ml", "nwchem"]),
     "User": "researcher",
     "State": random.choice(["COMPLETED", "COMPLETED", "COMPLETED", "FAILED", "TIMEOUT"]),
     "CPUTime": str(random.randint(100, 5000)),
     "TotalCPU": str(random.randint(50, 4800)),
     "ReqMem": str(random.randint(8, 128)) + "Gn",
     "MaxRSS": str(random.randint(1, 80)) + "G",
     "Elapsed": f"{random.randint(0,23):02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d}",
     "NNodes": str(random.randint(1, 4)),
     "NCPUs": str(random.randint(4, 32))}
    for i in range(1, 51)
]

with open("sample_sacct.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=jobs[0].keys(), delimiter="|")
    writer.writeheader()
    writer.writerows(jobs)

print(f"Generated {len(jobs)} jobs in sample_sacct.csv")
