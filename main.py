import os
import sys
import time
import random
import math
import json
import io

from PySide6.QtWidgets import QApplication, QWidget, QMenu
from PySide6.QtCore import Qt, QTimer, QPoint, QRectF, QPointF
from PySide6.QtGui import QPainter, QColor, QFont, QPolygonF, QPen, QBrush, QPixmap, QImage, QCursor

from PIL import Image

# Import sprite renderer
from render_dog import create_dog_sprite, create_food_bowl_sprite, create_ball_sprite

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pet_config.json")

BREED_DIALOGUES = {
    "shiba": [
        "Much wow!", "Very desk!", "Such click!", "So buddy!",
        "Many drag!", "Doge vibes!", "Bark!", "So food!", "Pls feed 🍖"
    ],
    "husky": [
        "Awooooo!", "Play time! ⚽", "Let's run!", "Bark bark!",
        "Vocal howling!", "Polar puppy!", "Play with me!", "Awooo!"
    ],
    "corgi": [
        "Sploot!", "Wiggle wiggle", "Short legs!", "Low rider!",
        "Yap!", "Corgi fluff!", "Hello friend!", "Bounce bounce!"
    ],
    "labrador": [
        "I love you!", "Play ball! ⚽", "Good dog!", "Sausage? 🍖",
        "Pet me! 👋", "Tail wagging!", "Feed me!", "Happy pup!"
    ]
}

class DesktopPetApp(QWidget):
    def __init__(self):
        super().__init__()
        
        # Load config
        self.config = self.load_config()
        self.breed = self.config["breed"]
        self.scale = self.config["scale"]
        self.chatter_enabled = self.config["chatter"]
        
        # Setup dimensions
        self.base_width = 24
        self.base_height = 36 # 24 for dog, 12 for bubble height room
        
        self.width_val = self.base_width * self.scale
        self.height_val = self.base_height * self.scale
        
        # Position window initially
        screen = QApplication.primaryScreen()
        screen_geom = screen.geometry()
        self.screen_width = screen_geom.width()
        self.screen_height = screen_geom.height()
        
        # Default floor y-level
        self.default_floor_y = self.screen_height - self.height_val - 80
        if self.config["floor_y"] == -1:
            self.floor_y = self.default_floor_y
        else:
            self.floor_y = self.config["floor_y"]
            
        self.x = float(random.randint(100, self.screen_width - self.width_val - 100))
        self.y = float(self.floor_y)
        
        # Configure PySide window flags for borderless, translucent, topmost
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | 
                            Qt.WindowType.WindowStaysOnTopHint | 
                            Qt.WindowType.ToolTip |
                            Qt.WindowType.NoDropShadowWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        
        self.setGeometry(int(self.x), int(self.y), self.width_val, self.height_val)
        
        # State variables
        self.state = "idle" # idle, walk, sit, sleep, dragged, falling, eat, chase, trick
        self.frame = 0
        self.direction = "right"
        self.speed = 2.0
        self.chase_speed = 4.0
        self.y_vel = 0.0
        self.gravity = 0.8
        
        # Drag variables
        self.drag_start_pos = QPoint(0, 0)
        self.drag_offset = QPoint(0, 0)
        self.has_moved = False
        
        # Bubble variables
        self.bubble_active = False
        self.bubble_text = ""
        self.bubble_timer = 0
        
        # Zzz variables
        self.zzz_list = []
        self.zzz_timer = 0
        
        # Trick variables
        self.trick_angle = 0
        self.trick_y_offset = 0
        
        # Interactive objects
        self.active_food = None
        self.active_ball = None
        self.eat_timer = 0
        
        # Start loops
        self.last_state_change = time.time()
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_loop)
        self.timer.start(100) # 100ms ticks
        
        # Show introductory bubble
        self.show_bubble("Hello! Click me! 🐾")
        self.show()
        
    def load_config(self):
        defaults = {
            "breed": "shiba",
            "scale": 6,
            "floor_y": -1,
            "chatter": True
        }
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, 'r') as f:
                    data = json.load(f)
                    defaults.update(data)
            except Exception:
                pass
        return defaults
        
    def save_config(self):
        self.config = {
            "breed": self.breed,
            "scale": self.scale,
            "floor_y": int(self.floor_y),
            "chatter": self.chatter_enabled
        }
        try:
            with open(CONFIG_PATH, 'w') as f:
                json.dump(self.config, f, indent=4)
        except Exception:
            pass

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_start_pos = event.globalPosition().toPoint()
            self.drag_offset = event.position().toPoint()
            self.has_moved = False
            
    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            diff = event.globalPosition().toPoint() - self.drag_start_pos
            if diff.manhattanLength() > 8:
                self.has_moved = True
                if self.state != "dragged":
                    self.state = "dragged"
                    self.show_bubble("Whoa! 😲")
                    self.clear_active_behaviors()
                    
            if self.state == "dragged":
                new_pos = event.globalPosition().toPoint() - self.drag_offset
                self.move(new_pos)
                self.x = float(new_pos.x())
                self.y = float(new_pos.y())
                self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if not self.has_moved:
                self.click_interaction()
            else:
                self.state = "falling"
                self.y_vel = 0.0
                self.show_bubble("Weee! 🪂")
            
    def mouseDoubleClickEvent(self, event):
        print(f"[DEBUG] Double-clicked! State was {self.state}")
        if event.button() == Qt.MouseButton.LeftButton:
            if self.state not in ["dragged", "falling", "trick"]:
                self.do_trick()

    def enterEvent(self, event):
        # Hover petting interaction
        if self.state not in ["dragged", "falling", "trick", "eat"]:
            self.state = "sit"
            self.show_bubble("❤️ *pant pant*")
            self.update()

    def leaveEvent(self, event):
        if self.state == "sit" and not self.active_food and not self.active_ball:
            self.state = "idle"
            self.clear_bubble()
            self.update()

    def click_interaction(self):
        print(f"[DEBUG] Clicked! State was {self.state}")
        if self.state == "sleep":
            self.state = "idle"
            self.show_bubble("Yawn... Hello! 🥱")
        elif self.state == "sit":
            self.state = "idle"
            self.show_bubble("Wuf! 🐾")
        else:
            rand = random.random()
            if rand < 0.3:
                self.state = "sit"
                self.show_bubble("Happy! *wag* 😊")
            elif rand < 0.6:
                self.do_trick()
            else:
                dialogues = BREED_DIALOGUES.get(self.breed, ["Woof!"])
                self.show_bubble(random.choice(dialogues))
                self.frame += 1
        self.update()

    def do_trick(self):
        if self.state not in ["dragged", "falling", "trick"]:
            self.state = "trick"
            self.trick_angle = 0
            self.trick_y_offset = 0
            self.show_bubble("BACKFLIP! 🤸")
            print(f"[DEBUG] Starting trick! coordinates: x={self.x}, y={self.y}")

    def set_manual_state(self, choice):
        self.clear_active_behaviors()
        if choice == "sleep":
            self.state = "sleep"
            self.show_bubble("Going to sleep... 💤")
        elif choice == "sit":
            self.state = "sit"
            self.show_bubble("Sitting down.")
        elif choice == "wander":
            self.state = "idle"
            self.show_bubble("Wandering! 🐾")
        self.update()

    def clear_active_behaviors(self):
        if self.active_food:
            self.active_food.close()
            self.active_food = None
        if self.active_ball:
            self.active_ball.close()
            self.active_ball = None

    def change_breed(self, new_breed):
        self.breed = new_breed
        self.save_config()
        self.show_bubble(f"Woof! Am a {new_breed.capitalize()}! 🦊")
        self.update()

    def change_scale(self, new_scale):
        self.scale = new_scale
        self.width_val = self.base_width * self.scale
        self.height_val = self.base_height * self.scale
        
        if self.floor_y == self.default_floor_y:
            self.default_floor_y = self.screen_height - self.height_val - 80
            self.floor_y = self.default_floor_y
        else:
            self.floor_y = self.floor_y + (self.base_height * self.scale) - self.height_val
            
        self.setGeometry(int(self.x), int(self.y), self.width_val, self.height_val)
        
        self.save_config()
        self.show_bubble("Growing! 🌱")
        self.update()

    def set_floor(self):
        self.floor_y = self.y
        self.save_config()
        self.show_bubble("Floor level set! 📏")

    def reset_floor(self):
        self.floor_y = self.default_floor_y
        self.save_config()
        self.show_bubble("Floor reset! 🔄")

    def toggle_chatter(self):
        self.chatter_enabled = not self.chatter_enabled
        self.save_config()
        if self.chatter_enabled:
            self.show_bubble("Thoughts enabled! 💬")
        else:
            self.clear_bubble()
            self.update()

    def spawn_food(self):
        if self.active_food:
            return
        if self.state == "sleep":
            self.state = "idle"
        mouse_pos = QCursor.pos()
        spawn_x = max(10, min(self.screen_width - 16 * self.scale - 10, mouse_pos.x() - (8 * self.scale)))
        self.active_food = FoodBowl(self, spawn_x)
        self.show_bubble("*sniff* Food?! 🍖")

    def spawn_ball(self):
        if self.active_ball:
            return
        if self.state == "sleep":
            self.state = "idle"
        mouse_pos = QCursor.pos()
        spawn_x = max(10, min(self.screen_width - 16 * self.scale - 10, mouse_pos.x() - (8 * self.scale)))
        spawn_y = max(10, mouse_pos.y() - 20)
        self.active_ball = ToyBall(self, spawn_x, spawn_y)
        self.show_bubble("Ball! Let's play! ⚽")

    def show_bubble(self, text):
        if not self.chatter_enabled and text not in ["FLIP!", "Whoa! 😲", "Weee! 🪂", "*sniff* Food?! 🍖", "Ball! Let's play! ⚽"]:
            return
        self.bubble_active = True
        self.bubble_text = text
        self.bubble_timer = 40
        self.update()

    def clear_bubble(self):
        self.bubble_active = False
        self.bubble_text = ""

    def spawn_zzz(self):
        s = self.scale
        if self.direction == "right":
            x = 19 * s
        else:
            x = 5 * s
        y = 18 * s
        
        self.zzz_list.append({
            "x": float(x),
            "y": float(y),
            "char": random.choice(["z", "z", "Z"]),
            "size": random.choice([8, 10, 12]),
            "color": random.choice(["#5D9CEC", "#4A90E2", "#3BAFDA"]),
            "age": 0,
            "max_age": 12,
            "speed_x": random.uniform(0.6, 1.4) if self.direction == "right" else random.uniform(-1.4, -0.6),
            "speed_y": random.uniform(-1.5, -2.5)
        })

    def update_zzz(self):
        if self.state == "sleep":
            self.zzz_timer += 1
            if self.zzz_timer >= 12:
                self.spawn_zzz()
                self.zzz_timer = 0
        else:
            self.zzz_timer = 0
            self.zzz_list.clear()
            
        to_remove = []
        for z in self.zzz_list:
            z["age"] += 1
            z["x"] += z["speed_x"]
            z["y"] += z["speed_y"]
            
            if z["age"] == 4:
                z["char"] = "Z"
            elif z["age"] == 8:
                z["color"] = "#D1E8FF"
                
            if z["age"] >= z["max_age"]:
                to_remove.append(z)
                
        for z in to_remove:
            self.zzz_list.remove(z)

    def get_custom_shiba_sprite(self):
        state = self.state
        frame = self.frame
        
        # Determine prefix and frame count
        if state == "walk":
            prefix = "walk"
            frame_idx = frame % 10
        elif state == "chase":
            prefix = "run"
            frame_idx = frame % 10
        elif state == "sleep":
            prefix = "sleep"
            frame_idx = frame % 7
        elif state == "sit":
            prefix = "sit"
            frame_idx = frame % 10  # sit/petting has 10 frames
        elif state == "eat":
            prefix = "eat"
            frame_idx = frame % 6
        elif state == "dragged":
            prefix = "dragged"
            frame_idx = 0
        elif state == "falling":
            prefix = "falling"
            frame_idx = 0
        else: # idle, trick, etc.
            prefix = "idle"
            frame_idx = frame % 10
            
        # Use jump frame as base for trick rotation
        if state == "trick":
            prefix = "jump"
            frame_idx = 0
            
        filename = f"shiba_sprites/{prefix}_{frame_idx}.png"
        filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
        
        try:
            img = Image.open(filepath)
        except Exception:
            # Fallback to procedural shiba if custom sprites are missing
            return create_dog_sprite("shiba", state, frame, self.direction, self.scale)
            
        # Flip direction if facing left
        if self.direction == "left":
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
            
        # Resize to matching widget scale (24 * scale)
        target_size = 24 * self.scale
        img = img.resize((target_size, target_size), Image.Resampling.NEAREST)
        return img

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        
        # 1. Draw Bubble
        if self.bubble_active:
            s = self.scale
            bx1 = 1 * s
            by1 = int(0.5 * s)
            bx2 = 23 * s
            by2 = int(5.2 * s)
            
            if self.direction == "right":
                tx1, ty1 = 15 * s, by2
                tx2, ty2 = 17 * s, by2
                tx3, ty3 = 16 * s, int(12.0 * s)
            else:
                tx1, ty1 = 7 * s, by2
                tx2, ty2 = 9 * s, by2
                tx3, ty3 = 8 * s, int(12.0 * s)
                
            painter.setPen(QPen(QColor(0, 0, 0), 2))
            painter.setBrush(QBrush(QColor(255, 255, 255)))
            
            # Rect
            rect = QRectF(bx1, by1, bx2 - bx1, by2 - by1)
            painter.drawRect(rect)
            
            # Tail
            poly = QPolygonF([QPointF(tx1, ty1), QPointF(tx2, ty2), QPointF(tx3, ty3)])
            painter.drawPolygon(poly)
            
            # Merge lines
            painter.setPen(QPen(QColor(255, 255, 255), 2))
            painter.drawLine(QPointF(tx1 + 1, ty1), QPointF(tx2 - 1, ty2))
            
            # Text
            painter.setPen(QPen(QColor(0, 0, 0)))
            font_size = max(8, int(1.2 * s))
            painter.setFont(QFont("Courier", font_size, QFont.Weight.Bold))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self.bubble_text)
            
        # 2. Draw Zzz
        for z in self.zzz_list:
            painter.setPen(QPen(QColor(z["color"])))
            painter.setFont(QFont("Courier", z["size"], QFont.Weight.Bold))
            painter.drawText(int(z["x"]), int(z["y"]), z["char"])
            
        # 3. Draw Dog
        if self.breed == "shiba":
            img = self.get_custom_shiba_sprite()
        else:
            img = create_dog_sprite(
                breed=self.breed,
                state=self.state,
                frame=self.frame,
                direction=self.direction,
                scale=self.scale
            )
            
        if self.state == "trick":
            img = img.rotate(-self.trick_angle, Image.Resampling.NEAREST, expand=False)
            
        # Save to buffer and load safely in QImage
        byte_arr = io.BytesIO()
        img.save(byte_arr, format='PNG')
        qimg = QImage.fromData(byte_arr.getvalue())
        pixmap = QPixmap.fromImage(qimg)
        
        y_pos = self.scale * 12 + self.trick_y_offset
        painter.drawPixmap(0, y_pos, pixmap)

    def contextMenuEvent(self, event):
        self.show_menu(QCursor.pos())

    def show_menu(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #2F3542;
                color: #FFFFFF;
                border: 2px solid #57606F;
                border-radius: 6px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #70A1FF;
                color: #FFFFFF;
            }
            QMenu::separator {
                height: 1px;
                background-color: #57606F;
                margin: 4px 0px;
            }
        """)
        
        feed_act = menu.addAction("Feed Dog 🍖")
        feed_act.triggered.connect(self.spawn_food)
        
        ball_act = menu.addAction("Play Ball ⚽")
        ball_act.triggered.connect(self.spawn_ball)
        
        trick_act = menu.addAction("Perform Trick 🤸")
        trick_act.triggered.connect(self.do_trick)
        
        state_menu = menu.addMenu("Set State")
        state_menu.setStyleSheet(menu.styleSheet())
        
        sit_act = state_menu.addAction("Sit")
        sit_act.triggered.connect(lambda: self.set_manual_state("sit"))
        
        sleep_act = state_menu.addAction("Sleep")
        sleep_act.triggered.connect(lambda: self.set_manual_state("sleep"))
        
        wander_act = state_menu.addAction("Wander")
        wander_act.triggered.connect(lambda: self.set_manual_state("wander"))
        
        breed_menu = menu.addMenu("Change Breed")
        breed_menu.setStyleSheet(menu.styleSheet())
        
        shiba_act = breed_menu.addAction("Shiba Inu 🦊")
        shiba_act.triggered.connect(lambda: self.change_breed("shiba"))
        
        corgi_act = breed_menu.addAction("Corgi 🐶")
        corgi_act.triggered.connect(lambda: self.change_breed("corgi"))
        
        husky_act = breed_menu.addAction("Husky 🐺")
        husky_act.triggered.connect(lambda: self.change_breed("husky"))
        
        gold_act = breed_menu.addAction("Golden Retriever 🦮")
        gold_act.triggered.connect(lambda: self.change_breed("labrador"))
        
        size_menu = menu.addMenu("Size")
        size_menu.setStyleSheet(menu.styleSheet())
        
        s_act = size_menu.addAction("Tiny (Small)")
        s_act.triggered.connect(lambda: self.change_scale(4))
        
        m_act = size_menu.addAction("Medium")
        m_act.triggered.connect(lambda: self.change_scale(6))
        
        l_act = size_menu.addAction("Large")
        l_act.triggered.connect(lambda: self.change_scale(8))
        
        g_act = size_menu.addAction("Giant")
        g_act.triggered.connect(lambda: self.change_scale(10))
        
        menu.addSeparator()
        floor_act = menu.addAction("Set Floor Here 📏")
        floor_act.triggered.connect(self.set_floor)
        
        reset_floor_act = menu.addAction("Reset Floor 🔄")
        reset_floor_act.triggered.connect(self.reset_floor)
        
        chatter_label = "Disable Thoughts" if self.chatter_enabled else "Enable Thoughts"
        chatter_act = menu.addAction(chatter_label)
        chatter_act.triggered.connect(self.toggle_chatter)
        
        menu.addSeparator()
        close_act = menu.addAction("Close Buddy ❌")
        close_act.triggered.connect(self.close_app)
        
        menu.exec(pos)

    def update_loop(self):
        now = time.time()
        self.frame += 1
        
        # Speech Bubble
        if self.bubble_active:
            self.bubble_timer -= 1
            if self.bubble_timer <= 0:
                self.clear_bubble()
                
        # Zzz drift
        self.update_zzz()
        
        # State processing
        if self.state == "dragged":
            pass
            
        elif self.state == "falling":
            self.y_vel += self.gravity
            self.y += self.y_vel
            
            # Floor boundary
            if self.y >= self.floor_y:
                self.y = float(self.floor_y)
                self.y_vel = 0.0
                self.state = "idle"
                self.show_bubble("Safe landing! 🦘")
                self.frame = 0
                
            self.move(int(self.x), int(self.y))
            
        elif self.state == "trick":
            self.trick_angle += 30
            rad = math.radians(self.trick_angle)
            # Jump during first 180 deg, rotate in place during last 180 deg to prevent sinking below floor
            self.trick_y_offset = -int(math.sin(rad) * 45) if self.trick_angle <= 180 else 0
            
            if self.trick_angle >= 360:
                self.state = "idle"
                self.trick_angle = 0
                self.trick_y_offset = 0
                self.show_bubble("Tada! 🌟")
                
        elif self.state == "eat":
            if not self.active_food:
                self.state = "idle"
            else:
                self.eat_timer += 1
                if self.eat_timer == 10:
                    self.active_food.set_frame(1)
                elif self.eat_timer >= 25:
                    self.active_food.set_frame(2)
                    self.show_bubble("Delicious! Yum! 😋")
                    self.active_food.close()
                    self.active_food = None
                    self.state = "idle"
                    self.eat_timer = 0
                    
        elif self.active_food:
            target_x = self.active_food.x + (8 * self.active_food.scale) - (12 * self.scale)
            dx = target_x - self.x
            
            if abs(dx) < 12:
                self.state = "eat"
                self.eat_timer = 0
                self.direction = "right" if dx >= 0 else "left"
            else:
                self.state = "chase"
                self.direction = "right" if dx > 0 else "left"
                self.x += self.chase_speed if dx > 0 else -self.chase_speed
                
            self.y = float(self.floor_y)
            self.move(int(self.x), int(self.y))
            
        elif self.active_ball:
            target_x = self.active_ball.x + (8 * self.active_ball.scale) - (12 * self.scale)
            dx = target_x - self.x
            
            if abs(dx) < 20:
                self.state = "chase"
                kick_dir = 1 if dx >= 0 else -1
                self.active_ball.kick(kick_dir)
                self.show_bubble(random.choice(["*kick!* ⚽", "Get it! 🐾", "Gotcha!"]))
                self.direction = "right" if kick_dir > 0 else "left"
            else:
                self.state = "chase"
                self.direction = "right" if dx > 0 else "left"
                self.x += self.chase_speed if dx > 0 else -self.chase_speed
                
            self.y = float(self.floor_y)
            self.move(int(self.x), int(self.y))
            
        else:
            # Wander AI
            if now - self.last_state_change > random.uniform(3.0, 7.0):
                self.last_state_change = now
                self.state = random.choice(["idle", "walk", "walk", "sit", "sleep"])
                self.frame = 0
                
                if self.state == "walk":
                    self.direction = random.choice(["left", "right"])
                elif self.state == "sleep":
                    self.show_bubble("Zzz... 😴")
                elif self.state == "sit":
                    if random.random() < 0.4:
                        dialogues = BREED_DIALOGUES.get(self.breed, ["Woof!"])
                        self.show_bubble(random.choice(dialogues))
                        
            if self.state == "walk":
                dist = self.speed if self.direction == "right" else -self.speed
                self.x += dist
                
                # Check boundaries
                if self.x <= 0:
                    self.x = 0.0
                    self.direction = "right"
                elif self.x >= self.screen_width - self.width_val:
                    self.x = float(self.screen_width - self.width_val)
                    self.direction = "left"
                    
            self.y = float(self.floor_y)
            self.move(int(self.x), int(self.y))
            
        self.update()

    def close_app(self):
        self.clear_active_behaviors()
        self.close()
        QApplication.quit()
        sys.exit(0)


class FoodBowl(QWidget):
    def __init__(self, parent, x):
        super().__init__()
        self.parent = parent
        self.scale = parent.scale
        self.size = 16 * self.scale
        self.x = float(x)
        
        dog_bottom = parent.floor_y + (parent.base_height * parent.scale)
        self.y = float(dog_bottom - self.size)
        
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | 
                            Qt.WindowType.WindowStaysOnTopHint | 
                            Qt.WindowType.ToolTip |
                            Qt.WindowType.NoDropShadowWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setGeometry(int(self.x), int(self.y), self.size, self.size)
        
        self.frame = 0
        self.show()
        
    def set_frame(self, frame):
        self.frame = frame
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        img = create_food_bowl_sprite(self.frame, self.scale)
        
        byte_arr = io.BytesIO()
        img.save(byte_arr, format='PNG')
        qimg = QImage.fromData(byte_arr.getvalue())
        pixmap = QPixmap.fromImage(qimg)
        painter.drawPixmap(0, 0, pixmap)


class ToyBall(QWidget):
    def __init__(self, parent, x, y):
        super().__init__()
        self.parent = parent
        self.scale = parent.scale
        self.size = 16 * self.scale
        self.x = float(x)
        self.y = float(y)
        self.x_vel = 0.0
        self.y_vel = 0.0
        self.drag_offset = QPoint(0, 0)
        self.is_dragged = False
        self.angle = 0.0
        self.rotation_speed = 0.0
        
        self.last_x = self.x
        self.last_y = self.y
        self.last_time = time.time()
        self.lifetime = 15.0
        
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | 
                            Qt.WindowType.WindowStaysOnTopHint | 
                            Qt.WindowType.ToolTip |
                            Qt.WindowType.NoDropShadowWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setGeometry(int(self.x), int(self.y), self.size, self.size)
        
        # Physics timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.physics_loop)
        self.timer.start(20) # 20ms
        
        self.show()
        
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_dragged = True
            self.drag_offset = event.position().toPoint()
            self.x_vel = 0.0
            self.y_vel = 0.0
            self.last_x = self.x
            self.last_y = self.y
            self.last_time = time.time()
            
    def mouseMoveEvent(self, event):
        if self.is_dragged and event.buttons() & Qt.MouseButton.LeftButton:
            new_pos = event.globalPosition().toPoint() - self.drag_offset
            self.move(new_pos)
            self.x = float(new_pos.x())
            self.y = float(new_pos.y())
            
            now = time.time()
            dt = now - self.last_time
            if dt > 0.005:
                self.x_vel = (self.x - self.last_x) / (dt * 70.0)
                self.y_vel = (self.y - self.last_y) / (dt * 70.0)
                
                self.x_vel = max(-16.0, min(16.0, self.x_vel))
                self.y_vel = max(-16.0, min(16.0, self.y_vel))
                
            self.last_x = self.x
            self.last_y = self.y
            self.last_time = now
            self.update()
            
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_dragged = False
            self.last_time = time.time()
            
    def kick(self, direction):
        self.x_vel = direction * random.uniform(6.5, 9.0)
        self.y_vel = random.uniform(-4.0, -2.5)
        self.rotation_speed = self.x_vel * 3.0
        self.lifetime = 15.0

    def paintEvent(self, event):
        painter = QPainter(self)
        img = create_ball_sprite(self.angle, self.scale)
        
        byte_arr = io.BytesIO()
        img.save(byte_arr, format='PNG')
        qimg = QImage.fromData(byte_arr.getvalue())
        pixmap = QPixmap.fromImage(qimg)
        painter.drawPixmap(0, 0, pixmap)

    def physics_loop(self):
        if not self.is_dragged:
            # Gravity
            self.y_vel += 0.8
            # Friction
            self.x_vel *= 0.985
            self.rotation_speed *= 0.985
            
            # Update coords
            self.x += self.x_vel
            self.y += self.y_vel
            
            # Floor bounce
            dog_bottom = self.parent.floor_y + (self.parent.base_height * self.scale)
            ball_floor_y = dog_bottom - self.size
            
            if self.y >= ball_floor_y:
                self.y = float(ball_floor_y)
                if abs(self.y_vel) > 2.0:
                    self.y_vel = -self.y_vel * 0.55
                    self.rotation_speed = self.x_vel * 2.0
                else:
                    self.y_vel = 0.0
                    self.rotation_speed = self.x_vel * 1.5
                    
            # Walls bounds
            if self.x <= 0:
                self.x = 0.0
                self.x_vel = -self.x_vel * 0.65
                self.rotation_speed = -self.rotation_speed * 0.65
            elif self.x >= self.parent.screen_width - self.size:
                self.x = float(self.parent.screen_width - self.size)
                self.x_vel = -self.x_vel * 0.65
                self.rotation_speed = -self.rotation_speed * 0.65
                
            self.move(int(self.x), int(self.y))
            
            # Spin rotation
            self.angle = (self.angle + self.rotation_speed) % 360
            self.update()
            
            if abs(self.x_vel) < 0.15 and abs(self.y_vel) < 0.15:
                self.lifetime -= 0.02
            else:
                self.lifetime = 15.0
        else:
            self.lifetime = 15.0
            
        if self.lifetime <= 0:
            self.close()
            if self.parent.active_ball == self:
                self.parent.active_ball = None

def main():
    app = QApplication(sys.argv)
    pet = DesktopPetApp()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
