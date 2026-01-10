import tkinter as tk
import json
import os
import shutil
import random
from tkinter import messagebox, filedialog
from datetime import datetime
from .intro_screen import IntroScreen
from .draw_screen import DrawScreen
from .results_screen import ResultsScreen
from .all_team import AllTeamsScreen

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Softwarica | Happy Hour Futsal Tournament")
        self.geometry("1200x800")
        self.minsize(1000, 700)
        
        # Theme Colors
        self.colors = {
            "pink": "#D8248C",
            "yellow": "#FFCC00",
            "purple": "#5D318F",
            "white": "#FFFFFF",
            "bg_gray": "#F8F9FA",
            "text_dark": "#2D2D2D"
        }
        
        self.matches = []
        self.teams_pool = []
        self.saved_matches_count = 0  # Track if there are unsaved changes
        self.load_data_securely()
        
        # Store initial matches count to detect unsaved changes
        self.saved_matches_count = len(self.matches)

        self.container = tk.Frame(self)
        self.container.pack(side="top", fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (IntroScreen, DrawScreen, ResultsScreen, AllTeamsScreen):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("IntroScreen")
        
        # Handle window close event
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        if hasattr(frame, 'refresh'):
            frame.refresh()
        frame.tkraise()

    def load_data_securely(self):
        """Security Implementation: Prevents crash on corrupted or empty JSON"""
        # Load Matches
        if os.path.exists('data/matches.json'):
            try:
                with open('data/matches.json', 'r') as f:
                    data = json.load(f)
                    self.matches = data if isinstance(data, list) else []
            except (json.JSONDecodeError, ValueError):
                self.matches = []
        
        # Load Teams
        if os.path.exists('data/teams.json'):
            try:
                with open('data/teams.json', 'r') as f:
                    all_teams = json.load(f)
                    used = [m.get('team_a') for m in self.matches] + [m.get('team_b') for m in self.matches]
                    self.teams_pool = [t for t in all_teams if t not in used]
            except Exception:
                self.teams_pool = []

    def save_matches(self):
        try:
            with open('data/matches.json', 'w') as f:
                json.dump(self.matches, f, indent=4)
        except Exception as e:
            messagebox.showerror("Security Error", f"Failed to save data: {e}")

    def has_unsaved_changes(self):
        """Check if there are unsaved matches"""
        return len(self.matches) > self.saved_matches_count

    def on_closing(self):
        """Handle application closing - ask to save if there are unsaved matches"""
        if self.has_unsaved_changes():
            response = messagebox.askyesnocancel(
                "Unsaved Data",
                "You have unsaved matches. Do you want to save the data before closing?"
            )
            
            if response is None:  # Cancel clicked
                return
            elif response:  # Yes clicked
                # Ask for title and save
                self.save_matches_with_title()
            else:  # No clicked
                # Close without saving - cleanup
                self.cleanup_and_exit()
        else:
            # No unsaved changes, close normally
            self.quit()

    def save_matches_with_title(self):
        """Save matches with user-provided title"""
        # Create a dialog to ask for title
        dialog = tk.Toplevel(self)
        dialog.title("Save Results")
        dialog.geometry("400x150")
        dialog.transient(self)
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # Center the dialog
        dialog.update_idletasks()
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width // 2) - (200)
        y = (screen_height // 2) - (75)
        dialog.geometry(f"+{x}+{y}")
        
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
            
            # Ask where to save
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
                        "total_matches": len(self.matches),
                        "matches": self.matches
                    }
                    
                    # Write to file
                    with open(file_path, 'w') as f:
                        json.dump(data, f, indent=2)
                    
                    messagebox.showinfo("Success", f"Results saved successfully!\n\nFile saved to:\n{file_path}")
                    
                    # Delete __pycache__ before closing
                    try:
                        if os.path.exists('app/__pycache__'):
                            shutil.rmtree('app/__pycache__')
                    except Exception as e:
                        print(f"Error deleting __pycache__: {e}")
                    
                    # Update saved count and close
                    self.saved_matches_count = len(self.matches)
                    self.quit()
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to save results:\n{str(e)}")
                    self.on_closing()  # Ask again
            else:
                # User cancelled save dialog, ask again
                self.on_closing()
        
        def on_cancel():
            dialog.destroy()
            self.on_closing()  # Ask again
        
        # Buttons frame
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=15)
        
        tk.Button(btn_frame, text="Save", font=("Helvetica", 10, "bold"),
                 bg="#5D318F", fg="#FFCC00", bd=0, padx=20, pady=6,
                 command=on_confirm).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Cancel", font=("Helvetica", 10, "bold"),
                 bg="#CCCCCC", fg="#5D318F", bd=0, padx=20, pady=6,
                 command=on_cancel).pack(side="left", padx=5)

    def cleanup_and_exit(self):
        """Close application without saving - cleanup and clear all data"""
        try:
            # Clear matches data
            self.matches = []
            with open('data/matches.json', 'w') as f:
                json.dump([], f, indent=4)
            
            # Clear teams data
            with open('data/teams.json', 'w') as f:
                json.dump([], f, indent=4)
            
            # Delete __pycache__ directory
            if os.path.exists('app/__pycache__'):
                shutil.rmtree('app/__pycache__')
        except Exception as e:
            print(f"Error clearing data: {e}")
        
        # Close the application
        self.quit()