-- Kịch bản SQL tạo hoặc cập nhật bảng Fact Sentiment
-- Đường dẫn: sql/transform_fact_sentiment.sql

CREATE TABLE IF NOT EXISTS fact_news_sentiment_enriched AS 
WITH base_brands AS (
    SELECT 
        "Bài báo (Title)" AS article_title,
        "Thái độ (Sentiment)" AS sentiment_label,
        "Độ tự tin (Score)" AS sentiment_score,
        -- Sử dụng Regex trích xuất thương hiệu không phân biệt hoa thường
        regexp_extract(lower("Bài báo (Title)"), '(momo|vnpay|zalopay|shopeepay|viettel money)') AS extracted_brand
    FROM fact_news_sentiment
)
SELECT 
    article_title,
    sentiment_label,
    sentiment_score,
    CASE 
        WHEN extracted_brand = '' OR extracted_brand IS NULL THEN 'UNKNOWN'
        ELSE UPPER(extracted_brand)
    END AS mentioned_brand
FROM base_brands;