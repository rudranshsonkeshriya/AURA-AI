
import os
import platform
import psutil

from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SystemInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


def get_system_info():

    try:
        memory = psutil.virtual_memory()

        drive = os.path.abspath(os.sep)
        disk = psutil.disk_usage(drive)

        frequency = psutil.cpu_freq()

        battery = psutil.sensors_battery()

        return {
            "success": True,

            "operating_system": {
                "name": platform.system(),
                "release": platform.release(),
                "architecture": platform.machine()
            },

            "cpu": {
                "processor": platform.processor(),
                "physical_cores": psutil.cpu_count(
                    logical=False
                ),
                "logical_cores": psutil.cpu_count(
                    logical=True
                ),
                "usage_percent": psutil.cpu_percent(
                    interval=0.5
                ),
                "frequency_mhz": (
                    round(frequency.current, 2)
                    if frequency else None
                )
            },

            "memory": {
                "total_gb": round(
                    memory.total / 1024**3, 2
                ),
                "used_gb": round(
                    memory.used / 1024**3, 2
                ),
                "available_gb": round(
                    memory.available / 1024**3, 2
                ),
                "usage_percent": memory.percent
            },

            "disk": {
                "drive": drive,
                "total_gb": round(
                    disk.total / 1024**3, 2
                ),
                "used_gb": round(
                    disk.used / 1024**3, 2
                ),
                "free_gb": round(
                    disk.free / 1024**3, 2
                ),
                "usage_percent": disk.percent
            },

            "battery": {
                "percentage": battery.percent,
                "charging": battery.power_plugged
            } if battery else None,

            "boot_time": datetime.fromtimestamp(
                psutil.boot_time()
            ).isoformat()
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
