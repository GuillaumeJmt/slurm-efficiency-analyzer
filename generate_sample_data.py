"""
*** SYNTHETIC / DEMO ONLY - not real cluster data. ***
Generate realistic simulated sacct data for testing.
Values respect sacct invariants:
  - CPUTime = Elapsed * NCPUs
  - TotalCPU <= CPUTime   (CPU efficiency in [0.30, 0.98])
  - MaxRSS  <= ReqMem     (memory ratio in [0.10, 0.95])
Deterministic (fixed seed) so the committed CSV is reproducible.
Times are emitted in sacct format (D-HH:MM:SS).
"""
import csv
import random

random.seed(42)

JOB_NAMES = ["gaussian", "gromacs", "python_ml", "nwchem"]


def dhms(seconds):
    d = seconds // 86400
    h = (seconds % 86400) // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{d}-{h:02d}:{m:02d}:{s:02d}" if d > 0 else f"{h:02d}:{m:02d}:{s:02d}"


jobs = []
for i in range(1, 51):
    state = random.choice(["COMPLETED", "COMPLETED", "COMPLETED", "FAILED", "TIMEOUT"])
    ncpus = random.randint(4, 32)
    nnodes = random.randint(1, 4)
    elapsed_s = random.randint(600, 86399)            # 10 min .. ~24 h
    cpu_time_s = elapsed_s * ncpus                     # invariant
    total_cpu_s = int(cpu_time_s * random.uniform(0.30, 0.98))  # <= CPUTime
    req_mem_gb = random.randint(8, 128)
    max_rss_gb = max(1, int(req_mem_gb * random.uniform(0.10, 0.95)))  # <= ReqMem
    jobs.append({
        "JobID": str(i),
        "JobName": random.choice(JOB_NAMES),
        "User": "researcher",
        "State": state,
        "CPUTime": dhms(cpu_time_s),
        "TotalCPU": dhms(total_cpu_s),
        "ReqMem": f"{req_mem_gb}Gn",
        "MaxRSS": f"{max_rss_gb}G",
        "Elapsed": dhms(elapsed_s),
        "NNodes": str(nnodes),
        "NCPUs": str(ncpus),
    })

with open("sample_sacct.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=jobs[0].keys(), delimiter="|")
    writer.writeheader()
    writer.writerows(jobs)

print(f"Generated {len(jobs)} jobs in sample_sacct.csv")
