#TÍNH TOÁN VÀ PHÂN LOẠI LỊCH ÂM SANG TẾT NGUYÊN ĐÁN
from lunardate import LunarDate

def get_tet_season(year: int, month: int, day: int) -> str:
    try:
        lunar = LunarDate.fromSolarDate(year, month, day)
        if lunar.month == 12 and lunar.day >= 15:
            return "Trước tết (sắm tết)"
        elif lunar.month == 1 and lunar.day <= 15:
            return "Trong têt (lì xì và lễ hội)"
        else:
            return "Normal day"
    except Exception:
        return "Unknown"