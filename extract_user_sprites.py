import os
from PIL import Image

def align_sprite(src_path, target_size=(96, 96)):
    img = Image.open(src_path).convert("RGBA")
    
    # Get bounding box of non-transparent content
    bbox = img.getbbox()
    if not bbox:
        return Image.new("RGBA", target_size, (0, 0, 0, 0))
        
    # Crop to content
    cropped = img.crop(bbox)
    c_w, c_h = cropped.size
    
    # Create target canvas
    canvas = Image.new("RGBA", target_size, (0, 0, 0, 0))
    
    # Align bottom-center (rest on the bottom, with 2px floor padding for safety)
    paste_x = (target_size[0] - c_w) // 2
    paste_y = target_size[1] - c_h - 2
    
    canvas.paste(cropped, (paste_x, paste_y), cropped)
    return canvas

def main():
    src_dir = '/Users/dharmil/Downloads/sprites_2026-06-06T08-03-52-443Z'
    output_dir = 'shiba_sprites'
    os.makedirs(output_dir, exist_ok=True)
    
    # Check if files exist
    if not os.path.exists(src_dir):
        print(f"Error: {src_dir} does not exist!")
        return
        
    # Map index to files
    # 1. Idle cycle: sprite_1 to sprite_10 -> idle_0 to idle_9 (detailed breathing & tail wag)
    for i in range(10):
        src_path = os.path.join(src_dir, f"sprite_{i+1}.png")
        sprite = align_sprite(src_path)
        sprite.save(f"{output_dir}/idle_{i}.png")
    print("Extracted idle cycle (10 frames)")
    
    # 2. Walk cycle: sprite_11 to sprite_20 -> walk_0 to walk_9 (moving legs!)
    for i in range(10):
        src_path = os.path.join(src_dir, f"sprite_{i+11}.png")
        sprite = align_sprite(src_path)
        sprite.save(f"{output_dir}/walk_{i}.png")
    print("Extracted walk cycle (10 frames)")
    
    # 3. Run cycle: sprite_11 to sprite_20 -> run_0 to run_9 (moving legs!)
    for i in range(10):
        src_path = os.path.join(src_dir, f"sprite_{i+11}.png")
        sprite = align_sprite(src_path)
        sprite.save(f"{output_dir}/run_{i}.png")
    print("Extracted run cycle (10 frames)")
    
    # 4. Dragged, Falling, Jump
    align_sprite(os.path.join(src_dir, "sprite_21.png")).save(f"{output_dir}/dragged_0.png")
    align_sprite(os.path.join(src_dir, "sprite_22.png")).save(f"{output_dir}/falling_0.png")
    align_sprite(os.path.join(src_dir, "sprite_23.png")).save(f"{output_dir}/jump_0.png")
    print("Extracted drag/fall/jump frames")
    
    # 5. Sleep cycle: sprite_28 to sprite_34 -> sleep_0 to sleep_6
    for i in range(7):
        src_path = os.path.join(src_dir, f"sprite_{i+28}.png")
        sprite = align_sprite(src_path)
        sprite.save(f"{output_dir}/sleep_{i}.png")
    print("Extracted sleep cycle (7 frames)")
    
    # 6. Eat cycle: sprite_35 to sprite_40 -> eat_0 to eat_5
    for i in range(6):
        src_path = os.path.join(src_dir, f"sprite_{i+35}.png")
        sprite = align_sprite(src_path)
        sprite.save(f"{output_dir}/eat_{i}.png")
    print("Extracted eat cycle (6 frames)")
    
    # 7. Sit/Petting cycle: sprite_43 to sprite_52 -> sit_0 to sit_9
    for i in range(10):
        src_path = os.path.join(src_dir, f"sprite_{i+43}.png")
        sprite = align_sprite(src_path)
        sprite.save(f"{output_dir}/sit_{i}.png")
    print("Extracted sit/petting cycle (10 frames)")

if __name__ == "__main__":
    main()
