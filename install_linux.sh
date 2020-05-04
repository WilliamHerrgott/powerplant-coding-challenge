#!/bin/bash

pyv="$(python -V 2>&1)"

if [[ "$pyv" == *"Python 3."* ]]; then
    if [[ pip != *"pip"* ]]; then
        echo "Installing pip..."
        sudo apt update
        sudo apt-get install python3-pip
        echo -e "\e[32mPip installed."

        echo "Installing distutils..."
        sudo apt-get install python3-distutils
        echo -e "\e[32mDistutils installed."

        echo "Installing venv..."
        sudo apt-get install python3-venv
        echo -e "\e[32mVenv installed."
    fi

    echo "Creating virtual environment..."
    python3 -m venv venv
    echo -e "\e[32mVirtual environment created."
    
    echo "Activating virtual environment..."
    source venv/bin/activate
    echo -e "\e[32mActivated."

    echo "Installing the requirements..."
    pip install -r requirements.txt
    echo -e "\e[32mAll the requirements are installed."

else
    echo -e "\e[31mPlease use Python 3."
fi