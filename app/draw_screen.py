import tkinter as tk
from tkinter import messagebox, Toplevel
import random
import json
import os
from PIL import Image, ImageTk
import threading
import time

class DrawScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#F8F9FA")
        self.controller = controller
        
        # Variable to track which input field is selected
        self.selected_input = tk.StringVar(value="A")  # Default to Team A
        
        # Logo Section
        try:
            original_img = Image.open("assets/logo.png")
            # Calculate Scale: We want a width of 300px (50% smaller than 600px)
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
        
        tk.Label(nav_frame, text="TIE SHEET DRAW", 
                 font=("Helvetica", 20, "bold"), bg="#5D318F", fg="#FFCC00").pack(side="left", padx=40, pady=15)
        
        # Navigation buttons
        btn_frame = tk.Frame(nav_frame, bg="#5D318F")
        btn_frame.pack(side="right", padx=40, pady=15)
        
        tk.Button(btn_frame, text="VIEW RESULTS", font=("Helvetica", 10, "bold"),
                  bg="#FFCC00", fg="#5D318F", bd=0, padx=20, pady=8,
                  command=lambda: controller.show_frame("ResultsScreen")).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="ALL TEAMS", font=("Helvetica", 10, "bold"),
                  bg="#D8248C", fg="#FFFFFF", bd=0, padx=20, pady=8,
                  command=lambda: controller.show_frame("AllTeamsScreen")).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="INTRO", font=("Helvetica", 10, "bold"),
                  bg="#FFFFFF", fg="#5D318F", bd=0, padx=20, pady=8,
                  command=lambda: controller.show_frame("IntroScreen")).pack(side="left", padx=5)
        
        # Main container with three columns
        main_container = tk.Frame(self, bg="#F8F9FA")
        main_container.pack(fill="both", expand=True, padx=40, pady=20)
        
        # Left Panel - Remaining Teams
        self.left_panel = tk.Frame(main_container, bg="#FFFFFF", relief="ridge", bd=2)
        self.left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        tk.Label(self.left_panel, text="REMAINING TEAMS", font=("Helvetica", 16, "bold"), 
                 bg="#FFFFFF", fg="#5D318F").pack(pady=(20, 10))
        
        # Team selection radio buttons
        selection_frame = tk.Frame(self.left_panel, bg="#FFFFFF")
        selection_frame.pack(pady=(0, 10))
        self.selected_input = tk.StringVar(value="B")
        
        tk.Label(selection_frame, text="Click to assign to:", bg="#FFFFFF", fg="#5D318F", 
                font=("Helvetica", 10)).pack(side="left", padx=10)
        
        tk.Radiobutton(selection_frame, text="Team A", variable=self.selected_input, value="A",
                      bg="#FFFFFF", fg="#5D318F", font=("Helvetica", 10),
                      selectcolor="#FFFFFF", activebackground="#FFFFFF").pack(side="left", padx=5)
        
        tk.Radiobutton(selection_frame, text="Team B", variable=self.selected_input, value="B",
                      bg="#FFFFFF", fg="#5D318F", font=("Helvetica", 10),
                      selectcolor="#FFFFFF", activebackground="#FFFFFF").pack(side="left", padx=5)
        
        # Scrollable list for remaining teams
        self.remaining_canvas = tk.Canvas(self.left_panel, bg="#FFFFFF", highlightthickness=0)
        self.remaining_scroll_y = tk.Scrollbar(self.left_panel, orient="vertical", command=self.remaining_canvas.yview)
        self.remaining_frame = tk.Frame(self.remaining_canvas, bg="#FFFFFF")
        
        self.remaining_canvas.create_window((0, 0), window=self.remaining_frame, anchor="nw")
        self.remaining_canvas.configure(yscrollcommand=self.remaining_scroll_y.set)
        
        self.remaining_canvas.pack(side="left", fill="both", expand=True, padx=20, pady=(0, 20))
        self.remaining_scroll_y.pack(side="right", fill="y", pady=(0, 20))
        
        # Middle Panel - Randomizer
        self.middle_panel = tk.Frame(main_container, bg="#5D318F", width=400)
        self.middle_panel.pack(side="left", fill="y", padx=10)
        self.middle_panel.pack_propagate(False)
        
        # --- Randomizer Component ---
        tk.Label(self.middle_panel, text="MATCH RANDOMIZER", font=("Helvetica", 16, "bold"), 
                 bg="#5D318F", fg="#FFCC00").pack(pady=(40, 20))
        
        self.roll_label = tk.Label(self.middle_panel, text="READY TO PICK", font=("Helvetica", 14), 
                                   bg="#4A2772", fg="#FFFFFF", pady=20)
        self.roll_label.pack(fill="x", padx=30, pady=10)

        self.generate_btn = tk.Button(self.middle_panel, text="GENERATE TEAM", font=("Helvetica", 10, "bold"),
                  bg="#FFCC00", fg="#5D318F", bd=0, pady=10, 
                  command=self.start_roll_team)
        self.generate_btn.pack(fill="x", padx=30)

        # --- Input Section ---
        tk.Frame(self.middle_panel, bg="#FFFFFF", height=1).pack(fill="x", pady=40, padx=40)
        
        tk.Label(self.middle_panel, text="TEAM A NAME", bg="#5D318F", fg="white", font=("Helvetica", 9)).pack(padx=30, anchor="w")
        self.ent_a = tk.Entry(self.middle_panel, font=("Helvetica", 14), bd=5, relief="flat")
        self.ent_a.pack(fill="x", padx=30, pady=5)

        tk.Label(self.middle_panel, text="TEAM B NAME", bg="#5D318F", fg="white", font=("Helvetica", 9)).pack(padx=30, anchor="w", pady=(10,0))
        self.ent_b = tk.Entry(self.middle_panel, font=("Helvetica", 14), bd=5, relief="flat")
        self.ent_b.pack(fill="x", padx=30, pady=5)

        tk.Button(self.middle_panel, text="SAVE FIXTURE", font=("Helvetica", 12, "bold"),
                  bg="#D8248C", fg="white", pady=15, bd=0, 
                  command=self.save_match).pack(fill="x", padx=30, pady=40)
        
        # Right Panel - Already Randomized Teams
        self.right_panel = tk.Frame(main_container, bg="#FFFFFF", relief="ridge", bd=2)
        self.right_panel.pack(side="left", fill="both", expand=True, padx=(10, 0))
        
        tk.Label(self.right_panel, text="RANDOMIZED TEAMS", font=("Helvetica", 16, "bold"), 
                 bg="#FFFFFF", fg="#5D318F").pack(pady=(20, 10))
        
        # Scrollable list for randomized teams
        self.randomized_canvas = tk.Canvas(self.right_panel, bg="#FFFFFF", highlightthickness=0)
        self.randomized_scroll_y = tk.Scrollbar(self.right_panel, orient="vertical", command=self.randomized_canvas.yview)
        self.randomized_frame = tk.Frame(self.randomized_canvas, bg="#FFFFFF")
        
        self.randomized_canvas.create_window((0, 0), window=self.randomized_frame, anchor="nw")
        self.randomized_canvas.configure(yscrollcommand=self.randomized_scroll_y.set)
        
        self.randomized_canvas.pack(side="left", fill="both", expand=True, padx=20, pady=(0, 20))
        self.randomized_scroll_y.pack(side="right", fill="y", pady=(0, 20))
        
        # Initialize the lists
        self.refresh()

    def assign_team_to_input(self, team_name):
        """Assign clicked team to the selected input field"""
        if self.selected_input.get() == "A":
            self.ent_a.delete(0, tk.END)
            self.ent_a.insert(0, team_name)
        else:
            self.ent_b.delete(0, tk.END)
            self.ent_b.insert(0, team_name)

    def start_roll_team(self):
        """Start the team rolling process with loading animation"""
        if not self.controller.teams_pool:
            messagebox.showinfo("Pool Empty", "All teams have been assigned!")
            return
        
        # Disable button during loading
        self.generate_btn.config(state="disabled", text="GENERATING...")
        
        # Start loading animation in a separate thread
        thread = threading.Thread(target=self.roll_team_with_loading)
        thread.daemon = True
        thread.start()

    def loading_animation(self):
        """Show loading animation with dots"""
        dots = ""
        for i in range(15):  # 5 seconds with 3 dots cycling
            dots = "." * ((i % 3) + 1)
            self.roll_label.config(text=f"LOADING{dots}", fg="#FFFFFF")
            time.sleep(0.33)

    def celebrate_team(self, team_name):
        """Open a popup with celebration animation for the selected team"""
        # Create popup window - SMALL SIZE
        popup = Toplevel(self)
        popup.title("✨ Selected! ✨")
        popup.geometry("420x320")
        popup.configure(bg="#5D318F")
        popup.resizable(False, False)
        
        # Make popup modal
        popup.transient(self)
        popup.grab_set()
        
        # Center the popup
        popup.update_idletasks()
        x = (popup.winfo_screenwidth() // 2) - (popup.winfo_width() // 2)
        y = (popup.winfo_screenheight() // 2) - (popup.winfo_height() // 2)
        popup.geometry(f"+{x}+{y}")
        
        # Create main content frame
        content_frame = tk.Frame(popup, bg="#5D318F")
        content_frame.pack(fill="both", expand=True, padx=20, pady=25)
        
        # Top decorative bar
        top_bar = tk.Frame(content_frame, bg="#FFCC00", height=2)
        top_bar.pack(fill="x", pady=(0, 15))
        top_bar.pack_propagate(False)
        
        # Animation label - COMPACT
        anim_label = tk.Label(content_frame, text="", font=("Helvetica", 14), 
                             bg="#5D318F", fg="#FFFFFF", justify="center")
        anim_label.pack(expand=True, pady=15)
        
        # Bottom decorative bar
        bottom_bar = tk.Frame(content_frame, bg="#FFCC00", height=2)
        bottom_bar.pack(fill="x", pady=(15, 10))
        bottom_bar.pack_propagate(False)
        
        # Close button (initially disabled)
        close_btn = tk.Button(content_frame, text="✓ OK", font=("Helvetica", 10, "bold"),
                             bg="#FFCC00", fg="#5D318F", bd=0, padx=25, pady=8,
                             state="disabled", command=popup.destroy)
        close_btn.pack()
        
        # IMPROVED animation sequence with smooth transitions
        animations = [
            # Quick intro
            {"font": ("Helvetica", 20), "fg": "#FFFFFF", "text": "🎯", "duration": 0.3},
            # Progressive reveal with emojis
            {"font": ("Helvetica", 22), "fg": "#FF6B6B", "text": "🎯 🎯", "duration": 0.3},
            {"font": ("Helvetica", 24), "fg": "#FFD700", "text": "🎯 🎯 🎯", "duration": 0.3},
            # Team name appears
            {"font": ("Helvetica", 18, "bold"), "fg": "#FFCC00", "text": f"{team_name.upper()}", "duration": 0.4},
            # Celebration!
            {"font": ("Helvetica", 20, "bold"), "fg": "#FF6B6B", "text": f"🎉 {team_name.upper()} 🎉", "duration": 0.5},
            {"font": ("Helvetica", 20, "bold"), "fg": "#4ECDC4", "text": f"🎊 {team_name.upper()} 🎊", "duration": 0.5},
            {"font": ("Helvetica", 20, "bold"), "fg": "#FFD700", "text": f"⭐ {team_name.upper()} ⭐", "duration": 0.5},
            # Pulse effect
            {"font": ("Helvetica", 22, "bold"), "fg": "#FFCC00", "text": f"{team_name.upper()}", "duration": 0.3},
            {"font": ("Helvetica", 20, "bold"), "fg": "#FFCC00", "text": f"{team_name.upper()}", "duration": 0.2},
            {"font": ("Helvetica", 22, "bold"), "fg": "#FFCC00", "text": f"{team_name.upper()}", "duration": 0.3},
            {"font": ("Helvetica", 20, "bold"), "fg": "#FFCC00", "text": f"{team_name.upper()}", "duration": 0.2},
            # Final reveal with badge
            {"font": ("Helvetica", 24, "bold"), "fg": "#FFFFFF", "text": f"✅\n{team_name.upper()}", "duration": 0.6},
        ]
        
        def run_animation(index=0):
            if index < len(animations):
                anim = animations[index]
                anim_label.config(font=anim["font"], fg=anim["fg"], text=anim["text"])
                popup.after(int(anim["duration"] * 1000), lambda: run_animation(index + 1))
            else:
                # Final state with checkmark
                anim_label.config(font=("Helvetica", 28, "bold"), fg="#ffffff", 
                                text=f"✅\n{team_name.upper()}")
                # Enable close button after animation completes
                close_btn.config(state="normal")
                # Set the randomized team to Team A input field
                self.ent_a.delete(0, tk.END)
                self.ent_a.insert(0, team_name)
        
        # Start animation
        run_animation()

    def roll_team_with_loading(self):
        """Complete rolling process with loading and celebration"""
        try:
            # Show loading animation
            self.loading_animation()
            
            # Pick random team from remaining teams only
            picked = random.choice(self.controller.teams_pool)
            
            # Show celebration animation in popup
            self.celebrate_team(picked)
            
            # Final display
            self.roll_label.config(text=picked.upper(), fg="#FFCC00", font=("Helvetica", 14))
            
        except Exception as e:
            print(f"Error in rolling: {e}")
        finally:
            # Re-enable button
            self.generate_btn.config(state="normal", text="GENERATE TEAM")

    def roll_team(self):
        """Original roll_team method - kept for compatibility"""
        if not self.controller.teams_pool:
            messagebox.showinfo("Pool Empty", "All teams have been assigned!")
            return
        picked = random.choice(self.controller.teams_pool)
        self.roll_label.config(text=picked.upper(), fg="#FFCC00")

    def save_match(self):
        a, b = self.ent_a.get().strip(), self.ent_b.get().strip()
        if a and b:
            if a.lower() == b.lower():
                messagebox.showwarning("Invalid Match", "Team A and Team B cannot be the same!")
                return
            self.controller.matches.append({"team_a": a, "team_b": b})
            self.controller.teams_pool = [t for t in self.controller.teams_pool if t not in [a, b]]
            self.controller.save_matches()
            self.refresh()
            self.ent_a.delete(0, tk.END); self.ent_b.delete(0, tk.END)
            self.roll_label.config(text="READY TO PICK", fg="white")
        else:
            messagebox.showwarning("Incomplete", "Please provide both team names.")

    def delete_match(self, idx):
        m = self.controller.matches.pop(idx)
        self.controller.teams_pool.extend([m['team_a'], m['team_b']])
        self.controller.save_matches()
        self.refresh()

    def open_add_teams_dialog(self):
        """Open dialog to add teams line by line"""
        dialog = tk.Toplevel(self)
        dialog.title("Add Teams")
        dialog.geometry("500x600")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # Center the dialog
        dialog.update_idletasks()
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width // 2) - (250)
        y = (screen_height // 2) - (300)
        dialog.geometry(f"+{x}+{y}")
        
        # Header
        header_frame = tk.Frame(dialog, bg="#5D318F", height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="➕ ADD TEAMS", font=("Helvetica", 14, "bold"), 
                bg="#5D318F", fg="#FFCC00").pack(pady=15)
        
        # Instructions
        tk.Label(dialog, text="Enter team names (one per line):", font=("Helvetica", 10), 
                fg="#5D318F", bg="#F8F9FA").pack(pady=10)
        
        # Text area with scrollbar
        text_frame = tk.Frame(dialog, bg="#F8F9FA")
        text_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side="right", fill="y")
        
        text_area = tk.Text(text_frame, font=("Helvetica", 11), wrap="word", 
                           yscrollcommand=scrollbar.set, bg="#FFFFFF", fg="#2D2D2D")
        text_area.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=text_area.yview)
        
        # Button frame
        button_frame = tk.Frame(dialog, bg="#F8F9FA")
        button_frame.pack(fill="x", padx=20, pady=20)
        
        def save_teams():
            content = text_area.get("1.0", tk.END).strip()
            if not content:
                messagebox.showwarning("Empty", "Please enter at least one team name!")
                return
            
            # Parse teams from text (one per line)
            teams = [team.strip() for team in content.split('\n') if team.strip()]
            
            if not teams:
                messagebox.showwarning("Empty", "Please enter at least one team name!")
                return
            
            # Remove duplicates while maintaining order
            seen = set()
            unique_teams = []
            for team in teams:
                if team not in seen:
                    unique_teams.append(team)
                    seen.add(team)
            
            try:
                # Load existing teams if any
                existing_teams = []
                if os.path.exists('data/teams.json'):
                    with open('data/teams.json', 'r') as f:
                        try:
                            existing_teams = json.load(f)
                        except:
                            existing_teams = []
                
                # Merge teams (avoid duplicates)
                all_teams = list(dict.fromkeys(existing_teams + unique_teams))
                
                # Save to teams.json
                with open('data/teams.json', 'w') as f:
                    json.dump(all_teams, f, indent=2)
                
                # Reload teams in the controller
                self.controller.load_data_securely()
                
                messagebox.showinfo("Success", f"Successfully added {len(unique_teams)} team(s)!")
                dialog.destroy()
                self.refresh()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save teams: {str(e)}")
        
        tk.Button(button_frame, text="✓ ADD TEAMS", font=("Helvetica", 11, "bold"),
                 bg="#5D318F", fg="#FFCC00", bd=0, padx=20, pady=8,
                 command=save_teams).pack(side="left", padx=5)
        
        tk.Button(button_frame, text="✕ CANCEL", font=("Helvetica", 11, "bold"),
                 bg="#CCCCCC", fg="#5D318F", bd=0, padx=20, pady=8,
                 command=dialog.destroy).pack(side="left", padx=5)

    def refresh(self):
        # Clear all frames
        for w in self.remaining_frame.winfo_children(): 
            w.destroy()
        for w in self.randomized_frame.winfo_children(): 
            w.destroy()
        
        # Check if no teams are available
        if not self.controller.teams_pool and not self.controller.matches:
            # Show "Add Teams" button
            empty_message = tk.Frame(self.remaining_frame, bg="#FFFFFF")
            empty_message.pack(fill="both", expand=True, padx=20, pady=50)
            
            tk.Label(empty_message, text="📋 NO TEAMS AVAILABLE", font=("Helvetica", 14, "bold"), 
                    bg="#FFFFFF", fg="#5D318F").pack(pady=10)
            
            tk.Label(empty_message, text="Click below to add teams to the system", font=("Helvetica", 10), 
                    bg="#FFFFFF", fg="#2D2D2D").pack(pady=5)
            
            tk.Button(empty_message, text="➕ ADD TEAMS", font=("Helvetica", 12, "bold"),
                     bg="#5D318F", fg="#FFCC00", bd=0, padx=25, pady=12, 
                     command=self.open_add_teams_dialog).pack(pady=20)
            
            self.remaining_frame.update_idletasks()
            self.remaining_canvas.config(scrollregion=self.remaining_canvas.bbox("all"))
            return
        
        # Create grid for remaining teams (3 columns)
        remaining_grid = tk.Frame(self.remaining_frame, bg="#FFFFFF")
        remaining_grid.pack(fill="x", padx=0, pady=0)
        
        # Configure columns to not expand beyond content
        remaining_grid.grid_columnconfigure(0, weight=0)
        remaining_grid.grid_columnconfigure(1, weight=0)
        remaining_grid.grid_columnconfigure(2, weight=0)
        
        # Update remaining teams list with 3-column grid layout
        for idx, team in enumerate(self.controller.teams_pool):
            col = idx % 3
            row = idx // 3
            
            team_frame = tk.Frame(remaining_grid, bg="#FFFFFF")
            team_frame.grid(row=row, column=col, sticky="w", padx=0, pady=0)
            
            # Make team labels clickable
            team_label = tk.Label(team_frame, text=team, font=("Helvetica", 9), 
                                 bg="#FFFFFF", fg="#5D318F", cursor="hand2", justify="left", width=15, anchor="w")
            team_label.pack(anchor="w", pady=3, padx=8)
            team_label.bind("<Button-1>", lambda e, t=team: self.assign_team_to_input(t))
            
            # Add hover effect
            team_label.bind("<Enter>", lambda e, l=team_label: l.config(fg="#FFCC00"))
            team_label.bind("<Leave>", lambda e, l=team_label: l.config(fg="#5D318F"))
            
            remaining_grid.grid_rowconfigure(row, weight=0)
        
        # Create grid for randomized teams (3 columns)
        randomized_grid = tk.Frame(self.randomized_frame, bg="#FFFFFF")
        randomized_grid.pack(fill="x", padx=0, pady=0)
        
        # Configure columns to not expand beyond content
        randomized_grid.grid_columnconfigure(0, weight=0)
        randomized_grid.grid_columnconfigure(1, weight=0)
        randomized_grid.grid_columnconfigure(2, weight=0)
        
        # Update randomized teams list with 3-column grid layout
        randomized_teams = []
        for m in self.controller.matches:
            randomized_teams.append(m['team_a'])
            randomized_teams.append(m['team_b'])
        
        for i, team in enumerate(randomized_teams):
            col = i % 3
            row = i // 3
            
            team_frame = tk.Frame(randomized_grid, bg="#FFFFFF")
            team_frame.grid(row=row, column=col, sticky="w", padx=0, pady=0)
            
            # Team label
            team_label = tk.Label(team_frame, text=team, font=("Helvetica", 9), 
                     bg="#FFFFFF", fg="#5D318F", justify="left", width=15, anchor="w")
            team_label.pack(anchor="w", side="left", pady=3, padx=8)
            
            # Find which match this team belongs to for deletion
            match_idx = None
            for j, m in enumerate(self.controller.matches):
                if m['team_a'] == team or m['team_b'] == team:
                    match_idx = j
                    break
            
            if match_idx is not None:
                remove_btn = tk.Button(team_frame, text="✕", font=("Helvetica", 8, "bold"), bg="#FFFFFF", fg="#D8248C", 
                          bd=0, command=lambda idx=match_idx: self.delete_match(idx), padx=3)
                remove_btn.pack(anchor="e", side="right", pady=3)
            
            randomized_grid.grid_rowconfigure(row, weight=0)
        
        # Update scroll regions
        self.remaining_frame.update_idletasks()
        self.remaining_canvas.config(scrollregion=self.remaining_canvas.bbox("all"))
        
        self.randomized_frame.update_idletasks()
        self.randomized_canvas.config(scrollregion=self.randomized_canvas.bbox("all"))