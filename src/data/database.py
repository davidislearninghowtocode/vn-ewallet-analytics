#TỰ ĐỘNG HOÁ VIỆC MỞ VÀ ĐÓNG KẾT NỐI DUCKDB
import duckdb
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DuckDBManager:
    """ Class quản lý kết nối DuckDB theo chuẩn Context Manager.
    Đảm bảo database luôn được đóng an toàn kể cả khi gặp lỗi đột ngột
    """
    
    def __init__(self, db_path: str = 'vn_ewallet_warehouse.duckdb'):
        self.db_path = db_path
        self.con = None
    
    def __enter__(self):
        #tự động mở kết nối khi vào khối lệnh 'with'
        self.con = duckdb.connect(self.db_path)
        #cấu hình nạp các extension cần thiết cho S3/ MinIO
        self.con.execute("INSTALL httpfs; LOAD httpfs;")
        return self.con
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        #tự động đóng kết nối khi thoát khởi khối lệnh 'with'
        if self.con:
            self.con.close()
            logger.info("Đã đóng kết nối DuckDB an toàn")
        if exc_type:
            logger.error(f"Gặp lỗi trong quá trình thực thi: {exc_val}")
        return False #tiếp tục đẩy lỗi ra ngoài
    