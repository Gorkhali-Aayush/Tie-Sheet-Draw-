import tkinter as tk
import json
import os
import random
from tkinter import messagebox
from .intro_screen import IntroScreen
from .draw_screen import DrawScreen
from .results_screen import ResultsScreen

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
        self.load_data_securely()

        self.container = tk.Frame(self)
        self.container.pack(side="top", fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (IntroScreen, DrawScreen, ResultsScreen):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("IntroScreen")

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