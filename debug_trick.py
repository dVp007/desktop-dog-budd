import sys
import math
from PIL import Image

# Import sprite renderer
from render_dog import create_dog_sprite

def simulate_trick():
    state = "trick"
    trick_angle = 0
    scale = 6
    base_width = 24
    base_height = 30
    width_val = base_width * scale
    height_val = base_height * scale
    
    print("Starting simulation...")
    for step in range(15):
        trick_angle += 30
        rad = math.radians(trick_angle)
        trick_y_offset = -int(math.sin(rad) * 45)
        
        # Check coordinates and bounds
        y_pos = scale * 6 + trick_y_offset
        dog_top = y_pos
        dog_bottom = y_pos + (24 * scale)
        
        print(f"Step {step:02d}: Angle={trick_angle:03d}°, Y-Offset={trick_y_offset:03d}, "
              f"Dog Y-Range=[{dog_top:03d}, {dog_bottom:03d}] (Window Height={height_val})")
        
        # Render check
        img = create_dog_sprite(
            breed="shiba",
            state=state,
            frame=step,
            direction="right",
            scale=scale
        )
        img = img.rotate(-trick_angle, Image.Resampling.NEAREST, expand=False)
        
        # Bounding box of non-transparent pixels
        bbox = img.getbbox()
        print(f"       Image size={img.size}, Bounding Box of pixels={bbox}")
        
        if trick_angle >= 360:
            state = "idle"
            trick_angle = 0
            trick_y_offset = 0
            print("Simulation reached 360° and returned to idle.")
            break

if __name__ == "__main__":
    simulate_trick()
