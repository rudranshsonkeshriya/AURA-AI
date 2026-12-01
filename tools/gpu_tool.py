
import csv
import shutil
import subprocess

from pydantic import BaseModel, ConfigDict


class GPUInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


def get_gpu_info():

    try:
        executable = shutil.which("nvidia-smi")

        if executable is None:
            return {
                "success": False,
                "error": "NVIDIA SMI not found."
            }

        command = [
            executable,
            "--query-gpu=name,driver_version,"
            "temperature.gpu,utilization.gpu,"
            "memory.total,memory.used,memory.free,"
            "power.draw",
            "--format=csv,noheader,nounits"
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
            check=True,
            shell=False
        )

        def parse_number(value):
            try:
                return float(value.strip())
            except ValueError:
                return None

        gpus = []

        for row in csv.reader(
            result.stdout.strip().splitlines()
        ):

            if len(row) != 8:
                continue

            total = parse_number(row[4])
            used = parse_number(row[5])
            free = parse_number(row[6])

            memory_percent = (
                round(used / total * 100, 2)
                if total and used is not None
                else None
            )

            gpus.append({
                "name": row[0].strip(),
                "driver_version": row[1].strip(),
                "temperature_c": parse_number(row[2]),
                "utilization_percent": parse_number(row[3]),
                "memory_total_mb": total,
                "memory_used_mb": used,
                "memory_free_mb": free,
                "memory_usage_percent": memory_percent,
                "power_draw_watts": parse_number(row[7])
            })

        if not gpus:
            return {
                "success": False,
                "error": "No GPU information returned."
            }

        return {
            "success": True,
            "gpu_count": len(gpus),
            "gpus": gpus
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "GPU query timed out."
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
