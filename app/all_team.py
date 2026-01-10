import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import json
import os

class AllTeamsScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#F8F9FA")
        self.controller = controller
        self.all_teams = []
        self.filtered_teams = []
        
        self.load_teams()
        
        # Logo Section
        self.create_logo_section()
        
        # Header Bar with Search (Simplified)
        self.create_header_section()
        
        # Scrollable Container
        self.create_scrollable_container()
        
        self.display_all_teams()

    def create_logo_section(self):
        logo_frame = tk.Frame(self, bg="#F8F9FA")
        logo_frame.pack(pady=10)
        try:
            if os.path.exists("assets/logo.png"):
                original_img = Image.open("assets/logo.png")
                img = original_img.resize((200, 80), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                tk.Label(logo_frame, image=self.logo_img, bg="#F8F9FA").pack()
            else:
                raise FileNotFoundError
        except Exception:
            tk.Label(logo_frame, text="🏆 REGISTERED TEAMS", 
                     font=("Helvetica", 24, "bold"), bg="#F8F9FA", fg="#5D318F").pack()

    def create_header_section(self):
        nav_frame = tk.Frame(self, bg="#5D318F", height=60)
        nav_frame.pack(fill="x")
        nav_frame.pack_propagate(False)
        
        # Total Count Badge
        self.count_var = tk.StringVar(value=f"{len(self.all_teams)} TEAMS")
        count_badge = tk.Frame(nav_frame, bg="#FFCC00", padx=12, pady=3)
        count_badge.pack(side="left", padx=30)
        tk.Label(count_badge, textvariable=self.count_var, 
                 font=("Helvetica", 10, "bold"), bg="#FFCC00", fg="#5D318F").pack()
        
        # Search Entry
        search_container = tk.Frame(nav_frame, bg="#5D318F")
        search_container.pack(side="left", expand=True)
        
        tk.Label(search_container, text="🔍", font=("Helvetica", 12), bg="#5D318F", fg="white").pack(side="left", padx=5)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.filter_teams)
        
        search_entry = tk.Entry(search_container, textvariable=self.search_var, 
                                font=("Helvetica", 11), width=30, bd=0, highlightthickness=1)
        search_entry.pack(side="left", ipady=3)
        
        # Back Button
        tk.Button(nav_frame, text="BACK TO DRAW", font=("Helvetica", 9, "bold"),
                  bg="#D8248C", fg="white", bd=0, padx=20, pady=8,
                  command=lambda: self.controller.show_frame("DrawScreen")).pack(side="right", padx=30)

    def create_scrollable_container(self):
        container = tk.Frame(self, bg="#F8F9FA")
        container.pack(fill="both", expand=True, padx=40, pady=20)

        self.canvas = tk.Canvas(container, bg="#F8F9FA", highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="#F8F9FA")

        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        # Grid Stretching Bindings
        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width))
        
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

    def load_teams(self):
        try:
            with open("data/teams.json", "r") as f:
                self.all_teams = sorted(json.load(f))
            self.filtered_teams = self.all_teams.copy()
        except:
            self.all_teams = []
            self.filtered_teams = []

    def filter_teams(self, *args):
        query = self.search_var.get().lower()
        self.filtered_teams = [t for t in self.all_teams if query in t.lower()]
        self.count_var.set(f"{len(self.filtered_teams)} FOUND")
        self.display_all_teams()

    def display_all_teams(self):
        # Clear existing cards
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        # Fixed 8-column layout
        for i in range(8):
            self.scrollable_frame.grid_columnconfigure(i, weight=1, uniform="team_grid")

        if not self.filtered_teams:
            tk.Label(self.scrollable_frame, text="No teams found.", font=("Helvetica", 12), 
                     bg="#F8F9FA", fg="#666666").pack(pady=50)
            return

        for i, team in enumerate(self.filtered_teams):
            row = i // 8
            col = i % 8
            
            # Team Card: Fixed Size, Professional styling
            card = tk.Frame(self.scrollable_frame, bg="white", 
                            highlightbackground="#D1D9E0", highlightthickness=1,
                            height=85) # Fixed height
            card.grid(row=row, column=col, padx=4, pady=4, sticky="nsew")
            card.grid_propagate(False) # Maintains the fixed box size
            
            # Team Name (Strictly Centered)
            team_name = team.upper() if isinstance(team, str) else team.get('name', '').upper()
            tk.Label(card, text=team_name, 
                     font=("Helvetica", 9, "bold"), 
                     bg="white", fg="#333333", 
                     wraplength=110, justify="center").place(relx=0.5, rely=0.5, anchor="center")