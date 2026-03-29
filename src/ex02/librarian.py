#!/usr/bin/env python3

# Today is a such a nice day, I have been volunteer today from 7 am to 2 pm, it was really great. I called more than 30 people today to invite them to women in tech. it wasn't hard because I have experience in calling.
import sys
import subprocess

def manage_libraries():
    current_python = sys.executable
    if "solikha" not in current_python:
        raise EnvironmentError("Critical Error: This script must be run within the 'solikha' virtual environment.")

   
    try:
        print("Installing required libraries...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "beautifulsoup4", "pytest", "playwright", "httpx"])
    except subprocess.CalledProcessError:
        raise Exception("Installation failed. Check your requirements.txt file.")

    
    installed_libs = subprocess.check_output([sys.executable, "-m", "pip", "freeze"]).decode("utf-8")
    

    print("\nInstalled Libraries:")
    print(installed_libs)

    with open("requirements.txt", "w") as f:
        f.write(installed_libs)

if __name__ == '__main__':
    try:
        manage_libraries()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


# with Solikha <3