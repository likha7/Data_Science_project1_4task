# Okay, I am gonna begin that with huge focus and patience. Bismillah ^_^

import os

def main():
    env_path = os.environ.get("VIRTUAL_ENV")
    if env_path:
        print(f"Your current virtual env is {env_path}") 
    else:
        print("No Virtual env is active")

if __name__ == "__main__":
    main()

# with Solikha <3