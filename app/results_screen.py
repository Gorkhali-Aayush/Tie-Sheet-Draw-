import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import json
from datetime import datetime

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

    def download_results_json(self):
        """Download all matches as JSON file"""
        if not self.controller.matches:
            messagebox.showwarning("No Data", "No matches to download!")
            return
        
        # Create a dialog to ask for title
        dialog = tk.Toplevel(self)
        dialog.title("Download Results")
        dialog.geometry("400x150")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # Center the dialog on screen
        dialog.update_idletasks()
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        window_width = 400
        window_height = 150
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        dialog.geometry(f"400x150+{x}+{y}")
        
        # Label
        tk.Label(dialog, text="Enter the title for this tournament result:", 
                font=("Helvetica", 11), fg="#5D318F").pack(pady=10)
        
        # Entry field
        title_entry = tk.Entry(dialog, font=("Helvetica", 10), width=40)
        title_entry.pack(pady=5, padx=20)
        title_entry.focus()
        
        def on_confirm():
            title = title_entry.get().strip()
            if not title:
                messagebox.showwarning("Empty Title", "Please enter a title!")
                return
            
            dialog.destroy()
            
            # Open file dialog to select save location
            file_name = f"{title}_tournament_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            file_path = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                initialfile=file_name
            )
            
            if file_path:
                try:
                    # Create a structured data with metadata
                    data = {
                        "tournament_title": title,
                        "tournament_name": "Happy Hour Futsal Tournament",
                        "generated_at": datetime.now().isoformat(),
                        "total_matches": len(self.controller.matches),
                        "matches": self.controller.matches
                    }
                    
                    # Write to file
                    with open(file_path, 'w') as f:
                        json.dump(data, f, indent=2)
                    
                    # Clear all data after successful save - fresh system
                    self.controller.matches = []
                    self.controller.teams_pool = []
                    self.controller.saved_matches_count = 0
                    
                    # Clear the matches.json file
                    with open('data/matches.json', 'w') as f:
                        json.dump([], f, indent=4)
                    
                    messagebox.showinfo("Success", f"Results downloaded successfully!\n\nSystem cleared for new tournament.")
                    
                    # Refresh the screen to show empty state
                    self.refresh()
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to download results:\n{str(e)}")
        
        # Buttons frame
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=15)
        
        tk.Button(btn_frame, text="Download", font=("Helvetica", 10, "bold"),
                 bg="#5D318F", fg="#FFCC00", bd=0, padx=20, pady=6,
                 command=on_confirm).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Cancel", font=("Helvetica", 10, "bold"),
                 bg="#CCCCCC", fg="#5D318F", bd=0, padx=20, pady=6,
                 command=dialog.destroy).pack(side="left", padx=5)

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
                
                # Match card container with fixed height
                match_container = tk.Frame(content_frame, bg="#F8F9FA", height=100)
                match_container.pack(fill="x", pady=10)
                match_container.pack_propagate(False)
                
                # Match header with number
                match_header = tk.Frame(match_container, bg="#5D318F")
                match_header.pack(fill="x", padx=0)
                tk.Label(match_header, text=f"MATCH #{global_index}", 
                        font=("Helvetica", 11, "bold"), bg="#5D318F", fg="#FFCC00").pack(side="left", padx=15, pady=6)
                
                # Teams row - side by side
                teams_row = tk.Frame(match_container, bg="#F8F9FA")
                teams_row.pack(fill="both", expand=True, padx=0, pady=8)
                
                # Team A Card with fixed height
                team_a_card = tk.Frame(teams_row, bg="#FFFFFF", relief="solid", bd=1, height=60)
                team_a_card.pack(side="left", fill="both", expand=True, padx=(0, 5))
                team_a_card.pack_propagate(False)
                
                tk.Label(team_a_card, text=m['team_a'], 
                        font=("Helvetica", 14, "bold"), bg="#FFFFFF", fg="#5D318F").pack(fill="both", expand=True, padx=15, pady=8)
                
                # VS Separator in center
                vs_sep = tk.Label(teams_row, text="VS", 
                                 font=("Impact", 16, "bold"), bg="#F8F9FA", fg="#D8248C")
                vs_sep.pack(side="left", padx=10)
                
                # Team B Card with fixed height
                team_b_card = tk.Frame(teams_row, bg="#FFFFFF", relief="solid", bd=1, height=60)
                team_b_card.pack(side="left", fill="both", expand=True, padx=(5, 0))
                team_b_card.pack_propagate(False)
                
                tk.Label(team_b_card, text=m['team_b'], 
                        font=("Helvetica", 14, "bold"), bg="#FFFFFF", fg="#5D318F").pack(fill="both", expand=True, padx=15, pady=8)
        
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
        
        # Right side buttons frame
        right_buttons_frame = tk.Frame(footer_frame, bg="#F8F9FA")
        right_buttons_frame.pack(side="right", pady=10)
        
        # Download JSON button
        tk.Button(right_buttons_frame, text="⬇ DOWNLOAD JSON", font=("Helvetica", 10, "bold"), 
                 bg="#5D318F", fg="#FFCC00", bd=0, padx=15, pady=8,
                 command=self.download_results_json).pack(side="left", padx=5)
        
        # Back button
        tk.Button(right_buttons_frame, text="← BACK TO DRAW", font=("Helvetica", 11, "bold"), 
                 bg="#FFCC00", fg="#5D318F", bd=0, padx=25, pady=10,
                 command=lambda: self.controller.show_frame("DrawScreen")).pack(side="left", padx=5)