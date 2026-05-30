import requests
from bs4 import BeautifulSoup
import json
import boto3
import os
import logging
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook


def get_configs_from_postgres():
    """Fetch configuration URLs from PostgreSQL database"""
    try:
        pg_hook = PostgresHook(postgres_conn_id='ewallet_postgres')
        sql = "SELECT url, source FROM news_sources WHERE is_active = true"
        result = pg_hook.get_records(sql)
        
        urls = [{'url': row[0], 'source': row[1]} for row in result]
        logging.info(f"Lấy được {len(urls)} nguồn tin từ database")
        return urls
    except Exception as e:
        logging.error(f"Lỗi kết nối PostgreSQL: {e}")
        # Default sources nếu database không sẵn sàng
        return [
            {'url': 'https://vnexpress.net', 'source': 'VnExpress'},
            {'url': 'https://dantri.com.vn', 'source': 'Dân Trí'}
        ]

def run_scraper_and_save_local(ti):
    # Lấy danh sách URL từ Task 1
    urls = ti.xcom_pull(task_ids='fetch_configs') or get_configs_from_postgres()
    logging.info(f"Bắt đầu cào dữ liệu từ các nguồn: {urls}")
    
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    all_news = []
    
    # Vòng lặp cào dữ liệu (Kế thừa từ Phase 1)
    for item in urls:
        source_url = item['url']
        source_name = item['source']
        try:
            res = requests.get(source_url, headers=headers, timeout=10)
            soup = BeautifulSoup(res.content, "html.parser")
            
            # Cào tạm các thẻ <a> chứa title (Dùng chung cho cả 2 báo)
            links = soup.find_all('a')
            for link in links[:20]: # Lấy 20 bài mới nhất mỗi báo
                title = link.get('title') or link.text.strip()
                href = link.get('href')
                # Lọc các link rác
                if title and href and len(title) > 15 and ('http' in href or href.startswith('/')):
                    full_link = href if 'http' in href else f"https://{source_url.split('/')[2]}{href}"
                    all_news.append({'title': title, 'url': full_link, 'source': source_name})
        except Exception as e:
            logging.error(f"Lỗi cào nguồn {source_name}: {e}")
            
    # Lưu ra file JSON tạm trên máy chủ Airflow
    file_name = f"raw_news_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
    file_path = f"/tmp/{file_name}"
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(all_news, f, ensure_ascii=False, indent=4)
        
    logging.info(f"✅ Đã cào được {len(all_news)} bài báo. Lưu tạm tại: {file_path}")
    
    # Ném đường dẫn file và số lượng sang cho Task 3
    return {"file_path": file_path, "count": len(all_news)}


def upload_to_minio_and_checkpoint(ti):
    # Lấy thông tin từ Task 2
    scrape_result = ti.xcom_pull(task_ids='scrape_data')
    file_path = scrape_result['file_path']
    record_count = scrape_result['count']
    file_name = os.path.basename(file_path)
    
    # 1. Upload lên MinIO (Data Lake)
    logging.info("Bắt đầu kết nối MinIO...")
    s3_client = boto3.client(
        's3',
        endpoint_url='http://minio:9000', # Gọi thẳng vào container MinIO (port 9000 nội bộ)
        aws_access_key_id='admin',
        aws_secret_access_key='adminpassword'
    )
    
    bucket_name = 'vn-ewallet-datalake'
    # Tạo đường dẫn phân cấp theo ngày tháng (Partitioning)
    object_name = f"raw/news/year={datetime.now().year}/month={datetime.now().month:02d}/day={datetime.now().day:02d}/{file_name}"
    
    s3_client.upload_file(file_path, bucket_name, object_name)
    minio_path = f"s3://{bucket_name}/{object_name}"
    logging.info(f"✅ Đã lưu dữ liệu vĩnh viễn tại Data Lake: {minio_path}")
    
    # 2. Ghi log (Checkpoint) vào PostgreSQL
    pg_hook = PostgresHook(postgres_conn_id='ewallet_postgres')
    sql = """
        INSERT INTO scraping_checkpoints (task_id, last_success_date, records_extracted, file_path_minio, status)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (task_id) DO UPDATE 
        SET last_success_date = EXCLUDED.last_success_date,
            records_extracted = EXCLUDED.records_extracted,
            file_path_minio = EXCLUDED.file_path_minio,
            status = EXCLUDED.status;
    """
    pg_hook.run(sql, parameters=('daily_fintech_news_scraper', datetime.now(), record_count, minio_path, 'SUCCESS'))
    logging.info("✅ Đã cập nhật Checkpoint vào Database thành công!")


# ==========================================
# ĐỊnh NGHĨA DAG
# ==========================================
default_args = {
    'owner': 'airflow',
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'start_date': datetime(2024, 1, 1),
}

dag = DAG(
    'daily_news_scraper',
    default_args=default_args,
    description='DAG cào tin tức hàng ngày từ các báo lớn',
    schedule_interval='0 8 * * *',  # 8 giờ sáng mỗi ngày
    catchup=False,
    tags=['news', 'scraping', 'fintech']
)

# ==========================================
# ĐỊNH NGHĨA CÁC TASK
# ==========================================
task_fetch_configs = PythonOperator(
    task_id='fetch_configs',
    python_callable=get_configs_from_postgres,
    dag=dag,
)

task_scrape_data = PythonOperator(
    task_id='scrape_data',
    python_callable=run_scraper_and_save_local,
    provide_context=True,
    dag=dag,
)

task_upload_minio = PythonOperator(
    task_id='upload_to_minio',
    python_callable=upload_to_minio_and_checkpoint,
    provide_context=True,
    dag=dag,
)

# ==========================================
# ĐẶT DEPENDENCIES (KẾT NỐI CÁC TASK)
# ==========================================
task_fetch_configs >> task_scrape_data >> task_upload_minio