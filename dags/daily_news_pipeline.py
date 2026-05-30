from datetime import datetime, timedelta
from airflow import DAG

# 1. FIX CẢNH BÁO (WARNING): Sử dụng đường dẫn import mới của Airflow
try:
    from airflow.providers.standard.operators.python import PythonOperator
except ImportError:
    from airflow.operators.python import PythonOperator

import sys
import os

# Thêm thư mục gốc vào hệ thống để Airflow nhận diện được thư mục src/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.data.database import DuckDBManager
from src.features.sentiment_analyzer import PhoBERTSentimentAnalyzer

def run_data_transformation_and_scoring():
    """Task lõi: Đọc dữ liệu thô, gọi AI chấm điểm và lưu vào kho"""
    analyzer = PhoBERTSentimentAnalyzer()
    
    with DuckDBManager() as con:
        # Dữ liệu giả lập để Test Luồng
        df_news = con.execute("""
            SELECT * FROM (VALUES 
                ('MoMo tung siêu khuyến mãi lì xì hàng tỷ đồng dịp Tết'),
                ('Hệ thống VNPay bất ngờ nghẽn mạng do lượng truy cập lớn'),
                ('Người dùng ZaloPay hoang mang vì không rút được tiền'),
                ('ShopeePay tung voucher giảm giá giữa tháng cực sốc'),
                ('Viettel Money ra mắt tính năng chuyển tiền bằng mã QR mới')
            ) AS t(title)
        """).df()
        
        results = []
        for title in df_news['title']:
            ai_res = analyzer.analyze_text(title)
            results.append({
                'Bài báo (Title)': title,
                'Thái độ (Sentiment)': ai_res['label'],
                'Độ tự tin (Score)': ai_res['score']
            })
            
        import pandas as pd
        df_final = pd.DataFrame(results)
        
        con.execute("CREATE TABLE IF NOT EXISTS fact_news_sentiment AS SELECT * FROM df_final;")
        # Lưu ý: Lệnh này sẽ chèn thêm dữ liệu giả lập vào bảng hiện tại của bạn
        con.execute("INSERT INTO fact_news_sentiment SELECT * FROM df_final;")
        
        print(f"🚀 Hệ thống điều phối đã xử lý thành công {len(df_final)} bài báo giả lập.")


# ---------------------------------------------------------
# BẠN ĐÃ THIẾU ĐOẠN NÀY ĐÂY:
default_args = {
    'owner': 'data_engineering_team',
    'depends_on_past': False,
    'start_date': datetime(2026, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}
# ---------------------------------------------------------


with DAG(
    'daily_news_ewallet_pipeline',
    default_args=default_args,
    description='Pipeline tự động hóa cào dữ liệu và chấm điểm AI',
    schedule='@daily',
    catchup=False
) as dag:

    task_transform_and_ai_score = PythonOperator(
        task_id='transform_and_ai_scoring',
        python_callable=run_data_transformation_and_scoring
    )

    task_transform_and_ai_score

# Đoạn kích hoạt Local Testing
if __name__ == "__main__":
    print("🚀 BẮT ĐẦU CHẠY TEST LOCAL PIPELINE...")
    run_data_transformation_and_scoring()
    print("✅ TEST THÀNH CÔNG! DỮ LIỆU ĐÃ VÀO KHO.")