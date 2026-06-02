# Real-Time Fraud Detection System using MLOps

**Author:** Hafiz Muhammad Qasim
**SAP ID:** 70145793
**Course:** Machine Learning Operations (MLOps) - 6th Semester

## Tech Stack
| Component | Tool |
|---|---|
| ML Model | Random Forest + Scikit-learn |
| Experiment Tracking | MLflow |
| API | FastAPI |
| Containerization | Docker |
| Orchestration | Kubernetes (Minikube) + ReplicaSet |
| Infrastructure as Code | Terraform |
| CI/CD | Jenkins |
| Monitoring | Prometheus + Grafana |

## Dataset
Real ULB Credit Card Fraud Dataset (Kaggle: mlg-ulb/creditcardfraud)
- 284,807 real European credit card transactions (September 2013)
- 492 confirmed fraud cases (0.173%)
- Features: Time, V1-V28 (PCA-transformed), Amount

## Quick Start
```bash
source venv/bin/activate
python src/train.py      # train model
uvicorn src.main:app --reload  # start API
