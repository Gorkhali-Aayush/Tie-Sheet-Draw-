import tkinter as tk
from PIL import Image, ImageTk

class IntroScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#FFFFFF")
        self.controller = controller

        # Logo Implementation (Strict Aspect Ratio for 1127x272)
        try:
            original_img = Image.open("assets/logo.png")
            # Calculate Scale: We want a width of 600px
            target_width = 600
            w_percent = (target_width / float(original_img.size[0]))
            target_height = int((float(original_img.size[1]) * float(w_percent)))
            
            img = original_img.resize((target_width, target_height), Image.Resampling.LANCZOS)
            self.logo_img = ImageTk.PhotoImage(img)
            tk.Label(self, image=self.logo_img, bg="white").pack(pady=(150, 40))
        except Exception as e:
            tk.Label(self, text="[ LOGO MISSING ]", bg="white", fg="red").pack(pady=100)

        # Content
        tk.Label(self, text="INTRA-COLLAGE TOURNAMENT", 
                 font=("Helvetica", 32, "bold"), bg="white", fg="#5D318F").pack()
        
        tk.Label(self, text="Tie Sheet Draw", 
                 font=("Helvetica", 12), bg="white", fg="#808285").pack(pady=10)

        # Premium Button
        btn = tk.Button(self, text="START THE DRAW", font=("Helvetica", 12, "bold"),
                        bg="#D8248C", fg="white", padx=40, pady=15, bd=0, 
                        cursor="hand2", activebackground="#FFCC00",
                        command=lambda: controller.show_frame("DrawScreen"))
        btn.pack(pady=60)