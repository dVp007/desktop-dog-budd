import tkinter as tk

def main():
    root = tk.Tk()
    root.overrideredirect(True)
    root.geometry("300x300+400+400")
    
    # On macOS, these attributes make the window completely transparent
    root.config(bg='systemTransparent')
    
    # Canvas with systemTransparent background
    canvas = tk.Canvas(root, bg='systemTransparent', highlightthickness=0)
    canvas.pack(fill=tk.BOTH, expand=True)
    
    # Draw a colored circle to make sure we can see something
    canvas.create_oval(50, 50, 250, 250, fill="orange", outline="black", width=4)
    canvas.create_text(150, 150, text="Transparent!", fill="black", font=("Arial", 16, "bold"))
    
    # Auto close after 4 seconds so it doesn't block forever
    root.after(4000, root.destroy)
    root.mainloop()

if __name__ == '__main__':
    main()
