from dataclasses import dataclass


@dataclass
class SensorFrame:
    accel_g: float
    tilt_deg: float
    speed_before_kmh: float
    speed_after_kmh: float
    engine_temp_c: float
    cell_signal_csq: int


class CrashDetector:
    def __init__(self, g_threshold=4.5, tilt_threshold=65.0, temp_threshold=95.0):
        self.g_threshold = g_threshold
        self.tilt_threshold = tilt_threshold
        self.temp_threshold = temp_threshold

    def evaluate(self, frame: SensorFrame):
        high_impact = frame.accel_g >= self.g_threshold
        rollover = frame.tilt_deg >= self.tilt_threshold
        sudden_stop = (frame.speed_before_kmh - frame.speed_after_kmh) >= 35.0 and frame.speed_after_kmh <= 3.0
        fire_risk = frame.engine_temp_c >= self.temp_threshold

        is_crash = high_impact and (rollover or sudden_stop or fire_risk)

        severity = "NONE"
        if is_crash:
            if fire_risk or frame.accel_g >= 8.0:
                severity = "CRITICAL (Impact + Thermal/High-G)"
            elif rollover:
                severity = "HIGH (Impact + Vehicle Rollover)"
            else:
                severity = "MODERATE-HIGH (Collision + Sudden Stop)"

        return {
            "crash_confirmed": is_crash,
            "severity": severity,
            "dead_zone_active": frame.cell_signal_csq == 0,
            "metrics": {
                "peak_g": frame.accel_g,
                "tilt_deg": frame.tilt_deg,
                "engine_temp_c": frame.engine_temp_c,
                "cell_csq": frame.cell_signal_csq
            }
        }
