import json
import math
import os


def haversine_meters(lat1, lon1, lat2, lon2):
    r = 6371000.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    return 2.0 * r * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def bearing_cardinal(lat1, lon1, lat2, lon2):
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    if abs(dlat) >= abs(dlon):
        return "North" if dlat >= 0 else "South"
    return "East" if dlon >= 0 else "West"


class OfflineReverseGeocoder:
    def __init__(self, index_path=None):
        if index_path is None:
            index_path = os.path.join(os.path.dirname(__file__), "sample_road_index.json")
        with open(index_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def resolve(self, lat, lon):
        best_seg = None
        min_dist = float("inf")
        for seg in self.data["segments"]:
            dist = haversine_meters(lat, lon, seg["lat"], seg["lon"])
            if dist < min_dist:
                min_dist = dist
                best_seg = seg

        if best_seg is None:
            return f"Coordinates ({lat:.6f}, {lon:.6f}) - Unmapped Rural Sector"

        dist_rounded = int(round(min_dist))
        direction = bearing_cardinal(best_seg["lat"], best_seg["lon"], lat, lon)
        if dist_rounded < 25:
            proximity = f"At {best_seg['landmark']}"
        else:
            proximity = f"{dist_rounded}m {direction} of {best_seg['landmark']}"

        return f"{best_seg['road_name']}, {proximity}, {best_seg['district']} - {best_seg['pin']}"
