# Slurm Efficiency Analyzer

Analyzes Slurm job efficiency from sacct data and generates an HTML report.
Identifies jobs wasting CPU or memory resources.

## What it detects

- CPU efficiency below 50% (allocated CPUs not fully used)
- Memory efficiency below 30% (requested far more than used)
- Failed and timed-out jobs

## Usage

Export sacct data from your cluster:

    sacct -u username --format=JobID,JobName,User,State,CPUTime,TotalCPU,ReqMem,MaxRSS,Elapsed,NNodes,NCPUs -P > jobs.csv

Run the analyzer:

    python3 analyzer.py jobs.csv

Open the report:

    open report.html

## Demo

Generate realistic simulated data (respecting sacct invariants: CPUTime = Elapsed x NCPUs,
TotalCPU <= CPUTime, MaxRSS <= ReqMem) and test locally:

    python3 generate_sample_data.py
    python3 analyzer.py sample_sacct.csv

## Environment

- Python 3.10+
- No external dependencies (stdlib only)
