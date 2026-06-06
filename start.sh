#!/bin/bash
# Start the Desktop Dog Buddy in the background
cd "$(dirname "$0")"
nohup python3 main.py > /dev/null 2>&1 &
echo "Dog buddy started in background! 🐾"
