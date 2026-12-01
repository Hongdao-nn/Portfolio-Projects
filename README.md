# Data Analytics & Engineering Portfolio

Welcome to my portfolio! This repository showcases a collection of end-to-end projects demonstrating my skills in **Data Analytics, SQL, Python, Business Intelligence (Power BI)**, and **Machine Learning/Statistical Modeling**.

Each project is structured to solve real-world business challenges—ranging from supply chain optimization and customer segmentation to workforce transition modeling.

---

## Projects Overview

Here is a summary of the projects included in this repository:

| Project | Domain | Tech Stack | Key Analytics Methods |
| :--- | :--- | :--- | :--- |
| [FMCG Demand Forecasting & Replenishment Risk](./fmcg-forecast-core) | FMCG / Supply Chain | Python, XGBoost, Pandas, Matplotlib | 28-Day Demand Forecasting, Expanding-Window CV, Supply Stress Testing |
| [Logistics & SLA Performance](file:///d:/GITHUB_PROJECT/Portfolio-Projects/Global-Superstore-Logistics-Project) | Supply Chain / Retail | SQL Server, Power BI, PDF Reporting | ETL, SLA Compliance, Cost-Priority Optimization |
| [E-commerce Customer & Retention Analysis](file:///d:/GITHUB_PROJECT/Portfolio-Projects/Olist_Project) | E-commerce Marketplace | PostgreSQL, Python, Pandas, Seaborn | RFM Segmentation, Cohort Retention Analysis |
| [AI Impact on Tech Workforce Dashboard](file:///d:/GITHUB_PROJECT/Portfolio-Projects/WORKBANK-Data-Tech-Project) | HR Tech / Labor Market | Python, Streamlit, Scikit-Learn, Plotly | K-Means Clustering, Jaccard Similarity Index |
| [Secure Messenger Cryptography App](file:///d:/GITHUB_PROJECT/Portfolio-Projects/Secure-Messenger-Project) | Cyber Security (Side Project) | HTML, CSS, JavaScript, Firebase | Cryptographic simulation (AES-256, DH Key Exchange) |

---

## Deep Dive Into Projects

### 0. FMCG Demand Forecasting & Replenishment Risk Core
* **Goal**: Forecast 28-day SKU-level demand across 100 high-volume Foods items (public Walmart M5 dataset) and translate forecasts into replenishment priorities and supply disruption stress tests.
* **Key Results**:
  * **Leakage-Free Forecasting**: Engineered lag-28+ and rolling features with 3-fold expanding-window CV and a 28-day holdout, reducing holdout MAE by **16.10%** (`5.68` -> `4.77`) and bias to `-0.04%` versus the lag-28 baseline.
  * **Inventory Decisioning & Stress Test**: Flagged `45` stockout-risk SKUs (`$4,496.38` simulated sales value at risk) and quantified resilience under a `-20%` inbound disruption (`+$386.52` incremental risk, `4` newly exposed SKUs).
* **Tech Stack**: Python, XGBoost, Pandas, Scikit-Learn, Matplotlib.
* **Go to Project**: [fmcg-forecast-core](./fmcg-forecast-core)

### 1. Supply Chain & Logistics SLA Optimization
* **Goal**: Analyze logistics performance and evaluate Service Level Agreement (SLA) compliance to identify bottlenecks and optimize shipping costs.
* **Architecture**: 
  * **SQL Server**: Built clean views (`clean_sales`, `logistics_performance`) to handle NULLs, anomalous values, and compute shipping lag.
  * **Power BI**: Created an interactive dashboard visualizing SLA completion rate, late shipping distribution, and shipping cost vs. order priority.
* **Business Insights**: Identified key geographic regions causing shipping delays and correlated high-cost carrier modes with low-priority orders.
* **Go to Project**: [Global-Superstore-Logistics-Project](file:///d:/GITHUB_PROJECT/Portfolio-Projects/Global-Superstore-Logistics-Project)

### 2. E-commerce Customer Lifetime Value & Retention Analysis (Olist Brazil)
* **Goal**: Analyze a massive e-commerce dataset containing 100k+ orders to evaluate business growth, customer behavior, and logistics impact.
* **Key Analyses**:
  * **RFM Segmentation**: Classified customers into segments based on Recency, Frequency, and Monetary metrics.
  * **Cohort Retention**: Monitored customer re-purchase behavior across monthly cohorts.
  * **SLA Delay Impact**: Proved that late deliveries lead to a massive drop in customer review scores (from 4.3 to 1.5 out of 5.0).
* **Tech Stack**: PostgreSQL (CTEs, Window Functions), Python (Pandas, Seaborn, Matplotlib for data visualization).
* **Go to Project**: [Olist_Project](file:///d:/GITHUB_PROJECT/Portfolio-Projects/Olist_Project)

### 3. AI Impact on Tech Workforce & Career Transition Modeling
* **Goal**: Quantify the automation risk of AI on tech and data jobs and suggest optimal transition pathways for workers in Vietnam.
* **Key Features**:
  * **K-Means Clustering**: Segmented ONET work tasks into 4 risk levels (Safe, Stable, At-Risk, Alarm) based on automation potential and required skills.
  * **Jaccard Similarity**: Calculated a Transition Readiness Score (TRS) to map skill overlaps between different career paths.
  * **Streamlit App**: Deployed a fully interactive dashboard showing dynamic simulations of AI capability growth rates.
* **Go to Project**: [WORKBANK-Data-Tech-Project](file:///d:/GITHUB_PROJECT/Portfolio-Projects/WORKBANK-Data-Tech-Project)

### 4. Secure Messenger Cryptography Simulation (Software Engineering Side-Project)
* **Goal**: Built an interactive web chat simulating End-to-End Encryption (E2EE) and cyberattack scenarios to demonstrate cryptography principles.
* **Tech Stack**: Pure HTML/CSS/JS frontend, Firebase Realtime Database.
* **Go to Project**: [Secure-Messenger-Project](file:///d:/GITHUB_PROJECT/Portfolio-Projects/Secure-Messenger-Project)

---

## Tech Stack & Core Competencies

* **Languages**: SQL (PostgreSQL, SQL Server), Python (Pandas, NumPy, Scikit-Learn, XGBoost, Plotly, Streamlit), HTML/CSS/JavaScript
* **Data Visualization / BI**: Power BI Desktop, Seaborn, Matplotlib
* **Methodologies**: Demand Forecasting (Time-Series ML), Supply Risk Simulation, RFM Analysis, Cohort Retention, Database Modeling (ERD), Machine Learning (Clustering, Distance Metrics), ETL Pipelines

---
*Feel free to browse through the directories to explore the source code, SQL scripts, and analytical dashboards!*