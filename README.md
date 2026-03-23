# Internet Path Analysis using RIPE Atlas Traceroute  
****Group 5 – Foundations of Networked Systems (WS2025)**  
University of Vienna**


---

## Project Overview
This project analyzes end-to-end and hop-by-hop network latency using
RIPE Atlas traceroute measurements. The goal is to understand how
round-trip time (RTT) accumulates across hops, identify high-latency
segments, and analyze latency variability and tail behavior.

---

## Dataset
- Source: RIPE Atlas Traceroute Measurements
https://atlas.ripe.net/probes/6334/anchor

- Measurement type: ICMP traceroute
https://data-store.ripe.net/datasets/atlas-daily-dumps/2025-12-31/

- Fields used:
  - hop index
  - RTT statistics (average, median, min, max)
  - timestamp
- Data period: December 2025

---

## Methodology
1. **Data Collection**
   - Traceroute data collected from RIPE Atlas probes.
   https://data-store.ripe.net/datasets/atlas-daily-dumps/2025-12-31/

2. **Preprocessing**
   - Parsing raw traceroute results
   - Cleaning invalid or missing hops
   - Aggregating RTT values per hop

3. **Enrichment**
   - ASN and path-level enrichment (optional)
   - Aggregation of hop-based statistics

4. **Storage**
   - Processed data indexed into Elasticsearch

5. **Visualization**
   - Dashboards created using Kibana (ELK Stack)

---

## Visual Analysis (Dashboards)
The following analyses were implemented in Kibana:

1. **RTT vs Hop Index**
   - Shows cumulative latency growth across hops

2. **Average RTT per Hop (Top Hops)**
   - Identifies hops contributing most to latency

3. **RTT over Time**
   - Temporal behavior of RTT (average and median)

4. **RTT Distribution per Hop (Heatmap)**
   - Distribution of RTT values across hops

5. **RTT Variability per Hop**
   - Standard deviation of RTT per hop

6. **Tail Latency (95th Percentile)**
   - Analysis of worst-case latency behavior

---

## Technologies Used
- Python (data parsing and aggregation)
- Elasticsearch
- Logstash
- Kibana (ELK Stack)
- Docker & Docker Compose
- RIPE Atlas APIs

---

## How to Run
1. Start the ELK stack:

   docker-compose up -d

2. Run data processing scripts:

   python parser_clean.py

   python parser_agg.py

3. Access Kibana:

   http://localhost:5601




**Repository Structure**


├── sample_dump.json


├── parser_clean.py

├── parser_agg.py

├── parser_path.py

├── asn_enrich.py

├── pipeline.conf

├── docker-compose.yml

├── figures/

├── report/

└── README.md

**Authors**

Group 5 – University of Vienna  
Ali Akbar Mohammadi (a12249534@unet.univie.ac.at)  
Muhammad Ijaz Hussain (a12349082@unet.univie.ac.at)


**Acknowledgments**

We thank RIPE NCC for providing the RIPE Atlas measurement platform
and open-access datasets.