import os

START_SEQUENCE = "\033[90m" #grey]" # ANSI escape sequence to set text color to grey
END_SEQUENCE = "\033[0m" #reset"    # ANSI escape sequence to reset text color to default

def log(text):
    if os.getenv("DEBUG"):
        print(f"  {START_SEQUENCE}{text}{END_SEQUENCE}")