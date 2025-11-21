# Quick Launch Script
# Double-click this file or run: python run_gui.py

import subprocess
import sys
import os
import time

def main():
    print("=" * 50)
    print("  TETRIS - GUI Edition Launcher")
    print("  Lilac Dreamer")
    print("=" * 50)
    print()
    
    # Get script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    backend_path = os.path.join(script_dir, 'backend')
    
    # Check if backend directory exists
    if not os.path.exists(backend_path):
        print("ERROR: Backend directory not found!")
        print(f"Expected: {backend_path}")
        input("Press Enter to exit...")
        return
    
    # Check if backend server needs to be started
    print("[1/2] Starting backend server...")
    
    backend_process = None
    try:
        # Start backend in background
        if sys.platform == 'win32':
            # Windows
            activate_cmd = os.path.join(backend_path, 'venv', 'Scripts', 'activate.bat')
            if os.path.exists(activate_cmd):
                cmd = f'cd /d "{backend_path}" && venv\\Scripts\\activate.bat && python app.py'
            else:
                cmd = f'cd /d "{backend_path}" && python app.py'
            
            backend_process = subprocess.Popen(
                ['cmd', '/c', cmd],
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
        else:
            # Linux/Mac
            activate_script = os.path.join(backend_path, 'venv', 'bin', 'activate')
            if os.path.exists(activate_script):
                cmd = f'cd "{backend_path}" && source venv/bin/activate && python app.py'
            else:
                cmd = f'cd "{backend_path}" && python app.py'
            
            backend_process = subprocess.Popen(
                ['bash', '-c', cmd],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
        
        # Wait for backend to initialize
        print("[Waiting 3 seconds for backend to start...]")
        time.sleep(3)
        
        print("[2/2] Launching GUI client...")
        print()
        print("Opening game window...")
        print()
        
        # Run GUI client (blocking)
        gui_script = os.path.join(script_dir, 'gui_client.py')
        subprocess.run([sys.executable, gui_script])
        
    except KeyboardInterrupt:
        print("\nGame interrupted by user")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")
    finally:
        # Clean up backend
        if backend_process:
            print("\nStopping backend server...")
            try:
                backend_process.terminate()
                backend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                print("Backend didn't stop gracefully, forcing...")
                backend_process.kill()
            except Exception as e:
                print(f"Error stopping backend: {e}")
        
        print("\nThanks for playing!")
        print("=" * 50)

if __name__ == '__main__':
    main()
