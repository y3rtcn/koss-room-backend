"""Adapt current database state to the data team's analysis contract."""
from datetime import datetime, time, timedelta

from django.utils import timezone

from schedules.models import Schedule
from .reservation_estimates import analyze_bookings

from .services import KST


def space_recommendations(space, day):
    start = datetime.combine(day, time.min, KST)
    end = start + timedelta(days=1)
    schedules = Schedule.objects.filter(
        space=space, is_cancelled=False, starts_at__lt=end, ends_at__gt=start,
    ).values("starts_at", "ends_at", "expected_count")
    return analyze_bookings(list(schedules), day, space_id=space.pk,
                            capacity=space.capacity, now=timezone.now())
