"""
slurm-efficiency-analyzer
Reads sacct CSV export and generates an HTML efficiency report.

Usage:
    python3 analyzer.py sample_sacct.csv
"""

import sys
import csv
import re
from datetime import datetime

def parse_memory(mem_str):
    """Convert memory string like 16Gn or 8192M to GB float."""
    mem_str = mem_str.strip()
    if not mem_str or mem_str == "0":
        return 0.0
    match = re.match(r"([\d.]+)([KMGT]?)[nc]?", mem_str)
    if not match:
        return 0.0
    value = float(match.group(1))
    unit = match.group(2)
    units = {"K": 1/1024/1024, "M": 1/1024, "G": 1.0, "T": 1024.0}
    return value * units.get(unit, 1.0)

def parse_time_to_seconds(time_str):
    """Convert HH:MM:SS or D-HH:MM:SS to seconds."""
    time_str = time_str.strip()
    if not time_str or time_str == "0":
        return 0
    try:
        if "-" in time_str:
            days, rest = time_str.split("-")
            parts = rest.split(":")
            return int(days)*86400 + int(parts[0])*3600 + int(parts[1])*60 + int(parts[2])
        parts = time_str.split(":")
        return int(parts[0])*3600 + int(parts[1])*60 + int(parts[2])
    except (ValueError, IndexError):
        return 0

def analyze(filepath):
    """Read CSV and compute efficiency metrics."""
    jobs = []
    with open(filepath) as f:
        reader = csv.DictReader(f, delimiter="|")
        for row in reader:
            cpu_time = parse_time_to_seconds(row.get("CPUTime", "0"))
            total_cpu = parse_time_to_seconds(row.get("TotalCPU", "0"))
            req_mem_raw = row.get("ReqMem", "0")
            req_mem = parse_memory(req_mem_raw)
            ncpus = int(row.get("NCPUs", "1") or 1)
            # ReqMem suffix 'c' = per-CPU; 'n' or none = per-node total
            if req_mem_raw.strip().endswith("c"):
                req_mem *= ncpus
            max_rss = parse_memory(row.get("MaxRSS", "0"))

            cpu_eff = min(total_cpu / cpu_time * 100, 100.0) if cpu_time > 0 else 0
            mem_eff = min(max_rss / req_mem * 100, 100.0) if req_mem > 0 else 0

            jobs.append({
                "JobID": row.get("JobID", ""),
                "JobName": row.get("JobName", ""),
                "State": row.get("State", ""),
                "CPUEff": round(cpu_eff, 1),
                "MemEff": round(mem_eff, 1),
                "ReqMemGB": round(req_mem, 1),
                "MaxRSSGB": round(max_rss, 1),
                "Elapsed": row.get("Elapsed", ""),
                "NCPUs": row.get("NCPUs", ""),
            })
    return jobs

def generate_html(jobs, output="report.html"):
    """Generate HTML report with embedded charts."""
    completed = [j for j in jobs if j["State"] == "COMPLETED"]
    failed = [j for j in jobs if j["State"] == "FAILED"]
    timeout = [j for j in jobs if j["State"] == "TIMEOUT"]

    avg_cpu_eff = round(sum(j["CPUEff"] for j in completed) / len(completed), 1) if completed else 0
    avg_mem_eff = round(sum(j["MemEff"] for j in completed) / len(completed), 1) if completed else 0

    low_cpu = [j for j in completed if j["CPUEff"] < 50]
    low_mem = [j for j in completed if j["MemEff"] < 30]

    rows = ""
    for j in jobs:
        cpu_color = "#e74c3c" if j["CPUEff"] < 50 else "#27ae60"
        mem_color = "#e74c3c" if j["MemEff"] < 30 else "#27ae60"
        rows += f"""
        <tr>
            <td>{j['JobID']}</td>
            <td>{j['JobName']}</td>
            <td>{j['State']}</td>
            <td>{j['NCPUs']}</td>
            <td style="color:{cpu_color};font-weight:500">{j['CPUEff']}%</td>
            <td>{j['ReqMemGB']} GB</td>
            <td>{j['MaxRSSGB']} GB</td>
            <td style="color:{mem_color};font-weight:500">{j['MemEff']}%</td>
            <td>{j['Elapsed']}</td>
        </tr>"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Slurm Efficiency Report</title>
<style>
  body {{ font-family: -apple-system, sans-serif; margin: 2rem; color: #333; }}
  h1 {{ font-size: 1.5rem; font-weight: 500; margin-bottom: 0.25rem; }}
  .subtitle {{ color: #666; font-size: 0.9rem; margin-bottom: 2rem; }}
  .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin-bottom: 2rem; }}
  .card {{ background: #f8f9fa; border-radius: 8px; padding: 1rem; text-align: center; }}
  .card .num {{ font-size: 2rem; font-weight: 500; }}
  .card .lbl {{ font-size: 0.8rem; color: #666; margin-top: 0.25rem; }}
  .warn {{ background: #fff3cd; border-left: 3px solid #f39c12; padding: 0.75rem 1rem; border-radius: 4px; margin-bottom: 1.5rem; }}
  .demo-banner {{ background: #fdecea; border-left: 3px solid #e74c3c; color: #922; padding: 0.6rem 1rem; border-radius: 4px; margin-bottom: 1.5rem; font-size: 0.85rem; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
  th {{ background: #f1f3f4; padding: 0.5rem 0.75rem; text-align: left; font-weight: 500; }}
  td {{ padding: 0.4rem 0.75rem; border-bottom: 1px solid #eee; }}
  tr:hover {{ background: #f8f9fa; }}
</style>
</head>
<body>
<h1>Slurm Efficiency Report</h1>
<div class="demo-banner"><strong>Synthetic / demo data</strong> — generated by generate_sample_data.py, not measured on a production cluster.</div>
<div class="subtitle">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')} | {len(jobs)} jobs analyzed</div>

<div class="grid">
  <div class="card"><div class="num">{len(jobs)}</div><div class="lbl">Total jobs</div></div>
  <div class="card"><div class="num" style="color:#27ae60">{len(completed)}</div><div class="lbl">Completed</div></div>
  <div class="card"><div class="num" style="color:#e74c3c">{len(failed)+len(timeout)}</div><div class="lbl">Failed/Timeout</div></div>
  <div class="card"><div class="num">{avg_cpu_eff}%</div><div class="lbl">Avg CPU efficiency</div></div>
</div>

<div class="warn">
  {len(low_cpu)} jobs with CPU efficiency &lt; 50% —
  {len(low_mem)} jobs with memory efficiency &lt; 30%
</div>

<table>
<thead>
  <tr>
    <th>JobID</th><th>Name</th><th>State</th><th>CPUs</th>
    <th>CPU Eff.</th><th>ReqMem</th><th>MaxRSS</th><th>Mem Eff.</th><th>Elapsed</th>
  </tr>
</thead>
<tbody>{rows}</tbody>
</table>
</body>
</html>"""

    with open(output, "w") as f:
        f.write(html)
    print(f"Report saved: {output}")
    return output

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 analyzer.py <sacct_csv>")
        sys.exit(1)

    filepath = sys.argv[1]
    print(f"Analyzing: {filepath}")
    jobs = analyze(filepath)
    print(f"Loaded {len(jobs)} jobs")
    generate_html(jobs)
