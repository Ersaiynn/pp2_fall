# TSIS 2: Paint Application — Extended Drawing Tools

Paint application built with Python and Pygame. Includes features from Practice 10–11 and all requested TSIS 2 extensions.

## Requirements

- Python 3.9 or later
- Pygame (`pip install pygame`)

## Run

From the `TSIS2` directory:

```bash
pip install pygame
python paint.py
```

## Tools

| Tool | Key | Usage |
|---|---|---|
| Pencil | `P` | Hold left mouse button and draw freehand |
| Straight line | `L` | Click and drag for a line with live preview |
| Rectangle | `R` | Click and drag |
| Circle | `C` | Click and drag |
| Square | `Q` | Click and drag |
| Right triangle | `G` | Click and drag |
| Equilateral triangle | `H` | Click and drag |
| Rhombus | `D` | Click and drag |
| Eraser | `E` | Hold left mouse button to erase |
| Flood-fill | `F` | Click an enclosed region to fill it |
| Text | `T` | Click a point, type, press `Enter` to apply, `Esc` to cancel |
| Color picker | `I` | Click an existing canvas pixel to sample its color |

Colors are also selectable from the toolbar palette. Brush widths:

- `1`: 2 px
- `2`: 5 px
- `3`: 10 px

The selected brush width applies to the pencil, straight line, rectangle, circle, square, triangles, and rhombus. Eraser uses a wider stroke for convenience.

## Saving

Press `Ctrl+S` or click **Save Ctrl+S**. The canvas (without the toolbar) is saved into the `saves/` directory as a PNG named with the current timestamp.

## Project files

- `paint.py`: Pygame main loop, toolbar, mouse/keyboard events, text, and saving
- `tools.py`: shape drawing and exact-color flood-fill using `Surface.get_at()` and `Surface.set_at()`
- `saves/`: generated PNG drawings (created automatically)

## Notes

Flood-fill uses exact pixel color matching, as requested. Text is only added permanently after `Enter`. The line and other shape previews are only displayed while dragging and do not change the canvas until the mouse is released.
