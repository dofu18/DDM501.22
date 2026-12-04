# DDM501 Final Project: Fraud Detection System (Topic 5)

Plan 4 tuần kèm checklist. Áp dụng cho nhóm 3-4 người, dataset chính IEEE-CIS Fraud Detection, trình bày ở Session 10. Kế hoạch đã được đối chiếu lại theo `DDM501_Final_Project -full.docx`.

## 0. Kết luận đối chiếu

- Tài liệu môn yêu cầu 6 hạng mục: A-F, đúng với trọng số 40% cho phần Implementation.
- Topic 5 đúng yêu cầu: fraud real-time, imbalance, concept drift.
- Dataset hiện tại là **IEEE-CIS Fraud Detection** (competition Kaggle), không phải file `sample_submission.csv` làm dữ liệu huấn luyện.
- Dữ liệu huấn luyện gồm tối thiểu `train_transaction.csv`, `train_identity.csv`; test gồm `test_transaction.csv`, `test_identity.csv`. Các file phải join bằng `TransactionID`.
- Dữ liệu mẫu của Kaggle chỉ định hình submission: `sample_submission.csv` là template cột `TransactionID,isFraud`, không chứa đặc trưng hay nhãn.
- Competition yêu cầu join Kaggle trước khi tải. Không đưa raw data hoặc credentials vào Git.
- `test` của competition không có nhãn công khai; vì vậy test final nội bộ phải được tạo bằng split theo thời gian từ `train_transaction.csv`, không dùng competition test để đo AUPRC.
- Bài toán cần forecast-like temporal validation: không shuffle dữ liệu, không tạo feature dùng tương lai, không dùng thống kê toàn bộ tập train khi fit encoder/scaler.

---

## 1. Tổng quan

| Mục | Nội dung |
|---|---|
| Môn học | DDM501 – AI in Production |
| Thời lượng | 4 tuần (bắt đầu Session 5, trình bày Session 10) |
| Trọng số | 40% điểm môn |
| Bài toán | Chấm điểm rủi ro giao dịch thẻ real-time, phát hiện concept drift và retrain |
| Dataset chính | IEEE-CIS Fraud Detection: https://www.kaggle.com/competitions/ieee-fraud-detection (phải join competition trên Kaggle trước khi tải) |
| Dataset phụ (tùy chọn) | ULB Credit Card Fraud: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud |
| Model | LightGBM (chính), Logistic Regression (baseline), autoencoder (mở rộng) |
| Stack | FastAPI, Docker Compose, MLflow, Prometheus, Grafana, GitHub Actions, pytest |

### Trọng số rubric

| Hạng mục | Trọng số |
|---|---|
| A. Problem Definition & Requirements | 10% |
| B. System Design & Architecture | 15% |
| C. Implementation | 40% |
| D. Testing & CI/CD | 15% |
| E. Responsible AI | 10% |
| F. Documentation | 10% |

### Data contract bắt buộc

| Nội dung | Quy định |
|---|---|
| Nhãn | `isFraud` trong `train_transaction.csv`; 1 = fraud, 0 = hợp lệ |
| Khóa join | `TransactionID` |
| Thời gian tương đối | `TransactionDT`; chuyển thành split theo cutoff, không coi là random train/validation/test |
| Identity | Left join `train_identity.csv` hoặc `test_identity.csv` vào transaction data; phần lớn giao dịch có thể không có identity |
| Tập đánh giá cuối | Tách holdout thời gian từ dữ liệu train; competition test dùng cho submission/demo submission shape, không dùng để tính metric nhãn |
| File mẫu | `sample_submission.csv` chỉ dùng làm template output submission |
| Data volume | Khoảng 590K giao dịch train; nhiều cột ẩn danh `Vxxx` và Vesta feature; cảnh giác RAM, phải downcast và lưu Parquet |

---

## 2. Vai trò

| Vai | Người phụ trách | Trách nhiệm chính |
|---|---|---|
| 1. Data/ML | ______ | EDA, feature engineering, training, experiment, SHAP, fairness |
| 2. Serving/Backend | ______ | FastAPI, replayer, Docker, API tests |
| 3. MLOps/DevOps | ______ | MLflow, Prometheus/Grafana, alert, GitHub Actions, drift job |
| 4. QA/Docs | ______ | Problem definition, ARCHITECTURE, data tests, README, slides |

Nhóm 3 người: gộp vai 3 và vai 4. Mỗi người phải có commit có ý nghĩa, và `CONTRIBUTING.md` ghi rõ vai trò.

---

## 3. Success metrics (điền ở tuần 1)

| Tầng | Metric | Mục tiêu |
|---|---|---|
| Business | Chi phí fraud bỏ lọt so với chi phí từ chối nhầm (cost-based) | Giảm so với baseline |
| System | p95 latency của `/predict` | < 100 ms (điều chỉnh sau khi đo) |
| System | Throughput | ___ req/s |
| Model | PR-AUC/AUPRC (metric chính, không dùng accuracy) | Cao hơn Logistic Regression baseline trên cùng temporal holdout |
| Model | Recall tại precision cố định (ví dụ 80-90%) | Chốt precision cố định từ validation; báo cả recall và số lượng false positives |
| Model | Calibration | Có báo cáo calibration; không bắt buộc calibration service |
| MLOps | AUPRC trước và sau retrain drift | Không giảm đáng kể so với baseline/retrain gate đã cấu hình |

---

## 4. Checklist theo tuần

### Tuần 1: Nền móng và baseline

**Việc cần làm**
- [ ] Cả nhóm có tài khoản Kaggle và đã join competition IEEE-CIS
- [ ] Tạo repo, quy ước branching, `.gitignore`
- [ ] Khung CI đầu tiên (lint + pytest chạy được)
- [ ] Viết xong mục A: problem statement, use cases, success metrics, scope, constraints
- [ ] Tải data, merge `transaction` với `identity` bằng `TransactionID`
- [ ] Downcast dtype, lưu Parquet
- [ ] EDA: tỷ lệ fraud, phân phối theo thời gian, missing values, các cột quan trọng
- [ ] Định nghĩa split theo thời gian (train / val / test theo `TransactionDT`)
- [ ] Fit toàn bộ preprocessing/encoding chỉ trên tập train sớm nhất; không fit trên validation/test
- [ ] Ghi data contract, schema và cách xử lý thiếu cho từng nhóm cột
- [ ] Baseline Logistic Regression và LightGBM, log vào MLflow (AUPRC)
- [ ] Data quality tests (schema, tỷ lệ null, phân phối)
- [ ] Nháp `ARCHITECTURE.md` kèm diagram

**Xong khi**
- [ ] `docker compose up` chạy MLflow
- [ ] Có ít nhất 2 run baseline trong MLflow
- [ ] Split theo thời gian đã được ghi lại trong tài liệu

### Tuần 2: Model và serving

**Việc cần làm**
- [ ] Feature engineering: velocity theo `card1`, frequency encoding, email domain
- [ ] So sánh 3 chiến lược imbalance: `scale_pos_weight`, SMOTE, threshold tuning
- [ ] Chọn threshold theo cost
- [ ] Đăng ký model vào MLflow Model Registry
- [ ] FastAPI: `/predict`, `/predict/batch`, `/health`, `/metrics`
- [ ] Validation đầu vào bằng Pydantic
- [ ] Dockerfile và docker-compose (API + MLflow)
- [ ] Unit tests cho feature code
- [ ] Integration tests cho API endpoints
- [ ] Đo latency p50 / p95 của API

**Xong khi**
- [ ] Gọi API qua Swagger trả về fraud score
- [ ] CI xanh (lint, unit test, integration test)
- [ ] Có bảng so sánh các chiến lược imbalance

### Tuần 3: Monitoring, drift và CI/CD

**Việc cần làm**
- [ ] Prometheus metrics: số request, histogram latency, tỷ lệ dự đoán fraud, histogram score
- [ ] Grafana dashboard: latency, throughput, fraud rate, phân phối score, PSI
- [ ] Alert rules: latency cao, error rate cao, fraud rate tăng đột biến, PSI vượt ngưỡng
- [ ] Replayer: phát lại giao dịch theo thời gian vào API
- [ ] Job tính PSI theo cửa sổ thời gian
- [ ] Script retrain khi phát hiện drift, log vào MLflow
- [ ] Đo AUPRC trước và sau retrain
- [ ] CI/CD: build image, chạy test
- [ ] Model validation gate: AUPRC dưới ngưỡng thì CI fail
- [ ] Model validation tests (ví dụ: kiểm tra output range, hành vi trên sample cố định)
- [ ] Dùng holdout thời gian cố định để tránh retrain làm test leak

**Xong khi**
- [ ] Demo được vòng lặp: replay → dashboard thay đổi → alert → retrain → model mới
- [ ] Docker Compose chạy đủ API, MLflow, Prometheus, Grafana

### Tuần 4: Responsible AI, tài liệu, tổng duyệt

**Việc cần làm**
- [ ] SHAP global và local (`TreeExplainer`), chọn vài giao dịch để giải thích
- [ ] Fairness: false positive rate theo nhóm proxy (`ProductCD`, loại thẻ, vùng `addr`, device type)
- [ ] Viết phần privacy (PCI-DSS, dữ liệu đã bị che) và ethics (hậu quả false decline)
- [ ] Chốt bảng thực nghiệm: baseline vs LightGBM, các chiến lược imbalance, latency, mức phục hồi sau retrain
- [ ] `README.md`, `ARCHITECTURE.md`, `CONTRIBUTING.md`
- [ ] User guide: cách deploy, vận hành, xử lý sự cố
- [ ] Kiểm tra Swagger/OpenAPI
- [ ] Slides và kịch bản demo
- [ ] Tổng duyệt ít nhất 2 lần, có bấm giờ

**Xong khi**
- [ ] Người ngoài nhóm clone repo, làm theo README là chạy được
- [ ] Mọi thành viên đã tập phần nói và phần demo của mình

---

## 5. Checklist theo rubric (tự chấm trước khi nộp)

### A. Problem Definition & Requirements (10%)
- [ ] Problem statement có business context
- [ ] User requirements và use cases
- [ ] Success metrics ở 3 tầng: business, system, model
- [ ] Scope và constraints rõ ràng

### B. System Design & Architecture (15%)
- [ ] High-level architecture diagram
- [ ] Component design, mỗi component có trách nhiệm rõ
- [ ] Data flow diagram
- [ ] Giải thích lựa chọn technology stack
- [ ] Trade-off analysis: scalability, cost, complexity (ví dụ: GBDT vs autoencoder, replayer vs Kafka)

### C. Implementation (40%)

ML pipeline
- [ ] Data ingestion và preprocessing
- [ ] Feature engineering
- [ ] Training và evaluation với baseline và so sánh thực nghiệm
- [ ] Experiment tracking bằng MLflow

Deployment
- [ ] REST API serving
- [ ] Docker containerization
- [ ] Docker Compose multi-service

Monitoring
- [ ] Prometheus metrics collection
- [ ] Grafana dashboards
- [ ] Alerting rules

### D. Testing & CI/CD (15%)
- [ ] Unit tests cho core components
- [ ] Integration tests cho API endpoints
- [ ] Data quality tests
- [ ] Model validation tests
- [ ] GitHub Actions CI/CD pipeline

### E. Responsible AI (10%)
- [ ] Fairness analysis và bias detection
- [ ] Explainability (SHAP)
- [ ] Data privacy considerations
- [ ] Ethical implications discussion
- [ ] Chỉ dùng proxy nhóm có ý nghĩa và không đưa trực tiếp làm feature quyết định khi không có cơ sở; nêu hạn chế population

### F. Documentation (10%)
- [ ] README đầy đủ, có hướng dẫn setup
- [ ] API documentation (Swagger/OpenAPI)
- [ ] User guide cho deployment và vận hành

---

## 6. Checklist nộp bài

**GitHub repository**
- [ ] Repo public hoặc đã thêm giảng viên làm collaborator
- [ ] Mọi thành viên có commit có ý nghĩa
- [ ] Commit message rõ ràng, có branching hợp lý
- [ ] `.gitignore` loại bỏ data, model nặng, secrets

**File bắt buộc**
- [ ] `README.md`
- [ ] `ARCHITECTURE.md`
- [ ] `CONTRIBUTING.md` (vai trò và trách nhiệm từng thành viên)
- [ ] `requirements.txt`
- [ ] `Dockerfile` và `docker-compose.yml`
- [ ] `.github/workflows/`

**Presentation (15-20 phút + 10 phút Q&A)**
- [ ] Định dạng PowerPoint / Google Slides / Canva
- [ ] Live demo, mọi thành viên đều tham gia

---

## 7. Bố cục presentation

| Phần | Thời lượng | Nội dung |
|---|---|---|
| 1 | 3 phút | Bài toán và success metrics |
| 2 | 4 phút | Kiến trúc và trade-off |
| 3 | 5 phút | Pipeline và kết quả thực nghiệm |
| 4 | 5 phút | Live demo: replay, drift, alert, retrain |
| 5 | 2 phút | Responsible AI |
| 6 | 1 phút | Bài học và hướng phát triển |

**Checklist demo**
- [ ] Có bản video quay sẵn phòng khi demo live lỗi
- [ ] Docker image và data đã được chuẩn bị trước, không tải trong lúc demo
- [ ] Kịch bản demo có thứ tự và người phụ trách từng bước
- [ ] Đã chuẩn bị câu trả lời cho các câu hỏi dự kiến (vì sao split theo thời gian, vì sao AUPRC, vì sao chọn threshold này)

---

## 8. Phạm vi

| Nhóm | Hạng mục |
|---|---|
| **Bắt buộc** | IEEE-CIS, LightGBM, FastAPI, Docker Compose, MLflow, Prometheus/Grafana, replayer, PSI drift, CI/CD có model gate, SHAP, fairness theo nhóm proxy |
| **Làm nếu dư thời gian** | Dataset ULB làm baseline phụ, autoencoder, Optuna tuning |
| **Cắt ngay nếu trễ** | Kafka, feature store thật, Kubernetes |

### Ưu tiên kỹ thuật sau đối chiếu

1. LightGBM là baseline chính mạnh; Logistic Regression giữ làm baseline giải thích.
2. Ưu tiên `scale_pos_weight` và threshold tuning trước SMOTE. SMOTE chỉ chạy ở mẫu train nhỏ hoặc khi được đo tác dụng vì dữ liệu nhiều chiều và nặng.
3. Feature theo thời gian phải tránh leakage: velocity/frequency chỉ tính trên phần train trước thời điểm giao dịch. Demo có thể replayer theo `TransactionDT`.
4. Không dùng `TransactionID` làm feature.
5. Không dùng competition test để tính AUPRC hoặc điều chỉnh threshold. Submission chỉ tạo bằng đúng schema `TransactionID,isFraud`.
6. PSI là drift theo feature/input; label drift chỉ có thể đo khi nhãn phản hồi được thu thập. Retrain phải có holdout mới và model gate.

---

## 9. Rủi ro và cách xử lý

| Rủi ro | Cách xử lý |
|---|---|
| Random split gây leakage, AUPRC đẹp giả | Split theo thời gian từ tuần 1, ghi rõ trong báo cáo |
| Tràn RAM khi merge (khoảng 590K dòng, hàng trăm cột) | Downcast dtype và dùng Parquet ngay từ đầu |
| Drift không thấy rõ trên dữ liệu thật | Chọn các cửa sổ thời gian cách xa nhau. Nếu vẫn không rõ thì tiêm covariate shift có kiểm soát và nói rõ đó là mô phỏng |
| Dataset cần tài khoản Kaggle, có thể bị trễ | Join competition ngay ngày đầu tiên |
| Dồn việc vào tuần cuối | Mỗi cuối tuần có mốc "Xong khi", tuần 4 chỉ dành cho polish |
| Một thành viên không có commit | Phân việc theo vai ngay từ đầu, review PR chéo |

---

## 10. Cấu trúc repo đề xuất

```
fraud-detection-system/
├── README.md
├── ARCHITECTURE.md
├── CONTRIBUTING.md
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .gitignore
├── .github/workflows/ci.yml
├── data/                 # gitignored, chỉ chứa README hướng dẫn tải
├── notebooks/            # EDA
├── src/
│   ├── data/             # ingest, merge, split
│   ├── features/         # feature engineering
│   ├── training/         # train, evaluate, MLflow logging
│   ├── serving/          # FastAPI app
│   ├── monitoring/       # PSI, drift job
│   └── replayer/         # phát lại giao dịch theo thời gian
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── data_quality/
│   └── model_validation/
├── monitoring/
│   ├── prometheus.yml
│   ├── alert_rules.yml
│   └── grafana/dashboards/
└── docs/
```
