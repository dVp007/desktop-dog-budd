# 🐶 Desktop Pixel Dog Buddy

An interactive, animated retro pixel art dog buddy that wanders around, plays, sleeps, and performs tricks directly on your macOS desktop!

---

## ✨ Features

- **🐕 Multiple Breeds**: Toggle between 4 breeds, each with their own custom colors, proportions, and unique thoughts:
  - **Shiba Inu** 🦊 (Doge memes, curls, loaded with 52 custom pixel-art animation frames!)
  - **Corgi** 🐶 (Stubby legs, big pointy ears, sploots)
  - **Husky** 🐺 (Cool grey coat, howling nature)
  - **Golden Retriever** 🦮 (Happy puppy, collar bells)
- **❤️ Pixel-Perfect Hover Petting**: Move your mouse cursor over your buddy. It triggers a pixel-perfect petting reaction—the dog sits, turns, pants happily, and shows a heart bubble.
- **⚙️ Dynamic Physics**: Drag and toss your pet! They experience gravity and will slide/fall until they land back on the floor.
- **🥩 Interactive Feeding**: Spawn a pixel-art food bowl. Your buddy will run to it, eat the food (with munching animations and tongue-out effects), and clean up the bowl.
- **⚽ Drag-and-Throw Ball**: Spawn a toy ball that rolls and bounces with physics. Click and drag the ball to fling it across the screen. Your buddy will sprint after it and kick/push it back and forth!
- **💤 Sleep Mode**: Watch your pet curl up, close their eyes, and dream with animated rising "Zzz..." particles (and custom breathing chest-bobs for the Shiba Inu!).
- **🤸 Flip Tricks**: Double-click your pet to see them perform a 360-degree backflip.
- **💬 Bubble Thoughts**: Pets speak their minds via retro-styled speech bubbles. Includes breed-specific thoughts!
- **📏 Flexible Floor Positioning**: Drag your pet anywhere (e.g. on top of your Mac Dock or Menu Bar) and select "Set Floor Here" to make them wander on that level.
- **💾 Auto-Saved Settings**: Automatically remembers your breed, pet size, floor height, and preferences.

---

## 🕹️ Controls

| Action | Control | Description |
|---|---|---|
| **Drag** | `Left-click + Drag` | Pick up and drag your buddy. Release to let them fall! |
| **Pet / Pant** | `Hover Mouse` | Hover over the dog's pixels to pet it (sit and pant happily). |
| **Bark / sit** | `Left-click` | Click your buddy to get a reaction (barking, wagging, sitting, standing). |
| **Perform Trick** | `Double-click` | Triggers a backflip! 🤸 |
| **Context Menu** | `Right-click` (or `Two-finger click`) | Open controls to feed, play, change breed, adjust size, or exit. |
| **Throw Ball** | `Left-click + Drag` (on ball) | Drag the ball and throw it! Velocity is calculated on release. |

---

## 🚀 How to Run

1. Install PySide6 and Pillow:
   ```bash
   pip install PySide6 Pillow
   ```
2. (Optional) Re-extract custom Shiba sprites from your downloads folder:
   ```bash
   python3 extract_user_sprites.py
   ```
3. Run the startup script to launch in the background:
   ```bash
   ./start.sh
   ```
   Or run directly with python:
   ```bash
   python3 main.py
   ```

---

## 🛠️ Customization

Through the right-click context menu, you can configure:
- **Size (Scale)**: Resize your buddy from *Tiny (Small)*, *Medium (Default)*, *Large*, to *Giant*.
- **Floor Level**: Set your pet's floor dynamically using **"Set Floor Here"** or restore default using **"Reset Floor"**.
- **Chatter Thoughts**: Toggle thoughts on/off to keep them silent.

*Made with python3, PySide6, and Pillow.*
