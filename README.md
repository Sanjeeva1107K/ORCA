# ORCA: Offline Responder Crash Alert Telemetry System (PoC)

## 1. Theme and Problem
* **Theme:** Post-Crash Emergency Response & Golden-Hour Trauma Care (Rural Road Safety).
* **Problem:** Severe road crashes on rural highways, forest roads, and canal stretches frequently occur in cellular dead zones. Conventional crash apps fail without mobile data, and eyewitnesses struggle to describe exact rural landmarks to 108 ambulance dispatchers, losing critical Golden-Hour rescue time.

## 2. Solution Overview
* **What It Does:** ORCA detects vehicle crashes offline using sensor fusion, locks NavIC/GPS coordinates, resolves a human-readable street and landmark address on-device without internet, and relays a compact 31-byte distress packet out of cellular dead zones via 865 MHz LoRa radio and V2V BLE mesh to a connected 108 Emergency Control Center.
* **Who Uses It:** Two-wheeler riders, car drivers, rural public transport fleets, and 108 Ambulance / 112 Emergency Response dispatchers.

## 3. How It Works
```
[Vehicle Edge Node] ──► [Offline Geocoder] ──► [Dead-Zone Dual Relay] ──► [Connected Gateway] ──► [108 Control Center]
 (IMU + Tilt + IR)      (Local Spatial DB)     (865MHz LoRa / BLE V2V)     (Cellular / Internet)    (Dashboard + Dispatch)
```
1. **Multi-Sensor Crash Verification:** Fuses 6-axis IMU deceleration (`>4.5g`), rollover tilt (`>65°`), sudden stop, and IR thermal spike (`>95°C`) with a 15-second rider cancellation buzzer to eliminate pothole false alarms.
2. **Zero-Internet Reverse Geocoding:** Queries an on-device Haversine/R-tree spatial index of road segments and landmarks to output plain-English location strings with zero network connectivity.
3. **Dead-Zone Relay:** Encodes a 31-byte binary frame transmitted over license-free 865 MHz LoRa (3–10 km range) and BLE 5.0 V2V relay to reach a connected town gateway.
4. **Control Center Dispatch:** The gateway forwards the decoded alert to the 108 Dispatch Dashboard with GPS coordinates, extracted landmark address, and severity level.

## 4. Setup and Run
### Software Simulation (Python 3.8+, Zero External Dependencies)
1. Extract `ORCA-PoC-Repository.zip` and open a terminal inside the folder.
2. **Start the 108 Control Center Dashboard** (Terminal 1):
   ```bash
   python control_center/dashboard_server.py
   ```
   Open `http://127.0.0.1:8080` in your browser.
3. **Run the End-to-End Dead-Zone Crash Simulation** (Terminal 2):
   ```bash
   python run_demo.py
   ```
   Verify the console output and watch the live alert appear on the browser dashboard.

### Hardware Build (ESP32-S3 Prototype)
1. Wire `MPU-6050` (I2C: SDA=21, SCL=22), `NEO-M8N GNSS` (UART1: RX=16, TX=17), `SX1262 LoRa` (SPI), Cancel Button (`GPIO 4`), and Buzzer (`GPIO 5`) to an `ESP32-S3`.
2. Open `edge_node/esp32_firmware.ino` in Arduino IDE, select **ESP32S3 Dev Module**, and flash at `115200` baud.

## 5. Data or Components
### Sample Dataset
* `offline_geocoder/sample_road_index.json`: Synthetic rural highway & landmark spatial dataset used for zero-internet reverse geocoding tests.

### Hardware Bill of Materials (BOM) & Estimated Cost
| Component | Specification | Approx. Cost (INR) |
| :--- | :--- | :--- |
| Microcontroller | ESP32-S3 Dual-Core + MicroSD Module | ₹650 |
| Motion Sensor | MPU-6050 6-Axis Accelerometer + Gyroscope | ₹180 |
| Thermal Sensor | MLX90614 Non-Contact IR Thermometer | ₹420 |
| GNSS Receiver | u-blox NEO-M8N / L89HA (NavIC + GPS) | ₹550 |
| Long-Range Radio | SX1262 LoRa Module (865–867 MHz ISM) | ₹480 |
| Power & Enclosure | 18650 Li-ion Backup Cell, Buzzer, Button & Box | ₹220 |
| **Total Prototype Cost** | **Complete Edge Telemetry Unit** | **~₹2,500** |

## 6. Results
* **Test 1 — Speed Breaker / Pothole Filter:** Simulated `2.2g` vertical bump with `0°` rollover and `42 km/h` cruise -> **PASS** (Filtered out; 0 false alerts).
* **Test 2 — Dead-Zone Crash (`CSQ = 0`):** Simulated `6.8g` impact + `78°` rollover -> **PASS** (`<50 ms` offline address lookup, `31-byte` binary packet encoded, live alert rendered on 108 Dashboard).
* **Test 3 — Thermal Fire Escalation:** Simulated engine temp `102°C` post-impact -> **PASS** (Upgraded severity to `CRITICAL`).
* **Known Limitations / Failure Modes:** Dense valley terrain or thick concrete tunnels without line-of-sight can reduce single-hop LoRa range below 2 km, which is mitigated by the secondary V2V BLE Data Mule relay.

## 7. Demo and Pitch Links
* **Demo Video (Google Drive, < 2 mins):** `[PASTE YOUR GOOGLE DRIVE DEMO VIDEO LINK HERE]`
* **Pitch Deck (Google Drive / Upload):** `[PASTE YOUR GOOGLE DRIVE PITCH DECK LINK HERE]`

## 8. Team
* **Solo / Team Lead:** `[Your Name]` — System Architecture, Embedded Firmware, Offline Reverse Geocoding Engine, LoRa Telemetry Protocol & 108 Dispatch Dashboard.
