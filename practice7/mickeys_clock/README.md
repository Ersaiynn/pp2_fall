# Mickey's Clock — Pygame

## Description
This project is a simple clock application created using Python and Pygame. It displays the current system time using Mickey Mouse's hands as clock hands.

## Features
- Displays current minutes and seconds.
- Right hand represents minutes.
- Left hand represents seconds.
- Uses `pygame.transform.rotate()` to rotate the hands.
- Updates according to the system clock.
- Displays Roman numerals around the clock face.

## Technologies
- Python
- Pygame
- datetime
- math

## How to Run
1. Install Pygame:
   ```bash
   pip install pygame
   ```
2. Run the Python file:
   ```bash
   python clock.py
   ```

## How It Works
The application gets the current time from the system and calculates the rotation angles for the minute and second hands. Pygame updates the clock continuously to display the current time.