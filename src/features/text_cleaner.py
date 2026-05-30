#HÀM CHUẨN HOÁ CHUỖI TIỀN TỆ TIẾNG VIỆT
import re

def clean_money(money_str: str) -> float:
    if not money_str or not isinstance(money_str, str):
        return 0.0
    text = money_str.lower().strip()
    
    #trích xuất toàn bộ phần số (bao gồm cả dấu phẩy hoặc dấ chấm thập phân)
    number_match = re.search(r'([0-9.,]+)', text)
    if not number_match:
        return 0.0
    
    num_part = number_match.group(1)
    num_part = num_part.replace('.', '').replace(',', '.')
    
    try:
        val = float(num_part)
    except ValueError:
        return 0.0
    
    #nhân hệ số dựa trên từ khoá định lượng tiếng Việt
    if 'nghìn tỷ' in text or 'ngàn tỷ' in text:
        val *= 1_000_000_000_000
    elif 'tỷ' in text:
        val *= 1_000_000_000
    elif 'triệu' in text:
        val *= 1_000_000
    return val

    