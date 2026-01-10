import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

class ResultsScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#F8F9FA")
        self.controller = controller
        self.current_page = 1
        self.items_per_page = 4  # 4 matches per page
        self.total_pages = 1
        
        # Logo Section
        try:
            original_img = Image.open("assets/logo.png")
            target_width = 300
            w_percent = (target_width / float(original_img.size[0]))
            target_height = int((float(original_img.size[1]) * float(w_percent)))
            
            img = original_img.resize((target_width, target_height), Image.Resampling.LANCZOS)
            self.logo_img = ImageTk.PhotoImage(img)
            logo_frame = tk.Frame(self, bg="#FFFFFF")
            logo_frame.pack(fill="x", pady=(20, 0))
            tk.Label(logo_frame, image=self.logo_img, bg="white").pack()
        except Exception as e:
            tk.Label(self, text="[ LOGO MISSING ]", bg="white", fg="red").pack(pady=20)
        
        # Top navigation bar
        nav_frame = tk.Frame(self, bg="#5D318F", height=60)
        nav_frame.pack(fill="x")
        nav_frame.pack_propagate(False)
        
        tk.Label(nav_frame, text="FINAL MATCH SCHEDULE", 
                 font=("Helvetica", 20, "bold"), bg="#5D318F", fg="#FFCC00").pack(side="left", padx=40, pady=15)
        
        # Navigation buttons
        btn_frame = tk.Frame(nav_frame, bg="#5D318F")
        btn_frame.pack(side="right", padx=40, pady=15)
        
        tk.Button(btn_frame, text="TIE SHEET", font=("Helvetica", 10, "bold"),
                  bg="#FFCC00", fg="#5D318F", bd=0, padx=20, pady=8,
                  command=lambda: controller.show_frame("DrawScreen")).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="INTRO", font=("Helvetica", 10, "bold"),
                  bg="#FFFFFF", fg="#5D318F", bd=0, padx=20, pady=8,
                  command=lambda: controller.show_frame("IntroScreen")).pack(side="left", padx=5)

    def get_total_pages(self):
        """Calculate total number of pages needed"""
        total_matches = len(self.controller.matches)
        if total_matches == 0:
            return 1
        return (total_matches + self.items_per_page - 1) // self.items_per_page

    def get_matches_for_page(self, page):
        """Get matches for specific page"""
        start_idx = (page - 1) * self.items_per_page
        end_idx = start_idx + self.items_per_page
        return self.controller.matches[start_idx:end_idx]

    def show_page(self, page):
        """Display specific page"""
        self.current_page = page
        self.refresh()

    def refresh(self):
        # Only refresh the content area, keep logo and nav
        # Remove old content widgets (skip first 2 which are logo and nav)
        widgets = self.winfo_children()
        for w in widgets[2:]:
            w.destroy()
        
        self.total_pages = self.get_total_pages()
        
        # Main content container
        content_frame = tk.Frame(self, bg="#F8F9FA")
        content_frame.pack(fill="both", expand=True, padx=50, pady=10)
        
        # Get matches for current page
        matches_on_page = self.get_matches_for_page(self.current_page)
        
        if not matches_on_page:
            tk.Label(content_frame, text="No matches yet", font=("Helvetica", 14), 
                    bg="#F8F9FA", fg="#5D318F").pack(pady=50)
        else:
            # Display matches
            for i, m in enumerate(matches_on_page):
                global_index = (self.current_page - 1) * self.items_per_page + i + 1
                
                # Match card container
                match_container = tk.Frame(content_frame, bg="#F8F9FA")
                match_container.pack(fill="x", pady=10)
                
                # Match header with number
                match_header = tk.Frame(match_container, bg="#5D318F")
                match_header.pack(fill="x", padx=0)
                tk.Label(match_header, text=f"MATCH #{global_index}", 
                        font=("Helvetica", 11, "bold"), bg="#5D318F", fg="#FFCC00").pack(side="left", padx=15, pady=6)
                
                # Teams row - side by side
                teams_row = tk.Frame(match_container, bg="#F8F9FA")
                teams_row.pack(fill="both", expand=True, padx=0, pady=8)
                
                # Team A Card
                team_a_card = tk.Frame(teams_row, bg="#FFFFFF", relief="solid", bd=1)
                team_a_card.pack(side="left", fill="both", expand=True, padx=(0, 5))
                
                tk.Label(team_a_card, text=m['team_a'], 
                        font=("Helvetica", 16, "bold"), bg="#FFFFFF", fg="#5D318F").pack(fill="both", expand=True, padx=15, pady=12)
                
                # VS Separator in center
                vs_sep = tk.Label(teams_row, text="VS", 
                                 font=("Impact", 18, "bold"), bg="#F8F9FA", fg="#D8248C")
                vs_sep.pack(side="left", padx=10)
                
                # Team B Card
                team_b_card = tk.Frame(teams_row, bg="#FFFFFF", relief="solid", bd=1)
                team_b_card.pack(side="left", fill="both", expand=True, padx=(5, 0))
                
                tk.Label(team_b_card, text=m['team_b'], 
                        font=("Helvetica", 16, "bold"), bg="#FFFFFF", fg="#5D318F").pack(fill="both", expand=True, padx=15, pady=12)
        
        # Footer with pagination and buttons
        footer_frame = tk.Frame(self, bg="#F8F9FA")
        footer_frame.pack(fill="x", pady=20, padx=50)
        
        # Pagination buttons (left side)
        pagination_frame = tk.Frame(footer_frame, bg="#F8F9FA")
        pagination_frame.pack(side="left", pady=10)
        
        # Previous button - Always visible, disabled on page 1
        prev_state = "normal" if self.current_page > 1 else "disabled"
        prev_color = "#D8248C" if self.current_page > 1 else "#FFFFFF"
        prev_fg = "white" if self.current_page > 1 else "#CCCCCC"
        tk.Button(pagination_frame, text="◀ PREV", font=("Helvetica", 9, "bold"),
                 bg=prev_color, fg=prev_fg, bd=0, padx=12, pady=6, state=prev_state,
                 command=lambda: self.show_page(self.current_page - 1)).pack(side="left", padx=5)
        
        # Page numbers
        for page_num in range(1, self.total_pages + 1):
            if page_num == self.current_page:
                tk.Button(pagination_frame, text=str(page_num), font=("Helvetica", 9, "bold"),
                         bg="#FFCC00", fg="#5D318F", bd=0, padx=10, pady=6, relief="sunken").pack(side="left", padx=2)
            else:
                tk.Button(pagination_frame, text=str(page_num), font=("Helvetica", 9),
                         bg="#4A2772", fg="#FFCC00", bd=1, padx=10, pady=6,
                         command=lambda p=page_num: self.show_page(p)).pack(side="left", padx=2)
        
        # Next button - Always visible, disabled on last page
        next_state = "normal" if self.current_page < self.total_pages else "disabled"
        next_color = "#D8248C" if self.current_page < self.total_pages else "#FFFFFF"
        next_fg = "white" if self.current_page < self.total_pages else "#CCCCCC"
        tk.Button(pagination_frame, text="NEXT ▶", font=("Helvetica", 9, "bold"),
                 bg=next_color, fg=next_fg, bd=0, padx=12, pady=6, state=next_state,
                 command=lambda: self.show_page(self.current_page + 1)).pack(side="left", padx=5)
        
        # Back button (right side)
        tk.Button(footer_frame, text="← BACK TO DRAW", font=("Helvetica", 11, "bold"), 
                 bg="#FFCC00", fg="#5D318F", bd=0, padx=25, pady=10,
                 command=lambda: self.controller.show_frame("DrawScreen")).pack(side="right", pady=10)