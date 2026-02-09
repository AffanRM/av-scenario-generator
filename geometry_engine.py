import math
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.affinity import rotate, translate

class Road:
    def __init__(self, points, width_meters=3.5):
        """
        points: A list of (x, y) tuples defining the road center line.
                Example: [(0,0), (10,0), (20,2), (30,5)...]
        """
        self.center_line = LineString(points)
        self.width = width_meters
        # Create the visual road surface polygon
        self.surface = self.center_line.buffer(self.width / 2, cap_style=2)

    def get_heading_at_s(self, s):
        """Calculates the road's tangent angle (in degrees) at distance s."""
        s = max(0, min(s, self.center_line.length))
        
        # Sample two points to calculate tangent
        step = 0.5 # Look 0.5m ahead
        if s + step > self.center_line.length:
            p1 = self.center_line.interpolate(s - step)
            p2 = self.center_line.interpolate(s)
        else:
            p1 = self.center_line.interpolate(s)
            p2 = self.center_line.interpolate(s + step)

        dx = p2.x - p1.x
        dy = p2.y - p1.y
        heading_rad = math.atan2(dy, dx)
        return math.degrees(heading_rad)

    def to_cartesian(self, s, d):
        """Converts Frenet (s, d) -> Cartesian (x, y)"""
        # 1. Find the point on the curve
        center_point = self.center_line.interpolate(s)
        
        # 2. Find the heading of the curve
        road_heading = self.get_heading_at_s(s)
        
        # 3. Calculate Normal vector (Left = +90 deg)
        normal_angle_rad = math.radians(road_heading + 90)
        
        # 4. Project d meters away from center
        new_x = center_point.x + (d * math.cos(normal_angle_rad))
        new_y = center_point.y + (d * math.sin(normal_angle_rad))
        
        return new_x, new_y, road_heading

# --- Helper to Generate a Curve ---
def create_curved_road(radius=100, angle_degrees=90, num_points=50):
    """
    Generates points for a left turn starting at (0,0) and heading East.
    """
    points = []
    for i in range(num_points + 1):
        # Fraction of the curve (0.0 to 1.0)
        t = i / num_points
        theta = math.radians(angle_degrees * t)
        
        # Parametric equation for a turn starting East then turning North
        # At t=0 (theta=0): x=0, y=0
        # At t=1 (theta=90): x=radius, y=radius
        x = radius * math.sin(theta)
        y = radius * (1 - math.cos(theta))
        points.append((x, y))
        
    return Road(points, width_meters=8.0)

# Vehicle & Collision Logic 
class Vehicle:
    def __init__(self, x, y, heading_degrees, length=4.5, width=1.8, name="Car"):
        self.name = name
        self.length = length
        self.width = width
        self.x = x
        self.y = y
        self.heading = heading_degrees
        
        base_shape = Polygon([
            (-length/2, -width/2), (length/2, -width/2),
            (length/2, width/2), (-length/2, width/2)
        ])
        rotated_shape = rotate(base_shape, heading_degrees, origin=(0,0))
        self.shape = translate(rotated_shape, x, y)

def check_collision(vehicle_a, vehicle_b):
    if vehicle_a.shape.intersects(vehicle_b.shape):
        return True, f"CRASH: {vehicle_a.name} hit {vehicle_b.name}"
    return False, "Clear"