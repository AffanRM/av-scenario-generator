import json
import ollama
import matplotlib.pyplot as plt
from geometry_engine import Road, Vehicle, check_collision, create_curved_road

# SETUP
MODEL_NAME = "llama3.2"  

def translate_prompt_to_scenario(user_prompt):
    print(f"Reasoning about: '{user_prompt}'...")
    
    # PROMPT: We teach the AI the specific math rules
    system_instruction = """
    You are a precise geometric reasoning engine for Autonomous Vehicles.
    Your goal is to generate JSON scenarios based on user descriptions.

    CRITICAL MATH RULES:
    1. Rear-End Collision:
       - Both cars MUST have the EXACT SAME 'd' value (e.g., both 0).
       - 's' values MUST be within 2 meters of each other (e.g., s=50 and s=51).
    
    2. Side-by-Side:
       - 's' values MUST be IDENTICAL (e.g., both 50).
       - 'd' values MUST be different (e.g., 0 and 3.5).

    3. Lane Definitions:
       - Center Lane: d = 0
       - Left Lane: d = 3.5
       - Right Lane: d = -3.5

    Output ONLY valid JSON in this format:
    {
      "road_length": 100,
      "vehicles": [
        {"name": "Car A", "s": 50, "d": 0, "heading_relative": 0}
      ]
    }
    """

    response = ollama.chat(model=MODEL_NAME, messages=[
        {'role': 'system', 'content': system_instruction},
        {'role': 'user', 'content': user_prompt},
    ], format='json')
    
    try:
        content = response['message']['content']
        scenario_data = json.loads(content)
        return scenario_data
    except Exception as e:
        print(f"Error parsing Llama JSON: {e}")
        return {"road_length": 100, "vehicles": []}

def execute_scenario(data):
    """
    Takes the JSON data and runs it on a CURVED ROAD.
    """
    length = data.get("road_length", 100)
    
    print(f"\nBuilding CURVED Road (Radius=100m, 90-degree Turn)...")
    
    # Create a curved road instead of a straight one
    road = create_curved_road(radius=100, angle_degrees=90)
    print(f"   Note: Road Length is {road.center_line.length:.2f}m")
    
    vehicles = []
    
    if "vehicles" in data:
        for v_data in data["vehicles"]:
            s = v_data.get("s", 0)
            d = v_data.get("d", 0)
            heading_rel = v_data.get("heading_relative", 0)
            name = v_data.get("name", "Unknown Car")
            
            # The same (s,d) logic now works on a curve
            x, y, road_heading = road.to_cartesian(s, d)
            final_heading = road_heading + heading_rel
            
            v_obj = Vehicle(x, y, final_heading, name=name)
            vehicles.append(v_obj)
            
            print(f"   Spawned {v_obj.name}")
            print(f"      Frenet: s={s}, d={d}")
            print(f"      Global: x={x:.1f}, y={y:.1f}, Heading={final_heading:.1f}°")

    print("\nChecking Constraints...")
    if len(vehicles) >= 2:
        for i in range(len(vehicles)):
            for j in range(i + 1, len(vehicles)):
                crash, msg = check_collision(vehicles[i], vehicles[j])
                if crash:
                    print(f"   CRITICAL FAILURE: {msg}")
                else:
                    dist = ((vehicles[i].x - vehicles[j].x)**2 + (vehicles[i].y - vehicles[j].y)**2)**0.5
                    print(f"   Safety Gap between {vehicles[i].name} and {vehicles[j].name}: {dist:.2f}m")
    
    # Visualize the result
    plot_scenario(road, vehicles, title=f"Scenario: {len(vehicles)} Vehicles on Curved Road")


# For visualization the results
def plot_scenario(road, vehicles, title="Scenario Visualization"):
    """
    Visualizes the road and vehicles using Matplotlib.
    """
    plt.figure(figsize=(10, 10))
    
    # 1. Plot Road Surface (Gray Area)
    # The 'surface' is a Shapely Polygon. We extract its exterior x,y coordinates.
    rx, ry = road.surface.exterior.xy
    plt.fill(rx, ry, color='gray', alpha=0.3, label='Road Surface')
    
    # 2. Plot Center Line (Yellow Dashed Line)
    cx, cy = road.center_line.xy
    plt.plot(cx, cy, 'y--', linewidth=2, label='Center Line')
    
    # 3. Plot Vehicles
    colors = ['red', 'blue', 'green', 'orange']
    for i, vehicle in enumerate(vehicles):
        # Extract vehicle polygon coordinates
        vx, vy = vehicle.shape.exterior.xy
        c = colors[i % len(colors)]
        
        # Draw the car body
        plt.fill(vx, vy, color=c, alpha=0.7, label=vehicle.name)
        
        # Label the car with its name
        plt.text(vehicle.x, vehicle.y, vehicle.name, fontsize=9, ha='center', color='black', weight='bold')

    plt.title(title)
    plt.xlabel("Global X (meters)")
    plt.ylabel("Global Y (meters)")
    plt.axis('equal')  # Ensures 1 meter on X looks the same as 1 meter on Y
    plt.legend()
    plt.grid(True)
    
    # Show the plot window
    print("   Displaying Plot...")
    plt.show()

# Main Interface
if __name__ == "__main__":
    prompts = [
        "Create a rear-end collision on the highway.",
        "Two cars driving safely side-by-side in different lanes."
    ]
    
    for p in prompts:
        print("\n" + "="*40)
        print(f"USER: {p}")
        print("="*40)
        
        try:
            scenario_json = translate_prompt_to_scenario(p)
            execute_scenario(scenario_json)
        except Exception as e:
            print(f"Error: {e}")
            print("Make sure Ollama is installed and running!")