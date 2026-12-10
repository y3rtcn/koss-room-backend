"""Booked group estimates; an account is not required for each guest."""
from datetime import datetime, time, timedelta

from zoneinfo import ZoneInfo

KST = ZoneInfo("Asia/Seoul")


def analyze_bookings(rows, day, *, space_id, capacity, now):
    start = datetime.combine(day, time.min, KST)
    output = []
    for hour in range(24):
        left = start + timedelta(hours=hour)
        right = left + timedelta(hours=1)
        active = [row for row in rows if row["starts_at"] < right and row["ends_at"] > left]
        points = {left} | {row["starts_at"] for row in active if left < row["starts_at"] < right}
        count = max((sum(row["expected_count"] for row in active
                         if row["starts_at"] <= point < row["ends_at"])
                     for point in points), default=0)
        estimate = count or None
        ratio = count / capacity if estimate is not None else None
        level = None if ratio is None else "LOW" if ratio <= .3 else "MEDIUM" if ratio <= .6 else "HIGH"
        output.append({
            "start_time": left.strftime("%H:%M"),
            "end_time": "24:00" if hour == 23 else right.strftime("%H:%M"),
            "starts_at": left.isoformat(), "ends_at": right.isoformat(),
            "reservation_count": count, "schedule_count": len(active),
            "chat_count": None, "attendance_count": None,
            "estimated_count": estimate, "congestion_ratio": ratio, "congestion_level": level,
            "confidence": "LOW", "recommended": False,
            "data_source": ["timetable_reserved_groups"],
            "reasons": ["예약자가 입력한 일행 전체 인원의 시간대 내 최대 동시 합계입니다."
                        if count else "예약이 없다는 사실은 실제 상주 인원 0명을 뜻하지 않습니다."],
            "history": {"sample_days": 0, "mean_count": None, "max_count": None,
                        "reservation_frequency": None, "recent_mean": None, "trend_delta": None},
        })
    return {
        "schema_version": "1.0", "date": day.isoformat(), "timezone": "Asia/Seoul",
        "generated_at": now.astimezone(KST).isoformat(), "capacity": capacity,
        "space_ids": [space_id], "estimate_basis": "reserved_group_count",
        "recommendations": output, "issues": [],
        "limitations": [
            "예약자가 입력한 일행 전체 인원 기준이며 실제 상주 인원은 아닙니다.",
            "서로 다른 예약의 일행이 동일인인지 알 수 없어 예약별 인원을 합산합니다.",
            "동방 전체 입퇴실·채팅 인원은 이 예약 분석에 적용하지 않습니다.",
            "과거 기록의 보존 기준이 확인되지 않아 확정 추천은 제공하지 않습니다.",
            "24개 시간대가 모두 방문 가능함을 의미하지 않습니다.",
        ],
    }
