# 🚀 VN E-Wallet Data Analytics Pipeline

Một hệ thống dữ liệu toàn trình (End-to-End Data Pipeline) tự động thu thập tin tức, phân tích cảm xúc người dùng đối với các Ví điện tử tại Việt Nam (MoMo, VNPay, ZaloPay, ShopeePay, Viettel Money) và trực quan hóa qua Web Dashboard.

## 🌟 Kiến trúc Dự án (Architecture)
Dự án được xây dựng theo chuẩn Data Engineering hiện đại, chia làm 5 giai đoạn:
1. **Data Ingestion:** Cào dữ liệu tin tức hằng ngày.
2. **Data Lake:** Lưu trữ dữ liệu thô trên MinIO (S3-compatible).
3. **Data Warehouse (DuckDB):** Làm sạch tiền tệ, bóc tách thương hiệu và gán nhãn Mùa vụ (Lịch Âm).
4. **AI/ML Integration:** Sử dụng **PhoBERT** (Hugging Face) để chấm điểm cảm xúc (Sentiment Analysis) và **Meta Prophet** để dự báo xu hướng tương lai.
5. **Data Visualization:** Trình bày kết quả tương tác thời gian thực bằng **Streamlit**.

## 🛠️ Công nghệ sử dụng (Tech Stack)
* **Ngôn ngữ:** Python, SQL
* **Lưu trữ & Kho dữ liệu:** DuckDB, MinIO
* **Điều phối & Tự động hóa:** Apache Airflow
* **AI & Machine Learning:** HuggingFace (PhoBERT), Prophet
* **Trực quan hóa:** Streamlit, Plotly

## 📂 Cấu trúc thư mục (Folder Structure)
Dự án được thiết kế theo chuẩn Modular & OOP:
```text
vn-ewallet-analytics/
├── dags/                  # Kịch bản tự động hóa Airflow (Pipeline)
├── sql/                   # Các truy vấn biến đổi dữ liệu Data Warehouse
├── src/
│   ├── data/              # Quản lý kết nối Database (DuckDB Manager), xử lý thời gian
│   └── features/          # Xử lý ngôn ngữ tự nhiên (NLP) và bọc mô hình AI (PhoBERT)
├── notebooks/             # Môi trường R&D, thử nghiệm EDA
├── dashboard.py           # Giao diện Web Streamlit Frontend
└── vn_ewallet_warehouse.duckdb  # Kho dữ liệu vật lý