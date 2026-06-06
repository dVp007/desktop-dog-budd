import os
from PIL import Image, ImageDraw

def create_dog_sprite(
    breed="shiba",
    state="idle",
    frame=0,
    direction="right",
    scale=6
):
    # Base canvas size: 24x24 pixels
    base_size = 24
    img = Image.new("RGBA", (base_size, base_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Colors
    colors = {
        "shiba": {
            "primary": (224, 122, 47, 255),    # Orange-brown
            "secondary": (175, 85, 25, 255),  # Shadow orange
            "white": (245, 245, 245, 255),     # White chest/snout
            "black": (40, 40, 40, 255),        # Eyes/nose
            "pink": (255, 175, 175, 255),      # Inner ears/tongue
            "collar": (210, 45, 45, 255),      # Red collar
            "tag": (240, 195, 48, 255)         # Gold tag
        },
        "husky": {
            "primary": (100, 110, 120, 255),   # Dark grey
            "secondary": (70, 75, 85, 255),    # Shadow grey
            "white": (250, 250, 250, 255),
            "black": (30, 30, 30, 255),
            "pink": (255, 180, 190, 255),
            "collar": (45, 120, 210, 255),     # Blue collar
            "tag": (240, 195, 48, 255)
        },
        "corgi": {
            "primary": (195, 125, 60, 255),    # Golden brown
            "secondary": (150, 90, 40, 255),
            "white": (250, 250, 250, 255),
            "black": (35, 35, 35, 255),
            "pink": (255, 175, 175, 255),
            "collar": (45, 180, 80, 255),      # Green collar
            "tag": (240, 195, 48, 255)
        },
        "labrador": {
            "primary": (245, 215, 150, 255),   # Pale yellow/gold
            "secondary": (210, 180, 110, 255), # Shadow yellow
            "white": (255, 255, 255, 255),
            "black": (40, 35, 30, 255),
            "pink": (255, 180, 180, 255),
            "collar": (210, 45, 45, 255),
            "tag": (240, 195, 48, 255)
        }
    }
    
    c = colors.get(breed, colors["shiba"])
    p_col = c["primary"]
    s_col = c["secondary"]
    w_col = c["white"]
    b_col = c["black"]
    pink = c["pink"]
    col_col = c["collar"]
    tag_col = c["tag"]
    
    # State flags
    sleeping = (state == "sleep")
    sitting = (state == "sit")
    dragged = (state == "dragged")
    falling = (state == "falling")
    eating = (state == "eat")
    
    # Smooth 4-frame animation parameter values
    anim_frame = frame % 4
    
    bob = 0
    head_bob = 0
    tail_wiggle = 0
    
    # Leg displacement values
    b1_dx, b2_dx, f1_dx, f2_dx = 0, 0, 0, 0
    
    if state in ["walk", "chase"]:
        # 4-frame walk cycle configuration
        swing = 2 if state == "chase" else 1
        if anim_frame == 0:
            b1_dx, b2_dx, f1_dx, f2_dx = 0, 0, 0, 0
            bob = 0
            head_bob = 0
            tail_wiggle = -1
        elif anim_frame == 1:
            b1_dx, b2_dx, f1_dx, f2_dx = -swing, swing, swing, -swing
            bob = 1
            head_bob = 0
            tail_wiggle = 0
        elif anim_frame == 2:
            b1_dx, b2_dx, f1_dx, f2_dx = 0, 0, 0, 0
            bob = 0
            head_bob = 1
            tail_wiggle = 1
        elif anim_frame == 3:
            b1_dx, b2_dx, f1_dx, f2_dx = swing, -swing, -swing, swing
            bob = 1
            head_bob = 0
            tail_wiggle = 0
            
    elif state in ["idle", "eat"]:
        # Idle breathing & subtle tail wags
        if anim_frame == 0:
            bob = 0
            head_bob = 0
            tail_wiggle = 0
        elif anim_frame == 1:
            bob = 1
            head_bob = 0
            tail_wiggle = 1
        elif anim_frame == 2:
            bob = 0
            head_bob = 1
            tail_wiggle = 0
        elif anim_frame == 3:
            bob = 0
            head_bob = 0
            tail_wiggle = -1

    # Adjust leg height for corgi (stubby legs!)
    leg_height = 3 if breed == "corgi" else 5
    leg_offset = 2 if breed == "corgi" else 0

    if sleeping:
        # Sleeping dog: curled up on ground
        draw.ellipse([3, 13, 17, 21], fill=s_col)
        draw.ellipse([4, 12, 16, 20], fill=p_col)
        # White patch on belly
        draw.ellipse([8, 14, 15, 19], fill=w_col)
        # Head curled in
        draw.ellipse([12, 11, 20, 19], fill=p_col)
        draw.ellipse([14, 13, 19, 18], fill=w_col)
        # Closed eye
        draw.line([16, 14, 18, 14], fill=b_col, width=1)
        # Snout/nose
        draw.rectangle([19, 14, 20, 15], fill=b_col)
        # Ear (folded down)
        draw.polygon([(12, 12), (15, 10), (14, 14)], fill=s_col)
        
    elif sitting:
        # Sitting dog
        if breed == "corgi":
            draw.rectangle([2, 15, 4, 17], fill=p_col)
        else:
            draw.line([6, 13, 3, 10], fill=p_col, width=2)
            draw.point((3, 9), fill=w_col)
            
        # Back legs (sitting fold)
        draw.ellipse([5, 15, 12, 21], fill=s_col)
        draw.rectangle([6, 19 + leg_offset, 9, 21], fill=w_col)
        
        # Main body (vertical capsule)
        draw.ellipse([7, 10, 15, 20], fill=p_col)
        draw.ellipse([10, 11, 15, 18], fill=w_col)
        
        # Front legs
        draw.rectangle([11, 16, 13, 21], fill=p_col)
        draw.rectangle([11, 20, 13, 21], fill=w_col)
        draw.rectangle([13, 16, 15, 21], fill=s_col)
        draw.rectangle([13, 20, 15, 21], fill=w_col)
        
        # Collar
        draw.line([10, 10, 15, 11], fill=col_col, width=1)
        draw.point((13, 12), fill=tag_col)
        
        # Head
        h_y = 4 + leg_offset
        draw.ellipse([10, h_y, 18, h_y+8], fill=p_col)
        draw.ellipse([13, h_y+4, 18, h_y+8], fill=w_col)
        
        # Snout & Nose
        draw.rectangle([17, h_y+4, 19, h_y+6], fill=w_col)
        draw.point((19, h_y+4), fill=b_col)
        
        # Eye
        draw.point((15, h_y+3), fill=b_col)
        
        # Ears
        if breed in ["shiba", "husky", "corgi"]:
            draw.polygon([(11, h_y+1), (13, h_y-2), (14, h_y+1)], fill=p_col)
            draw.polygon([(12, h_y+1), (13, h_y-1), (14, h_y+1)], fill=pink)
        else:
            draw.polygon([(10, h_y+1), (12, h_y+5), (13, h_y+1)], fill=s_col)
            
    elif dragged or falling:
        # Startled dog with limbs flailing
        draw.ellipse([5, 8, 17, 16], fill=p_col)
        draw.ellipse([9, 9, 16, 15], fill=w_col)
        
        # Head
        draw.ellipse([14, 5, 22, 13], fill=p_col)
        draw.ellipse([17, 9, 21, 13], fill=w_col)
        draw.point((22, 9), fill=b_col)
        draw.ellipse([18, 7, 20, 9], fill=b_col)
        
        # Flailing legs (rapid oscillation)
        if frame % 2 == 0:
            draw.line([7, 15, 4, 19], fill=p_col, width=2)
            draw.line([11, 15, 9, 19], fill=s_col, width=2)
            draw.line([13, 15, 15, 19], fill=p_col, width=2)
            draw.line([15, 15, 18, 19], fill=s_col, width=2)
        else:
            draw.line([7, 15, 9, 19], fill=p_col, width=2)
            draw.line([11, 15, 13, 19], fill=s_col, width=2)
            draw.line([13, 15, 10, 19], fill=p_col, width=2)
            draw.line([15, 15, 12, 19], fill=s_col, width=2)
            
        # Tail
        draw.line([5, 10, 2, 14], fill=s_col, width=2)
        # Collar
        draw.line([14, 10, 17, 12], fill=col_col, width=1)
        # Ears
        draw.polygon([(14, 6), (10, 4), (13, 8)], fill=s_col)
        
    elif eating:
        # Eating dog: bent down towards ground
        if breed == "corgi":
            draw.rectangle([3, 11+bob, 5, 13+bob], fill=p_col)
        else:
            draw.line([5, 12+bob, 2, 9+bob + tail_wiggle], fill=p_col, width=2)
            
        # Body (slanted down)
        draw.ellipse([5, 10+bob, 16, 18+bob], fill=p_col)
        draw.ellipse([8, 11+bob, 15, 18+bob], fill=w_col)
        
        # Head (lowered near ground)
        h_x = 15
        h_y = 9 + head_bob
        draw.ellipse([h_x, h_y, h_x+8, h_y+8], fill=p_col)
        draw.ellipse([h_x+2, h_y+3, h_x+7, h_y+7], fill=w_col)
        
        # Snout pointing down-right
        draw.rectangle([h_x+6, h_y+5, h_x+8, h_y+8], fill=w_col)
        draw.point((h_x+8, h_y+7), fill=b_col)
        draw.point((h_x+7, h_y+8), fill=pink)
        
        # Eye
        draw.point((h_x+4, h_y+4), fill=b_col)
        
        # Ears (back/relaxed)
        if breed in ["shiba", "husky", "corgi"]:
            draw.polygon([(h_x, h_y+2), (h_x-2, h_y), (h_x+1, h_y+3)], fill=p_col)
        else:
            draw.polygon([(h_x+1, h_y+2), (h_x+1, h_y+6), (h_x+3, h_y+2)], fill=s_col)
            
        # Collar
        draw.line([12, 10+bob, 15, 12+bob], fill=col_col, width=1)
        
        # Legs (standing solid while eating)
        leg_y_start = 17 + bob - leg_offset
        draw.line([7, leg_y_start, 7, leg_y_start + leg_height], fill=p_col, width=2)
        draw.line([9, leg_y_start, 9, leg_y_start + leg_height], fill=s_col, width=2)
        draw.line([13, leg_y_start, 13, leg_y_start + leg_height], fill=p_col, width=2)
        draw.line([15, leg_y_start, 15, leg_y_start + leg_height], fill=s_col, width=2)
        
    else: # idle or walk or chase or trick
        # Standing dog
        # Tail
        if breed == "corgi":
            draw.rectangle([3, 10+bob, 5, 12+bob], fill=p_col)
        else:
            tail_y = 8 + bob + tail_wiggle
            tail_x = 2
            draw.line([5, 11+bob, tail_x, tail_y], fill=p_col, width=2)
            draw.point((tail_x, tail_y), fill=w_col)
            
        # Main Body
        draw.ellipse([5, 9+bob, 17, 17+bob], fill=p_col)
        draw.ellipse([9, 11+bob, 16, 17+bob], fill=w_col)
        
        # Collar
        draw.line([13, 9+bob, 17, 11+bob], fill=col_col, width=1)
        draw.point((16, 12+bob), fill=tag_col)
        
        # Head
        h_x = 14
        h_y = 3 + head_bob + leg_offset
        draw.ellipse([h_x, h_y, h_x+8, h_y+8], fill=p_col)
        draw.ellipse([h_x+3, h_y+4, h_x+8, h_y+8], fill=w_col)
        
        # Snout / Nose
        draw.rectangle([h_x+7, h_y+4, h_x+9, h_y+6], fill=w_col)
        draw.point((h_x+9, h_y+4), fill=b_col)
        
        # Eye
        draw.point((h_x+4, h_y+3), fill=b_col)
        
        # Ears
        if breed in ["shiba", "husky", "corgi"]:
            ear_w = 2 if breed == "corgi" else 0
            draw.polygon([(h_x+1-ear_w, h_y+1), (h_x+3, h_y-2-ear_w), (h_x+5, h_y+1)], fill=p_col)
            draw.polygon([(h_x+2, h_y+1), (h_x+3, h_y-1-ear_w), (h_x+4, h_y+1)], fill=pink)
        else:
            draw.polygon([(h_x+1, h_y+1), (h_x+2, h_y+5), (h_x+4, h_y+1)], fill=s_col)
            
        # Legs (Walking/Standing)
        leg_y_start = 17 + bob - leg_offset
        
        # Draw 4 independent legs with swinging offsets
        draw.line([7, leg_y_start, 7 + b1_dx, leg_y_start + leg_height], fill=p_col, width=2)
        draw.line([9, leg_y_start, 9 + b2_dx, leg_y_start + leg_height], fill=s_col, width=2)
        draw.line([13, leg_y_start, 13 + f1_dx, leg_y_start + leg_height], fill=p_col, width=2)
        draw.line([15, leg_y_start, 15 + f2_dx, leg_y_start + leg_height], fill=s_col, width=2)
        
        # Add white paw tips for extra visibility/socks!
        draw.point((7 + b1_dx, leg_y_start + leg_height), fill=w_col)
        draw.point((9 + b2_dx, leg_y_start + leg_height), fill=w_col)
        draw.point((13 + f1_dx, leg_y_start + leg_height), fill=w_col)
        draw.point((15 + f2_dx, leg_y_start + leg_height), fill=w_col)
            
    # Flip direction if facing left
    if direction == "left":
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
        
    scaled_img = img.resize((base_size * scale, base_size * scale), Image.NEAREST)
    return scaled_img


def create_food_bowl_sprite(frame=0, scale=6):
    base_size = 16
    img = Image.new("RGBA", (base_size, base_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    bowl_col = (210, 50, 50, 255)
    food_col = (110, 70, 40, 255)
    shadow_col = (170, 30, 30, 255)
    
    draw.ellipse([2, 12, 14, 15], fill=(0, 0, 0, 50))
    
    draw.rectangle([3, 9, 13, 13], fill=bowl_col)
    draw.rectangle([3, 11, 13, 13], fill=shadow_col)
    
    draw.ellipse([3, 8, 13, 10], fill=bowl_col)
    
    if frame == 0:
        draw.ellipse([4, 6, 12, 9], fill=food_col)
        draw.point((6, 6), fill=(140, 95, 55, 255))
        draw.point((9, 7), fill=(140, 95, 55, 255))
    elif frame == 1:
        draw.ellipse([6, 8, 11, 10], fill=food_col)
        
    scaled_img = img.resize((base_size * scale, base_size * scale), Image.NEAREST)
    return scaled_img


def create_ball_sprite(rotation_angle=0, scale=6):
    base_size = 16
    img = Image.new("RGBA", (base_size, base_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    primary = (235, 70, 70, 255)
    stripe = (255, 255, 255, 255)
    
    draw.ellipse([3, 3, 13, 13], fill=primary)
    draw.arc([3, 3, 13, 13], start=45, end=225, fill=stripe, width=2)
    
    if rotation_angle != 0:
        img = img.rotate(rotation_angle, Image.NEAREST)
        
    scaled_img = img.resize((base_size * scale, base_size * scale), Image.NEAREST)
    return scaled_img
