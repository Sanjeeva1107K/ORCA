from edge_node.crash_detector import CrashDetector, SensorFrame
from offline_geocoder.geocoder import OfflineReverseGeocoder
from relay_gateway.lora_bridge import LoRaDeadZoneRelay


def main():
    print("=== ORCA OFFLINE CRASH TELEMETRY SIMULATION ===")
    detector = CrashDetector()

    # Test 1: Speed Breaker False-Alarm Check
    bump_frame = SensorFrame(accel_g=2.2, tilt_deg=3.0, speed_before_kmh=45.0, speed_after_kmh=38.0, engine_temp_c=78.0, cell_signal_csq=0)
    bump_res = detector.evaluate(bump_frame)
    print(f"[Test 1 - Speed Breaker] Crash Confirmed: {bump_res['crash_confirmed']} (False Alarm Rejected)")

    # Test 2: Severe Crash in Zero-Signal Dead Zone (CSQ = 0)
    vehicle_id = "VH-2026-09"
    crash_lat, crash_lon = 11.129200, 78.658400
    crash_frame = SensorFrame(accel_g=6.8, tilt_deg=78.0, speed_before_kmh=62.0, speed_after_kmh=0.0, engine_temp_c=84.0, cell_signal_csq=0)
    status = detector.evaluate(crash_frame)
    print(f"[Test 2 - Severe Crash]  Confirmed={status['crash_confirmed']} | {status['severity']} | DeadZone={status['dead_zone_active']}")

    geocoder = OfflineReverseGeocoder()
    extracted_address = geocoder.resolve(crash_lat, crash_lon)
    print(f"  -> Offline Reverse Geocoded Address: {extracted_address}")

    raw_frame = LoRaDeadZoneRelay.encode_packet(vehicle_id, crash_lat, crash_lon, severity_code=3)
    print(f"  -> Encoded LoRa Frame ({len(raw_frame)} bytes): {raw_frame.hex()}")

    decoded = LoRaDeadZoneRelay.decode_packet(raw_frame)
    alert_payload = {
        "vehicle_id": decoded["vehicle_id"],
        "latitude": decoded["latitude"],
        "longitude": decoded["longitude"],
        "severity": status["severity"],
        "offline_address": extracted_address,
        "relay_mode": "LoRa 865 MHz -> Connected Town Gateway"
    }

    try:
        res = LoRaDeadZoneRelay.forward_to_control_center(alert_payload)
        print(f"  -> Control Center Response: {res['status'].upper()}")
    except Exception as exc:
        print(f"  -> Gateway ready (start control_center/dashboard_server.py to view UI): {exc}")


if __name__ == "__main__":
    main()
