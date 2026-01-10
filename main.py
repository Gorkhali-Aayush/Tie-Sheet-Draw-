from app.app import App
import os

if __name__ == "__main__":
    # Ensure folder structure exists
    for folder in ['data', 'assets']:
        if not os.path.exists(folder):
            os.makedirs(folder)
            
    # Professional initialization
    app = App()
    app.mainloop()