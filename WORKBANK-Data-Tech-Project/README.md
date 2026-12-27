# AI Impact Analysis & Career Transition Recommender for IT/Data Workforce

This project provides an interactive web-based dashboard simulating and quantifying the impact of Artificial Intelligence (AI) on the Information Technology (IT) and Data science labor market. Using **K-Means clustering** on raw task statements from the **O*NET database (US)**, combined with survey statistics and mathematical projection models, the application suggests optimal career transition pathways for tech workers in Vietnam.

*Note: For the Vietnamese version of this document, please see below.*

---

## Core Features

### 1. Risk Mapping & Workforce Distribution (O*NET Baseline)
* **K-Means Task Clustering**: Clusters occupational tasks into 4 risk zones (**Safe, Stable, At-Risk, Alarm**) based on 6 multidimensional indices: automation potential, human preference for automation, technical expertise requirements, task uncertainty, communication intensity, and average wages.
* **Experience Distribution**: Visualizes the seniority distribution (Junior, Mid, Senior) of the current IT workforce.

### 2. Human Defense Shield & Automation Barriers
* **Automation Motivation vs. Non-Technical Barriers**: Explores workers' willingness to delegate tasks to AI compared to critical human defenses: task uncertainty (involved ambiguity) and interpersonal communication requirements.
* **Verification Deficit Trap**: Highlights the behavioral risk of Junior workers over-relying on Large Language Models (LLMs)—stifling skill growth—compared to Senior workers who use AI as a productivity multiplier.
* **Defense Shield Visuals**: Includes custom plots demonstrating the automation resilience of core skill clusters (colored in a clean, elegant **deep forest** theme).

### 3. AI Growth Modeling & Risk Projection (Vietnam Focus)
* **AI Capability Projections**: Simulates the exponential growth rate of AI capabilities in the US ($g_{US} = 24.1\%$) and Vietnam ($g_{VN} = 20.0\%$), accounting for differences in National AI Readiness Indexes ($K_{Readiness} \approx 67.9\%$).
* **Outsourcing Vulnerability**: Analyzes the macro-economic risk of Vietnam's dependency on foreign foundation LLMs under outsourcing business models.

### 4. Optimal Career Transition Recommender
* **Transition Readiness Score (TRS)**: Quantifies the skill overlap between a worker's current role ($S_{source}$) and target role ($S_{target}$), calculating:
  $$TRS = 100\% - \text{Re-skilling Burden}$$
* **Curriculum Breakdown**: Segments the target role's skills into **easy complementary tasks** (short learning curve) and **critical tasks** (requiring intensive retraining) to avoid career transition discouragement.
* **Policy Recommendations**: Outlines macro-level strategies for shifting Vietnam's IT value chain and upgrading national workforce adaptability shields.

---

## Mathematical Models & Methodology

### 1. Jaccard Skill Similarity Index
Measures the intersection of skills between the source role ($S_{source}$) and target role ($S_{target}$):
$$J(S_{source}, S_{target}) = \frac{|S_{source} \cap S_{target}|}{|S_{source} \cup S_{target}|} \times 100\%$$

### 2. Vietnam AI Capability Growth Simulator
$$AI_{VN}(t) = AI_{US}(0) \times K_{Readiness} \times (1 + g_{VN} \times m)^n$$
* Where $n = t - 2025$.
* $m$ is the automation multiplier per K-Means task cluster ($m_{Alarm} = 1.5$, $m_{At-risk} = 1.2$, $m_{Stable} = 0.8$, $m_{Safe} = 0.5$).

### 3. Transition Constrained Optimization Filters
An optimal transition pathway is recommended if:
1. **Safety Improvement**: $AI_{target}(t) < AI_{source}(t)$ (the target job has lower automation risk).
2. **Income Retention**: $Wage_{target} \ge 85\% \times Wage_{source}$ (retains at least 85% of source wage).
3. **Skill Overlap**: $J(S_{source}, S_{target}) \ge 20\%$ (relaxed to 10% if no candidates are found).

---

## Project Structure

```text
├── BTCN.py                                   # Main Streamlit web application
├── Báo cáo phân tích tác động AI.pdf          # Full analytical report (Vietnamese)
├── data/
│   ├── task_statement_with_metadata.csv      # Raw O*NET task statement data
│   ├── expert_rated_technological_capability.csv # Expert-rated automation capabilities
│   ├── domain_worker_metadata.csv            # Survey data on workforce demographics
│   └── domain_worker_desires.csv             # Survey data on career transition preferences
├── README.md                                 # Project documentation (This file)
```

---

## How to Run the Dashboard

### 1. Install Dependencies
This project requires Python 3.10 or higher. Install the required libraries:
```bash
pip install -r requirements.txt
```

### 2. Run the Streamlit Application
Start the interactive dashboard locally:
```bash
streamlit run BTCN.py
```
The browser will automatically open the application at `http://localhost:8501`.

---

## License
This project is open-source under the MIT License.

---

<details>
<summary>Bản tiếng Việt (Vietnamese Version)</summary>

## PHÂN TÍCH TÁC ĐỘNG CỦA TRÍ TUỆ NHÂN TẠO ĐỐI VỚI LỰC LƯỢNG LAO ĐỘNG CÔNG NGHỆ VÀ DỮ LIỆU

Dự án này cung cấp một dashboard tương tác trực quan hóa và định lượng hóa tác động của trí tuệ nhân tạo (AI) đối với thị trường lao động ngành công nghệ thông tin (IT) và dữ liệu. Hệ thống sử dụng thuật toán phân cụm **K-Means** trên dữ liệu tác vụ gốc của **O*NET (Mỹ)** kết hợp với số liệu khảo sát thực tế và mô hình toán học dự báo sự phát triển công nghệ để đưa ra các gợi ý dịch chuyển nghề nghiệp tối ưu cho lao động Việt Nam.

### Tính năng chính:
1. Hiện trạng nhân sự & Bản đồ rủi ro: Phân cụm K-Means các tác vụ thành 4 vùng rủi ro (an toàn, ổn định, tiềm ẩn nguy cơ, báo động).
2. Tấm khiên phòng ngự con người: Trực quan rào cản phi kỹ thuật (mức độ bất định, tương tác liên nhân sự) và phân tích bẫy năng lực ở nhóm Junior.
3. Mô phỏng đà phát triển AI: Dự báo sự lệ thuộc công nghệ và rủi ro tác vụ tại Việt Nam theo thời gian.
4. Khuyến nghị dịch chuyển: Tính toán chỉ số tương đồng kỹ năng Jaccard và thiết lập TRS (Transition Readiness Score) giúp vạch ra lộ trình học tập tối ưu.

</details>
