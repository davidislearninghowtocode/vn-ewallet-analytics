#QUẢN LÝ VÒNG ĐỜI MÔ HÌNH AI PHOBERT
import logging
from transformers import pipeline

logger = logging.getLogger(__name__)

class PhoBERTSentimentAnalyzer:
    def __init__(self, model_name: str = "wonrax/phobert-base-vietnamese-sentiment"):
        logger.info(f"Đang khởi tạo và nạp mô hình AI: {model_name} ...")
        self.nlp_pipeline = pipeline("sentiment-analysis", model=model_name)
        logger.info("Nạp mô hình AI thành công!")
    
    def analyze_text(self, text: str) -> dict:
        """ Phân tích cảm xúc của một đoạn văn bản thô.
        Trả về dictionary (POS/NEG/NEU) và độ tự tin (%)
        """
        if not text or not isinstance(text, str):
            return {"label": "NEU", 
                    "score": 0.0}
        try:
            prediction = self.nlp_pipeline(text)[0]
            return {
                "label": prediction['label'],
                "score": round(prediction['score'] * 100, 2)
            }
        except Exception as e:
            logger.error(f"Lỗi khi xử lý văn bản: {e}")
            return {"label": "NEU", 
                    "score": 0.0}