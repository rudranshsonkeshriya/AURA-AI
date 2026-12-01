
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict


class DateTimeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


def get_datetime():

    now = datetime.now().astimezone()

    return {
        "success": True,
        "date": now.strftime("%d %B %Y"),
        "time": now.strftime("%I:%M:%S %p"),
        "day": now.strftime("%A"),
        "timezone": now.tzname(),
        "utc_offset": now.strftime("%z"),
        "utc_time": datetime.now(
            timezone.utc
        ).isoformat(),
        "timestamp": now.isoformat()
    }
