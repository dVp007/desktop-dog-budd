import os
from PIL import Image

def extract_and_align(cell_img, target_size=(24, 24)):
    # The cell is already transparent. We find the bounding box of content.
    bbox = cell_img.getbbox()
    if not bbox:
        # Empty cell, return a blank canvas
        return Image.new("RGBA", target_size, (0, 0, 0, 0))
        
    # Crop to content
    cropped = cell_img.crop(bbox)
    c_w, c_h = cropped.size
    
    # Create target canvas
    canvas = Image.new("RGBA", target_size, (0, 0, 0, 0))
    
    # Align bottom-center (rest on the bottom, with 1px floor padding for standard placement)
    paste_x = (target_size[0] - c_w) // 2
    paste_y = target_size[1] - c_h - 1
    
    canvas.paste(cropped, (paste_x, paste_y), cropped)
    return canvas

def main():
    img_path = '/Users/dharmil/Downloads/spritesheet_white.png'
    img = Image.open(img_path)
    
    output_dir = 'shiba_sprites'
    os.makedirs(output_dir, exist_ok=True)
    
    cell_w, cell_h = 16, 16
    
    # Mappings:
    # 1. Walk / Run: Row 1 (y=16 to y=32), columns 0..5
    for i in range(6):
        x = i * cell_w
        y = 16
        cell = img.crop((x, y, x + cell_w, y + cell_h))
        sprite = extract_and_align(cell)
        sprite.save(f"{output_dir}/walk_{i}.png")
        print(f"Saved walk_{i}.png")
        
    # 2. Idle: Row 0, Col 0 (x=0, y=0)
    cell_idle = img.crop((0, 0, cell_w, cell_h))
    sprite_idle = extract_and_align(cell_idle)
    sprite_idle.save(f"{output_dir}/idle_0.png")
    print("Saved idle_0.png")
    
    # 3. Sit: Row 0, Col 0 and Col 1
    cell_sit0 = img.crop((0, 0, cell_w, cell_h))
    sprite_sit0 = extract_and_align(cell_sit0)
    sprite_sit0.save(f"{output_dir}/sit_0.png")
    print("Saved sit_0.png")
    
    cell_sit1 = img.crop((cell_w, 0, cell_w*2, cell_h))
    sprite_sit1 = extract_and_align(cell_sit1)
    sprite_sit1.save(f"{output_dir}/sit_1.png")
    print("Saved sit_1.png")
    
    # 4. Sleep: Row 3, Col 5 (x=80, y=48)
    cell_sleep = img.crop((80, 48, 96, 64))
    sprite_sleep = extract_and_align(cell_sleep)
    # Save as sleep_0, sleep_1, sleep_2 for compatibility
    for i in range(3):
        sprite_sleep.save(f"{output_dir}/sleep_{i}.png")
    print("Saved sleep_0/1/2.png")
    
    # 5. Eat: Row 4, Col 0 (x=0, y=64)
    cell_eat = img.crop((0, 64, cell_w, 80))
    sprite_eat = extract_and_align(cell_eat)
    sprite_eat.save(f"{output_dir}/eat_0.png")
    print("Saved eat_0.png")
    
    # 6. Dragged/Startled: Row 2, Col 4 (x=64, y=32)
    cell_drag = img.crop((64, 32, 80, 48))
    sprite_drag = extract_and_align(cell_drag)
    sprite_drag.save(f"{output_dir}/dragged_0.png")
    print("Saved dragged_0.png")

if __name__ == "__main__":
    main()
