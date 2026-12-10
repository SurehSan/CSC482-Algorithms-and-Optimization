# CSC 482 Algorithms and Optimization

Course materials and final exam study tools (Fall 2026).

## Layout

| Folder | What's in it |
| --- | --- |
| `Big-O-Miner/` | Study game for the final: 17 stages, 240 quick questions. Open `index.html` in a browser (double-click it in File Explorer). |
| `resources/lectures/` | Lecture slides, numbered L02–L21 (no L01 or L18 in this folder). |
| `resources/course/` | Course syllabus and final exam syllabus. |
| `resources/study/` | Cheat sheet, White Board Problems (long practice problems + answer key), Stack Miner mechanics manual. |
| `code/` | Class code (Dijkstra with an adjacency matrix). |
| `tools/` | Scripts that check the game's answers and rebuild the White Board Problems PDF. |

## Tools

```sh
# Check every game answer passes the answer checker
node tools/test_answers.js Big-O-Miner

# Rebuild the White Board Problems PDF (needs reportlab; uses Windows fonts)
python tools/build_whiteboard_pdf.py "resources/study/White Board Problems.pdf"

# Print the solver output behind the PDF's answer key
python tools/solvers.py
```
