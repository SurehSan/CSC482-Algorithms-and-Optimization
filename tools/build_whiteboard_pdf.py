"""Builds 'White-Board-Problems.pdf': longer work-it-out-by-hand problems + full answer key.
All computed answers come from verify.py solvers so the key matches the course conventions."""
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import solvers as V
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, KeepTogether, Preformatted, CondPageBreak)
from reportlab.graphics.shapes import Drawing, Circle, Line, String, Polygon, Rect
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUT = sys.argv[1]
F = 'C:/Windows/Fonts/'
pdfmetrics.registerFont(TTFont('Cambria', F + 'cambria.ttc', subfontIndex=0))
pdfmetrics.registerFont(TTFont('Cambria-Bold', F + 'cambriab.ttf'))
pdfmetrics.registerFont(TTFont('Cambria-Italic', F + 'cambriai.ttf'))
pdfmetrics.registerFont(TTFont('Segoe', F + 'segoeui.ttf'))
pdfmetrics.registerFont(TTFont('Segoe-Bold', F + 'segoeuib.ttf'))
pdfmetrics.registerFont(TTFont('Segoe-Semi', F + 'seguisb.ttf'))
pdfmetrics.registerFont(TTFont('Consolas', F + 'consola.ttf'))
pdfmetrics.registerFont(TTFont('Consolas-Bold', F + 'consolab.ttf'))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily('Cambria', normal='Cambria', bold='Cambria-Bold', italic='Cambria-Italic', boldItalic='Cambria-Bold')
registerFontFamily('Consolas', normal='Consolas', bold='Consolas-Bold', italic='Consolas', boldItalic='Consolas-Bold')

INK = colors.HexColor('#1d1b20'); PLUM = colors.HexColor('#4a2b5e'); GOLD = colors.HexColor('#9a6b00')
PALE = colors.HexColor('#f3eef6'); RULE = colors.HexColor('#cfc4d6'); CODEBG = colors.HexColor('#f4f2f5'); GREEN = colors.HexColor('#1f7a45')

ST = {
  'title': ParagraphStyle('title', fontName='Segoe-Bold', fontSize=28, leading=32, textColor=PLUM, spaceAfter=6),
  'sub': ParagraphStyle('sub', fontName='Segoe', fontSize=13, leading=17, textColor=INK, spaceAfter=14),
  'h1': ParagraphStyle('h1', fontName='Segoe-Bold', fontSize=15, leading=19, textColor=colors.white),
  'h2': ParagraphStyle('h2', fontName='Segoe-Semi', fontSize=12.5, leading=16, textColor=PLUM),
  'time': ParagraphStyle('time', fontName='Segoe-Semi', fontSize=10, leading=13, textColor=GOLD, alignment=TA_RIGHT),
  'body': ParagraphStyle('body', fontName='Cambria', fontSize=10.5, leading=14.2, textColor=INK, spaceAfter=5),
  'li': ParagraphStyle('li', fontName='Cambria', fontSize=10.5, leading=14.2, textColor=INK, leftIndent=18, firstLineIndent=-14, spaceAfter=3),
  'cell': ParagraphStyle('cell', fontName='Cambria', fontSize=9.5, leading=12, textColor=INK),
  'cellc': ParagraphStyle('cellc', fontName='Cambria', fontSize=9.5, leading=12, textColor=INK, alignment=TA_CENTER),
  'cellh': ParagraphStyle('cellh', fontName='Segoe-Semi', fontSize=9, leading=11.5, textColor=PLUM, alignment=TA_CENTER),
  'small': ParagraphStyle('small', fontName='Cambria-Italic', fontSize=9.5, leading=12.5, textColor=colors.HexColor('#5a5260'), spaceAfter=4),
  'ans': ParagraphStyle('ans', fontName='Cambria', fontSize=10.5, leading=14.2, textColor=INK, spaceAfter=4),
  'final': ParagraphStyle('final', fontName='Cambria-Bold', fontSize=10.5, leading=14.2, textColor=GREEN, spaceAfter=6),
}
CODE = ParagraphStyle('code', fontName='Consolas', fontSize=9.3, leading=12, textColor=INK)

def P(t, s='body'): return Paragraph(t, ST[s])
def L(items): return [Paragraph(f'<b>({chr(97 + i)})</b>&nbsp; {t}', ST['li']) for i, t in enumerate(items)]
def code(txt):
    t = Table([[Preformatted(txt.strip('\n'), CODE)]], colWidths=[None], spaceBefore=2, spaceAfter=7)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), CODEBG), ('BOX', (0, 0), (-1, -1), 0.5, RULE),
                           ('LEFTPADDING', (0, 0), (-1, -1), 8), ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 5)]))
    return t
def grid(rows, widths=None, head=True, hl=None, first_col_head=False, center=True):
    data = []
    for r, row in enumerate(rows):
        out = []
        for c, v in enumerate(row):
            st = 'cellh' if (head and r == 0) or (first_col_head and c == 0) else ('cellc' if center else 'cell')
            out.append(Paragraph(str(v), ST[st]))
        data.append(out)
    t = Table(data, colWidths=widths, hAlign='LEFT', repeatRows=1 if head else 0, spaceBefore=2, spaceAfter=7)
    sty = [('GRID', (0, 0), (-1, -1), 0.5, RULE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
           ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3), ('LEFTPADDING', (0, 0), (-1, -1), 4), ('RIGHTPADDING', (0, 0), (-1, -1), 4)]
    if head: sty.append(('BACKGROUND', (0, 0), (-1, 0), PALE))
    if first_col_head: sty.append(('BACKGROUND', (0, 0), (0, -1), PALE))
    for (r, c) in (hl or []): sty += [('BACKGROUND', (c, r), (c, r), colors.HexColor('#fff1c7'))]
    t.setStyle(TableStyle(sty)); return t

def part(code_, title, mins):
    t = Table([[Paragraph(f'Part {code_} · {title}', ST['h1']), Paragraph(f'about {mins} min', ParagraphStyle('pt', parent=ST['time'], textColor=colors.HexColor('#ffd98a')))]],
              colWidths=[5.2 * inch, 1.8 * inch])
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), PLUM), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                           ('LEFTPADDING', (0, 0), (-1, -1), 10), ('RIGHTPADDING', (0, 0), (-1, -1), 10), ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 7)]))
    return [CondPageBreak(2.2 * inch), Spacer(1, 6), t, Spacer(1, 8)]
def prob(pid, title, mins=None):
    t = Table([[Paragraph(f'{pid} · {title}', ST['h2']), Paragraph(f'≈ {mins} min' if mins else '', ST['time'])]], colWidths=[5.4 * inch, 1.6 * inch])
    t.setStyle(TableStyle([('LINEBELOW', (0, 0), (-1, 0), 0.8, PLUM), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 3)]))
    return [CondPageBreak(1.6 * inch), Spacer(1, 8), t, Spacer(1, 5)]

# ---------- drawings ----------
def graph(nodes, edges, directed=False, W=330, H=170, sx=70, sy=60, ox=30, oy=25):
    d = Drawing(W, H)
    pos = {k: (ox + x * sx, oy + y * sy) for k, (x, y) in nodes.items()}
    R = 13
    for u, v, w in edges:
        (x1, y1), (x2, y2) = pos[u], pos[v]
        dx, dy = x2 - x1, y2 - y1; L_ = math.hypot(dx, dy); ux, uy = dx / L_, dy / L_
        a = (x1 + ux * R, y1 + uy * R); b = (x2 - ux * R, y2 - uy * R)
        d.add(Line(a[0], a[1], b[0], b[1], strokeColor=colors.HexColor('#6b5a78'), strokeWidth=1.2))
        if directed:
            hx, hy = b; px, py = -uy, ux
            d.add(Polygon([hx, hy, hx - ux * 9 + px * 4, hy - uy * 9 + py * 4, hx - ux * 9 - px * 4, hy - uy * 9 - py * 4], fillColor=colors.HexColor('#6b5a78'), strokeColor=None))
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if directed: mx, my = x1 + dx * 0.55, y1 + dy * 0.55
        lab = str(w); tw = pdfmetrics.stringWidth(lab, 'Cambria-Bold', 10)
        d.add(Rect(mx - tw / 2 - 2.5, my - 4.5, tw + 5, 12, fillColor=colors.white, strokeColor=None))
        d.add(String(mx, my - 1.5, lab, fontName='Cambria-Bold', fontSize=10, fillColor=GOLD, textAnchor='middle'))
    for k, (x, y) in pos.items():
        d.add(Circle(x, y, R, fillColor=PALE, strokeColor=PLUM, strokeWidth=1.4))
        d.add(String(x, y - 4, k, fontName='Segoe-Bold', fontSize=11, fillColor=PLUM, textAnchor='middle'))
    return d

def tree_drawing(root, W=420, H=170):
    """root = (label, left, right) or leaf (label,). Leaves spread evenly; internal nodes centred over children."""
    leaves = []; depth = [0]
    def walk(n, dpt):
        depth[0] = max(depth[0], dpt)
        if len(n) == 1: leaves.append(n)
        else: walk(n[1], dpt + 1); walk(n[2], dpt + 1)
    walk(root, 0)
    d = Drawing(W, H); xs = {}
    lw = (W - 40) / max(1, len(leaves) - 1); lh = (H - 30) / max(1, depth[0])
    def place(n, dpt):
        if len(n) == 1: x = 20 + leaves.index(n) * lw
        else: x = (place(n[1], dpt + 1) + place(n[2], dpt + 1)) / 2
        xs[id(n)] = (x, H - 15 - dpt * lh); return x
    place(root, 0)
    def draw(n):
        x, y = xs[id(n)]
        if len(n) > 1:
            for side, ch in (('0', n[1]), ('1', n[2])):
                cx, cy = xs[id(ch)]
                d.add(Line(x, y, cx, cy, strokeColor=colors.HexColor('#6b5a78'), strokeWidth=1.1))
                d.add(String((x + cx) / 2 + (-7 if side == '0' else 5), (y + cy) / 2, side, fontName='Cambria-Bold', fontSize=9, fillColor=GOLD))
                draw(ch)
        leaf = len(n) == 1
        tw = pdfmetrics.stringWidth(n[0], 'Segoe-Bold', 9) + 10
        d.add(Rect(x - tw / 2, y - 8, tw, 16, rx=4, ry=4, fillColor=(colors.HexColor('#fff1c7') if leaf else PALE), strokeColor=PLUM, strokeWidth=1))
        d.add(String(x, y - 3.5, n[0], fontName='Segoe-Bold', fontSize=9, fillColor=PLUM, textAnchor='middle'))
    draw(root); return d

def fmt(x): return '∞' if x == math.inf else str(x)

S = []  # story
# ================= COVER =================
S += [Spacer(1, 30), P('White Board Problems', 'title'),
      P('CSC 482 Algorithms and Optimization · Final exam practice, Fall 2026', 'sub'),
      P('These are the slow problems: the ones you work out with a marker, a table and an equation. Each one asks you to run an algorithm by hand, set up and solve a recurrence, or prove a bound. That is the skill the final rewards when it says <i>"explain an algorithm, trace it on a small example, and analyze its running time."</i> The quick term-and-definition questions are in the Big-O Miner game instead.'),
      P('<b>How to use this.</b> Work each problem on a whiteboard or paper <i>before</i> turning to the answer key at the back. Time estimates assume you are working carefully, not copying. If a problem runs more than 1.5× its estimate, stop, read the key, and redo it from a blank board the next day. Course conventions are used throughout: the quick-sort partition from Lecture 10 (first element pivot, i stops on &gt; pivot, j stops on ≤ pivot), latest-free-slot job sequencing, Huffman with left edge 0 and right edge 1, and so on.'),
      Spacer(1, 6), P('Suggested plan: about 4 h 50 min in three sessions', 'h2'), Spacer(1, 4)]
PLAN = [['Session', 'Parts', 'Problems', 'Time'],
        ['1', 'A Analysis · B Recurrences · C Searching and sorting', 'A1–A3, B1–B4, C1–C5', '≈ 116 min'],
        ['2', 'D Greedy · E Graphs', 'D1–D5, E1–E5', '≈ 97 min'],
        ['3', 'F Dynamic programming · G P and NP, then redo your weakest two', 'F1–F5, G1–G2', '≈ 77 min + review']]
S += [grid(PLAN, [0.8 * inch, 3.4 * inch, 1.5 * inch, 1.3 * inch], center=False), Spacer(1, 12)]
CHECK = [['#', 'Problem', 'Min', 'Done'],
 ['A1', 'Frequency counting from code', '10', ''], ['A2', 'Proving Θ with constants', '10', ''], ['A3', 'Ranking growth rates', '10', ''],
 ['B1', 'Decreasing recurrences by substitution', '10', ''], ['B2', 'Recursion trees', '8', ''], ['B3', 'Master theorem, eight recurrences', '14', ''], ['B4', 'Write the recurrence from code', '8', ''],
 ['C1', 'Binary search trace', '8', ''], ['C2', 'Hashing: probing and chaining', '8', ''], ['C3', 'Bubble sort, every pass', '8', ''], ['C4', 'Merge sort tree and comparisons', '10', ''], ['C5', 'Quick sort, complete trace', '12', ''],
 ['D1', 'Fractional vs 0/1 knapsack', '12', ''], ['D2', 'Job sequencing with deadlines', '8', ''], ['D3', 'Optimal merge pattern', '6', ''], ['D4', 'Huffman: build, encode, decode', '12', ''], ['D5', 'When greedy fails', '7', ''],
 ['E1', 'Representations and tree facts', '7', ''], ['E2', 'Prim, with key table', '10', ''], ['E3', 'Kruskal, with union–find', '10', ''], ['E4', 'Dijkstra, full table', '13', ''], ['E5', 'Bellman–Ford and a negative cycle', '12', ''],
 ['F1', '0/1 knapsack DP table and traceback', '14', ''], ['F2', 'Coin change DP', '8', ''], ['F3', 'LCS table and traceback', '12', ''], ['F4', 'TSP: brute force and Held–Karp', '18', ''], ['F5', 'Fibonacci: naive, memo, table', '8', ''],
 ['G1', 'Certificates, verifiers, classification', '8', ''], ['G2', '3-SAT to Clique by hand', '9', '']]
S += [P('Checklist', 'h2'), Spacer(1, 4), grid(CHECK, [0.5 * inch, 4.6 * inch, 0.7 * inch, 0.7 * inch], center=False), PageBreak()]

# ================= PROBLEMS =================
S += part('A', 'Algorithm analysis and asymptotic growth', 30)
S += prob('A1', 'Frequency counting from code', 10)
S += [P('For each fragment, give the exact number of times the marked statement runs, then the Θ class. Show the sum you wrote down.')]
S += [P('<b>(a)</b>'), code('sum = 0\nfor i = 1 to n:\n    for j = 1 to i:\n        sum = sum + i * j        // count this'),
      P('<b>(b)</b> Give the exact count for n = 16, then the general Θ class.'), code('i = 1\nwhile i < n:\n    j = 0\n    while j < n:\n        x = x + 1                // count this\n        j = j + 2\n    i = i * 2'),
      P('<b>(c)</b> The inner loop runs while k·k ≤ i.'), code('for i = 1 to n:\n    k = 1\n    while k * k <= i:\n        k = k + 1                // count this')]
S += prob('A2', 'Proving Θ with explicit constants', 10)
S += L(['Prove 3n² + 5n + 2 = Θ(n²). Give c₁, c₂ and n₀ and show both inequalities.',
        'Prove n³ ≠ O(n²) by contradiction: assume constants exist and derive a contradiction.',
        'Is 2ⁿ⁺³ = O(2ⁿ)? Is 3ⁿ = O(2ⁿ)? Justify each with a ratio.'])
S += prob('A3', 'Ranking growth rates', 10)
S += [P('Order these twelve functions from <b>slowest</b> to <b>fastest</b> growing. Group any that are Θ of each other, and write the identity you used for each tricky one.'),
      grid([['n log n', '2<super>lg n</super>', '√n', '(lg n)²', '3ⁿ', 'n!'], ['n³', '2ⁿ', 'lg(n!)', '4<super>lg n</super>', 'n<super>1/lg n</super>', '2<super>2n</super>']], [1.05 * inch] * 6, head=False)]

S += part('B', 'Recursion and recurrences', 40)
S += prob('B1', 'Decreasing recurrences by substitution', 10)
S += L(['Solve T(n) = T(n−1) + 2n with T(0) = 1 exactly by repeated substitution. Check your formula at n = 5 by computing T(1)…T(5) directly.',
        'Solve T(n) = 2T(n−1) + 1 with T(0) = 1 exactly. What is the maximum recursion depth, and why is it so much smaller than the number of calls?',
        'Prove the formula from (a) by induction on n.'])
S += prob('B2', 'Recursion trees', 8)
S += L(['T(n) = 2T(n/2) + n, T(1) = 1, n a power of 2. Draw the tree: how many levels, and what is the cost per level? Give the exact closed form and evaluate T(16).',
        'T(n) = 3T(n/4) + n². Draw three levels of the tree, write the cost of level i, and sum the series to get Θ.'])
S += prob('B3', 'Master theorem, eight recurrences', 14)
S += [P('Use T(n) = aT(n/b) + Θ(nᵏ logᵖ n). For each one write a, b, k, p, compare a with bᵏ, name the case, and give Θ. If the theorem does not apply, say why.'),
      grid([['(a)', 'T(n) = 9T(n/3) + n', '(b)', 'T(n) = 8T(n/2) + n³'], ['(c)', 'T(n) = T(2n/3) + 1', '(d)', 'T(n) = 3T(n/4) + n log n'],
            ['(e)', 'T(n) = 2T(n/2) + n / log n', '(f)', 'T(n) = 6T(n/3) + n² log n'], ['(g)', 'T(n) = 4T(n/2) + n² / log² n', '(h)', 'T(n) = 2ⁿ T(n/2) + nⁿ']],
           [0.4 * inch, 3.0 * inch, 0.4 * inch, 3.0 * inch], head=False, center=False)]
S += prob('B4', 'Write the recurrence from code', 8)
S += [P('For each function write T(n), solve it, and give the maximum stack depth.'),
      code('fun(n):                          g(n):\n    if n <= 1: return                if n == 0: return\n    for i = 1 to n: print(i)         print(n)\n    fun(n / 2)                       g(n - 1)\n    fun(n / 2)                       g(n - 1)\n    fun(n / 2)')]

S += part('C', 'Searching and sorting', 46)
S += prob('C1', 'Binary search trace', 8)
A = [4, 9, 13, 18, 22, 27, 31, 36, 40, 45, 51, 58, 63, 70, 77, 85]
S += [P('Iterative binary search (low = 0, high = n − 1, mid = low + (high − low)//2) on this 0-based array:'),
      grid([['i'] + [str(i) for i in range(16)], ['A[i]'] + [str(x) for x in A]], [0.42 * inch] + [0.41 * inch] * 16, head=False, first_col_head=True)]
S += L(['Search for 58. Make a table of low, high, mid, A[mid] and the decision at each step.', 'Search for 20. Same table. What is returned?',
        'What is the maximum number of comparisons for n = 16? Which keys need that many?'])
S += prob('C2', 'Hashing: probing and chaining', 8)
S += [P('Table size m = 11, h(k) = k mod 11. Insert, in order: <b>22, 1, 13, 11, 24, 33, 18, 42, 31</b>.')]
S += L(['Linear probing: draw the final table (slots 0–10) and note how many extra probes each key needed.', 'Separate chaining: draw the bucket lists (append at the tail).',
        'What is the load factor α? With chaining, what is the expected and the worst-case cost of a search?'])
S += prob('C3', 'Bubble sort, every pass', 8)
S += [P('Sort <b>29, 10, 14, 37, 13</b> ascending with bubble sort using a <i>swapped</i> flag (stop after a pass with no swaps). Show the array after every pass, and count comparisons and swaps. Then give the best-case and worst-case comparison counts for n = 5.')]
S += prob('C4', 'Merge sort tree and comparisons', 10)
S += [P('Merge sort <b>38, 27, 43, 3, 9, 82, 10, 15</b> (split at mid = n//2; with n = 8 every split is even).')]
S += L(['Draw the full divide tree and the merge tree.', 'Count the comparisons in every merge, and the total.',
        'Write the recurrence and explain why the answer is Θ(n log n) in the best, average and worst case.'])
S += prob('C5', 'Quick sort, complete trace', 12)
S += [P('Quick sort <b>13, 19, 9, 5, 12, 8, 7, 4, 21, 2, 6, 11</b> using the Lecture 10 partition (pivot = first element; i from low+1 moves right while A[i] ≤ pivot; j from high moves left while A[j] &gt; pivot; swap if i &lt; j, otherwise swap pivot with A[j] and return j).')]
S += L(['Show every swap of the first partition and the array after it.', 'List every later partition call (subarray before → after, pivot index).',
        'How many partition calls are made on subarrays of size ≥ 2? What would the recursion depth be if the input had been sorted?'])

S += part('D', 'Greedy methods', 45)
S += prob('D1', 'Fractional vs 0/1 knapsack', 12)
S += [P('Capacity <b>18</b>.'), grid([['Item', '1', '2', '3', '4', '5', '6'], ['Profit', '12', '10', '8', '11', '14', '7'], ['Weight', '4', '6', '5', '7', '3', '1']], [0.8 * inch] + [0.55 * inch] * 6, first_col_head=True)]
S += L(['Fractional knapsack: compute p/w, the greedy order, what is taken, and the maximum profit.',
        '0/1 knapsack using the same ratio order (take an item only if it fits whole). What profit?',
        'Find a better 0/1 selection (hint: total weight exactly 18). What does this show about the greedy-choice property?'])
S += prob('D2', 'Job sequencing with deadlines', 8)
S += [grid([['Job', 'J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'J7'], ['Profit', '60', '100', '20', '40', '20', '80', '30'], ['Deadline', '2', '1', '3', '2', '1', '4', '3']], [0.8 * inch] + [0.55 * inch] * 7, first_col_head=True)]
S += L(['Run the greedy algorithm. Show the slot array after each job and which jobs are rejected.', 'Total profit? Running time of this algorithm for n jobs and maximum deadline D?'])
S += prob('D3', 'Optimal merge pattern', 6)
S += [P('Six sorted files have sizes <b>15, 3, 8, 12, 5, 20</b>. Merging sizes m and n costs m + n.')]
S += L(['Find the optimal merge order and total cost. Draw the merge tree and confirm cost = Σ size × depth.', 'What is the cost of merging left to right (15+3, then +8, …)?'])
S += prob('D4', 'Huffman: build, encode, decode', 12)
S += [P('Character frequencies: <b>a 45, b 13, c 12, d 16, e 9, f 5</b> (100 characters).')]
S += L(['Build the Huffman tree (when merging, the smaller weight becomes the left child; left = 0, right = 1). Give every code.',
        'Total bits for the 100 characters? Fixed-length bits? Percentage saved?',
        'Encode the word <b>face</b>.', 'Decode <b>10101111001101</b>.'])
S += prob('D5', 'When greedy fails', 7)
S += L(['Coins {1, 5, 6, 9}, amount 11. What does largest-coin-first give? What is optimal?', 'US coins {1, 5, 10, 25}, amount 63: greedy result? (Greedy happens to be optimal for this coin system.)',
        'In one or two sentences each, state the greedy-choice property and optimal substructure, and say which one fails in (a).'])

S += part('E', 'Graphs, spanning trees and shortest paths', 52)
S += prob('E1', 'Representations and tree facts', 7)
G1n = {'A': (0, 1), 'B': (1.5, 2), 'C': (1.5, 0), 'D': (3, 1), 'E': (4.5, 0)}
G1e = [('A', 'B', 3), ('A', 'C', 1), ('B', 'C', 7), ('B', 'D', 5), ('C', 'D', 2), ('D', 'E', 7), ('C', 'E', 6)]
S += [graph(G1n, G1e, W=360, H=150, sx=70, sy=55, ox=25, oy=20)]
S += L(['Write the weighted adjacency matrix and the adjacency list.', 'Give every degree and check the handshake lemma.',
        'How many edges does any spanning tree of this graph have? Run Kruskal quickly: what is the MST cost?',
        'Space of each representation for V vertices and E edges, and which one you would use for a road network.'])
S += prob('E2', 'Prim, with key table', 10)
G2n = {'A': (0, 2), 'B': (2, 3), 'C': (4, 3), 'D': (1, 1), 'E': (3, 1.6), 'F': (2, 0), 'G': (4, 0)}
G2e = [('A', 'B', 7), ('A', 'D', 5), ('B', 'C', 8), ('B', 'D', 9), ('B', 'E', 7), ('C', 'E', 5), ('D', 'E', 15), ('D', 'F', 6), ('E', 'F', 8), ('E', 'G', 9), ('F', 'G', 11)]
S += [graph(G2n, G2e, W=360, H=210, sx=75, sy=55, ox=30, oy=22)]
S += [P('Run Prim from <b>A</b>. Keep a table of key[v] (cheapest known edge into the tree) for every vertex after each step, and list the edges in the order they are added. Give the MST weight.')]
S += prob('E3', 'Kruskal, with union–find', 10)
S += [P('Same graph as E2. Sort the edges, then run Kruskal. For every edge examined write accept or reject and the disjoint sets after it. Stop when you have V − 1 edges. Check the weight against E2.')]
S += prob('E4', 'Dijkstra, full table', 13)
G4n = {'S': (0, 1), 'A': (1.5, 2), 'B': (1.5, 0), 'C': (3, 2), 'D': (3, 0), 'T': (4.5, 1)}
G4e = [('S', 'A', 4), ('S', 'B', 2), ('B', 'A', 1), ('A', 'C', 5), ('B', 'C', 8), ('B', 'D', 10), ('C', 'D', 2), ('C', 'T', 6), ('D', 'T', 2)]
S += [graph(G4n, G4e, directed=True, W=380, H=150, sx=72, sy=52, ox=25, oy=20)]
S += L(['Run Dijkstra from S. One row per finalized vertex, one column per vertex (tentative distance), plus the parent of each vertex at the end.',
        'Give the shortest path and its cost to every vertex.', 'For this graph (V = 6, E = 9), compare the matrix version O(V²) with the heap version O((V + E) log V).'])
S += prob('E5', 'Bellman–Ford and a negative cycle', 12)
G5n = {'S': (0, 1), 'A': (1.5, 2), 'B': (1.5, 0), 'C': (3, 2), 'D': (3, 0)}
G5e = [('S', 'A', 6), ('S', 'B', 4), ('B', 'A', -2), ('A', 'C', 3), ('C', 'D', 2), ('B', 'D', 5), ('A', 'D', 4)]
S += [graph(G5n, G5e, directed=True, W=320, H=150, sx=75, sy=52, ox=25, oy=20)]
S += [P('Relax the edges in exactly this order every pass: <b>(A,C,3), (B,A,−2), (S,A,6), (S,B,4), (C,D,2), (B,D,5), (A,D,4)</b>. Source S.')]
S += L(['Show dist[] after each pass. When can you stop early? Give the final distances and parents.',
        'Now add edge <b>(D,B,−6)</b> at the end of the edge order. Find the cycle it creates and its weight. Run the V − 1 = 4 passes and the extra check pass: what tells you there is a negative cycle?',
        'Why would Dijkstra be unsafe on the original graph even though it has no negative cycle?'])

S += part('F', 'Dynamic programming', 60)
S += prob('F1', '0/1 knapsack DP table and traceback', 14)
S += [P('Capacity <b>7</b>. Items (weight, profit): 1 (1, 1), 2 (3, 4), 3 (4, 5), 4 (5, 7).')]
S += L(['Fill V[i, c] for i = 0…4, c = 0…7 using V[i, c] = max(V[i−1, c], pᵢ + V[i−1, c − wᵢ]) when wᵢ ≤ c.',
        'Trace back which items are taken, and the maximum profit.', 'What does greedy by p/w ratio give for the same 0/1 instance?'])
S += prob('F2', 'Coin change DP', 8)
S += [P('Coins <b>{1, 5, 6, 9}</b>, unlimited supply, target <b>11</b>.')]
S += L(['Fill dp[0…11] where dp[a] = min coins to make a, writing the min(…) you evaluated for a = 7, 10 and 11.',
        'Reconstruct the coins using a last_coin array.', 'Time and space in terms of k coins and amount A.'])
S += prob('F3', 'LCS table and traceback', 12)
S += [P('X = <b>AGGTAB</b> (rows), Y = <b>GXTXAYB</b> (columns).')]
S += L(['Fill the (6+1) × (7+1) table.', 'Trace back from the bottom-right (on a tie, move up) to recover an LCS. Length?', 'Time and space of the table, and of the traceback.'])
S += prob('F4', 'TSP: brute force and Held–Karp', 18)
S += [P('Asymmetric cost matrix, start city 1 (c<sub>ij</sub> = cost from row i to column j):'),
      grid([['from \\ to', '1', '2', '3', '4'], ['1', '0', '4', '1', '9'], ['2', '3', '0', '6', '11'], ['3', '4', '1', '0', '2'], ['4', '6', '5', '8', '0']], [0.9 * inch] + [0.6 * inch] * 4, first_col_head=True)]
S += L(['Brute force: list all (n − 1)! tours from city 1 with their costs.',
        'Held–Karp: compute every g(i, S) for |S| = 0, 1, 2, then g(1, {2, 3, 4}). Recover the tour from the argmins.',
        'How many (i, S) states does Held–Karp use for n = 4? Give both algorithms\' running times for general n.'])
S += prob('F5', 'Fibonacci: naive, memo, table', 8)
S += L(['Draw the call tree of naive fib(6) (base n ≤ 1). Total calls? How many times is fib(2) computed?',
        'With memoization (cache checked at the start of each call), how many calls are made in total? How many distinct states exist?',
        'Write the tabulated version and the two-variable version, with time and extra space for each.'])

S += part('G', 'P, NP, NP-hard and NP-complete', 17)
S += prob('G1', 'Certificates, verifiers, classification', 8)
S += L(['Subset Sum instance: set {3, 34, 4, 12, 5, 2}, target 9. Give a certificate, describe the verifier step by step, and state its running time.',
        'Classify each decision problem as <b>P</b>, <b>NP-complete</b> or <b>NP-hard (not known to be in NP)</b>: (i) Is there an s–t path of total weight ≤ D (weights ≥ 0)? (ii) Does G have a Hamiltonian cycle? (iii) Find the minimum-cost TSP tour. (iv) Is there an MST of weight ≤ K? (v) Is G 3-colorable? (vi) Do two strings have a common subsequence of length ≥ k?',
        'Write the decision version of the 0/1 knapsack problem.'])
S += prob('G2', '3-SAT to Clique by hand', 9)
S += [P('φ = (x₁ ∨ ¬x₂ ∨ x₃) ∧ (¬x₁ ∨ x₂ ∨ x₃) ∧ (x₁ ∨ x₂ ∨ ¬x₃)')]
S += L(['Build the reduction graph: one vertex per literal occurrence; connect two vertices from different clauses unless they are a variable and its negation. How many vertices and edges?',
        'Find a 3-clique and read off a satisfying assignment. Check it against φ.',
        'This reduction shows 3-SAT ≤<font size="8">p</font> Clique. Which problem\'s hardness does it prove, and why would Clique ≤<font size="8">p</font> 3-SAT not prove it?'])

# ================= ANSWER KEY =================
S += [PageBreak(), P('Answer key', 'title'), P('Full worked solutions. Your table layout may differ; the numbers should not.', 'sub')]

S += prob('A1', 'Frequency counting')
S += [P('<b>(a)</b> The inner body runs i times for each i: Σ<sub>i=1..n</sub> i = n(n+1)/2. <b>Θ(n²)</b>.'),
      P('<b>(b)</b> Outer: i = 1, 2, 4, 8 while i &lt; 16 → 4 iterations (⌈log₂ n⌉). Inner: j = 0, 2, …, 14 → 8 iterations (⌈n/2⌉). Count = 4 × 8 = <b>32</b>. In general ⌈log₂ n⌉·⌈n/2⌉ = <b>Θ(n log n)</b>.'),
      P('<b>(c)</b> For a given i the inner body runs ⌊√i⌋ times (k = 1 … ⌊√i⌋). Count = Σ<sub>i=1..n</sub> ⌊√i⌋. Since √i ≤ √n, the sum is ≤ n√n; and the top half (i ≥ n/2) alone contributes at least (n/2)·√(n/2) − n/2. So the count is <b>Θ(n√n) = Θ(n<super>1.5</super>)</b>.')]
S += prob('A2', 'Proving Θ')
S += [P('<b>(a)</b> Upper: for n ≥ 1, 5n ≤ 5n² and 2 ≤ 2n², so 3n² + 5n + 2 ≤ 10n² → c₂ = 10. Lower: 3n² ≤ 3n² + 5n + 2 for n ≥ 1 → c₁ = 3. With n₀ = 1: 3n² ≤ f(n) ≤ 10n², so <b>f = Θ(n²)</b>.'),
      P('<b>(b)</b> Suppose n³ ≤ c·n² for all n ≥ n₀. Divide by n²: n ≤ c for all n ≥ n₀. Take n = max(n₀, ⌈c⌉ + 1): then n &gt; c, a contradiction. So <b>n³ ≠ O(n²)</b>.'),
      P('<b>(c)</b> 2ⁿ⁺³/2ⁿ = 8, a constant, so <b>2ⁿ⁺³ = O(2ⁿ)</b> (c = 8). 3ⁿ/2ⁿ = (1.5)ⁿ → ∞, so <b>3ⁿ ≠ O(2ⁿ)</b>: the exponent base matters.')]
S += prob('A3', 'Ranking (slowest → fastest)')
S += [grid([['Rank', 'Function(s)', 'Why'],
            ['1', 'n<super>1/lg n</super>', '= 2<super>lg n · (1/lg n)</super> = 2, a constant'],
            ['2', '(lg n)²', 'any power of lg n is below any nᵉ'],
            ['3', '√n', 'n<super>0.5</super>'],
            ['4', 'n, 2<super>lg n</super>', '2<super>lg n</super> = n'],
            ['5', 'n log n, lg(n!)', 'Stirling: lg(n!) = Θ(n log n)'],
            ['6', 'n², 4<super>lg n</super>', '4<super>lg n</super> = n<super>lg 4</super> = n²'],
            ['7', 'n³', 'polynomial'],
            ['8', '2ⁿ', 'exponential'],
            ['9', '3ⁿ', '3ⁿ/2ⁿ = 1.5ⁿ → ∞'],
            ['10', '2<super>2n</super> = 4ⁿ', '4ⁿ/3ⁿ → ∞'],
            ['11', 'n!', 'n!/4ⁿ → ∞ (each extra factor eventually exceeds 4)']], [0.5 * inch, 1.8 * inch, 4.2 * inch], center=False)]

S += prob('B1', 'Substitution')
S += [P('<b>(a)</b> T(n) = T(n−1) + 2n = T(n−2) + 2(n−1) + 2n = … = T(n−k) + 2[(n−k+1) + … + n]. With k = n: T(n) = T(0) + 2·n(n+1)/2 = <b>n² + n + 1 = Θ(n²)</b>. Check: T(1) = 1 + 2 = 3, T(2) = 7, T(3) = 13, T(4) = 21, T(5) = 31, and 5² + 5 + 1 = 31.'),
      P('<b>(b)</b> T(n) = 2T(n−1) + 1 = 4T(n−2) + 2 + 1 = … = 2ᵏT(n−k) + (2ᵏ − 1). With k = n: 2ⁿ + 2ⁿ − 1 = <b>2ⁿ⁺¹ − 1 = Θ(2ⁿ)</b> calls. Depth is only <b>n + 1</b> frames: the two recursive calls run one after the other, so only one chain from n down to 0 is on the stack at a time.'),
      P('<b>(c)</b> Base: T(0) = 1 = 0 + 0 + 1. Step: assume T(n−1) = (n−1)² + (n−1) + 1 = n² − n + 1. Then T(n) = n² − n + 1 + 2n = n² + n + 1.')]
S += prob('B2', 'Recursion trees')
S += [P('<b>(a)</b> Level i has 2ⁱ nodes of size n/2ⁱ, total cost n per level, for levels 0 … log₂ n − 1; the bottom level has n leaves of cost 1. T(n) = n log₂ n + n = <b>Θ(n log n)</b>. T(16) = 16·4 + 16 = <b>80</b> (check: T(2) = 4, T(4) = 12, T(8) = 32, T(16) = 80).'),
      P('<b>(b)</b> Level i: 3ⁱ nodes of size n/4ⁱ, each costing (n/4ⁱ)², so level cost = (3/16)ⁱ n². Sum ≤ n² · 1/(1 − 3/16) = (16/13) n². Root dominates: <b>Θ(n²)</b>. (Master check: 3 &lt; 4², case 3a.)')]
S += prob('B3', 'Master theorem')
S += [grid([['', 'a, b, k, p', 'a vs bᵏ', 'Case', 'Answer'],
            ['(a)', '9, 3, 1, 0', '9 &gt; 3', '1', 'Θ(n<super>log₃ 9</super>) = Θ(n²)'],
            ['(b)', '8, 2, 3, 0', '8 = 8', '2a', 'Θ(n³ log n)'],
            ['(c)', '1, 3/2, 0, 0', '1 = 1', '2a', 'Θ(log n)'],
            ['(d)', '3, 4, 1, 1', '3 &lt; 4', '3a', 'Θ(n log n)'],
            ['(e)', '2, 2, 1, −1', '2 = 2', '2b', 'Θ(n log log n)'],
            ['(f)', '6, 3, 2, 1', '6 &lt; 9', '3a', 'Θ(n² log n)'],
            ['(g)', '4, 2, 2, −2', '4 = 4', '2c', 'Θ(n²)'],
            ['(h)', 'a = 2ⁿ', '—', 'none', 'Does not apply: a is not a constant']], [0.4 * inch, 1.3 * inch, 0.9 * inch, 0.6 * inch, 3.3 * inch])]
S += prob('B4', 'Recurrences from code')
S += [P('<b>fun:</b> T(n) = 3T(n/2) + n (the loop is Θ(n)). a = 3 &gt; 2¹ → case 1 → <b>Θ(n<super>log₂ 3</super>) ≈ Θ(n<super>1.585</super>)</b>. Depth Θ(log n) (n halves each level).'),
      P('<b>g:</b> T(0) = 1, T(n) = 2T(n−1) + 1 → <b>2ⁿ⁺¹ − 1 = Θ(2ⁿ)</b> calls, depth <b>n + 1</b> = Θ(n).')]

S += prob('C1', 'Binary search')
for key in (58, 20):
    r, tr = V.binsearch(A, key)
    rows = [['low', 'high', 'mid', 'A[mid]', 'decision']]
    for lo, hi, mid, val in tr:
        if mid is None: rows.append([lo, hi, '—', '—', 'low &gt; high → return −1'])
        else: rows.append([lo, hi, mid, val, 'found' if val == key else ('key &lt; A[mid] → high = mid − 1' if key < val else 'key &gt; A[mid] → low = mid + 1')])
    S += [P(f'<b>({"a" if key == 58 else "b"}) key {key}:</b> returns <b>{r}</b> after {sum(1 for t in tr if t[2] is not None)} comparisons.'), grid(rows, [0.6 * inch, 0.6 * inch, 0.6 * inch, 0.8 * inch, 3.0 * inch]), Spacer(1, 4)]
S += [P('<b>(c)</b> ⌊log₂ 16⌋ + 1 = <b>5</b>. Only keys reached at the deepest level, such as A[15] = 85 (mids 7, 11, 13, 14, 15), take 5 comparisons, as do unsuccessful searches that run off that branch.')]
S += prob('C2', 'Hashing')
T, pr = V.linprobe([22, 1, 13, 11, 24, 33, 18, 42, 31], 11)
S += [P('<b>(a)</b> Linear probing (home slot = k mod 11):'),
      grid([['slot'] + [str(i) for i in range(11)], ['key'] + [('—' if x is None else str(x)) for x in T]], [0.5 * inch] + [0.5 * inch] * 11, head=False, first_col_head=True),
      P('Extra probes: ' + ', '.join(f'{k} → {pr[k]}' for k in [22, 1, 13, 11, 24, 33, 18, 42, 31]) + '. 11 starts at 0 and walks 0, 1, 2 → slot 3; 33 starts at 0 and walks to slot 5. That pile-up at the front of the table is primary clustering.')]
ch = {}
for k in [22, 1, 13, 11, 24, 33, 18, 42, 31]: ch.setdefault(k % 11, []).append(k)
S += [P('<b>(b)</b> Chaining: ' + '; '.join(f'[{b}]: ' + ' → '.join(map(str, v)) for b, v in sorted(ch.items())) + '. All other buckets are empty.'),
      P('<b>(c)</b> α = 9/11 ≈ 0.82. Chaining: expected Θ(1 + α) = Θ(1); worst case Θ(n) if every key lands in one bucket.')]
S += prob('C3', 'Bubble sort')
passes, comps, swaps = V.bubble([29, 10, 14, 37, 13])
S += [grid([['After pass', 'Array', 'Swaps in pass']] + [[str(i + 1), ' '.join(map(str, p)), s] for i, (p, s) in enumerate(zip(passes, ['3 (29↔10, 29↔14, 37↔13)', '1 (29↔13)', '1 (14↔13)', '0 → stop']))], [0.9 * inch, 2.2 * inch, 3.0 * inch]),
      P(f'Comparisons 4 + 3 + 2 + 1 = <b>{comps}</b>; swaps <b>{swaps}</b> (one per inversion). For n = 5: best case (sorted, one pass) 4 comparisons; worst case 10 comparisons and 10 swaps (reverse order).')]
S += prob('C4', 'Merge sort')
log = []; V.mergesort([38, 27, 43, 3, 9, 82, 10, 15], log)
S += [P('<b>(a)</b> Divide: [38 27 43 3 | 9 82 10 15] → [38 27 | 43 3] [9 82 | 10 15] → single elements.'),
      grid([['Merge', 'Left', 'Right', 'Result', 'Comparisons']] + [[str(i + 1), ' '.join(map(str, l)), ' '.join(map(str, r)), ' '.join(map(str, o)), c] for i, (dpt, l, r, o, c) in enumerate(log)], [0.6 * inch, 1.3 * inch, 1.3 * inch, 2.1 * inch, 0.9 * inch]),
      P(f'<b>(b)</b> Total comparisons = <b>{sum(x[4] for x in log)}</b>. The last merge: 3v9, 27v9, 27v10, 27v15, 27v82, 38v82, 43v82 = 7, then 82 is copied.'),
      P('<b>(c)</b> T(n) = 2T(n/2) + cn. a = 2 = 2¹ → case 2a → Θ(n log n). The split is always even and every level merges all n items whatever the input order, so the best, average and worst cases are all Θ(n log n).')]
S += prob('C5', 'Quick sort')
B0 = [13, 19, 9, 5, 12, 8, 7, 4, 21, 2, 6, 11]; Aq = B0[:]; plog = []; p0 = V.qs_partition(Aq, 0, 11, plog)
S += [P('<b>(a)</b> First partition, pivot 13:'),
      grid([['Step', 'i stops at', 'j stops at', 'Action', 'Array after'],
            ['1', '19 (idx 1)', '11 (idx 11)', 'swap', ' '.join(map(str, plog[0][3]))],
            ['2', '21 (idx 8)', '6 (idx 10)', 'swap', ' '.join(map(str, plog[1][3]))],
            ['3', '21 (idx 10)', '2 (idx 9)', 'i ≥ j: swap pivot ↔ A[9]', ' '.join(map(str, plog[2][3]))]], [0.5 * inch, 0.9 * inch, 0.9 * inch, 1.6 * inch, 2.6 * inch]),
      P(f'Pivot 13 is final at index <b>{p0}</b>. Recurse on indices 0–8 and 10–11.')]
calls = []; Aq = B0[:]; V.quicksort(Aq, 0, 11, calls)
rows = [['Call (low, high)', 'Subarray before', 'After', 'Pivot → index']]
Aq = B0[:]
for lo, hi, after, p, full in calls:
    before = Aq[lo:hi + 1]; rows.append([f'({lo}, {hi})', ' '.join(map(str, before)), ' '.join(map(str, after)), f'{before[0]} → {p}']); Aq = full[:]
S += [P('<b>(b)</b> Every partition call on a subarray of size ≥ 2, in the order they run:'), grid(rows, [1.1 * inch, 2.2 * inch, 2.2 * inch, 1.0 * inch]),
      P(f'Sorted: {" ".join(map(str, Aq))}.'),
      P(f'<b>(c)</b> <b>{len(calls)}</b> partition calls on subarrays of size ≥ 2. On already-sorted input with a first-element pivot, every split is 0 : n−1, so the depth is n − 1 = 11 levels and the time is Θ(n²).')]

S += prob('D1', 'Knapsack')
items = [(i + 1, p, w) for i, (p, w) in enumerate(zip([12, 10, 8, 11, 14, 7], [4, 6, 5, 7, 3, 1]))]
tot, taken = V.frac_knap(items, 18)
S += [grid([['Item', '1', '2', '3', '4', '5', '6'], ['p/w'] + [f'{p / w:.3g}' for _, p, w in items]], [0.8 * inch] + [0.6 * inch] * 6, first_col_head=True),
      P('<b>(a)</b> Order 6 (7) → 5 (4.67) → 1 (3) → 2 (1.67) → 3 (1.6) → 4 (1.57). Take 6, 5, 1, 2 whole: weight 1 + 3 + 4 + 6 = 14, profit 7 + 14 + 12 + 10 = 43. Remaining capacity 4: take 4/5 of item 3 → + 6.4. <b>Maximum = 49.4</b>. Item 4 untouched.'),
      P('<b>(b)</b> 0/1 with ratio order: take 6, 5, 1, 2 (weight 14, profit 43); item 3 (w 5) and item 4 (w 7) do not fit in 4. <b>Profit 43.</b>'),
      P('<b>(c)</b> Items {1, 2, 3, 5}: weight 4 + 6 + 5 + 3 = 18, profit 12 + 10 + 8 + 14 = <b>44 &gt; 43</b> (44 is the true 0/1 optimum, confirmed by the DP). Taking the high-ratio item 6 wastes 4 units of capacity that cannot be filled, so the greedy-choice property fails for 0/1 knapsack; that is why it needs DP.')]
S += prob('D2', 'Job sequencing')
S += [grid([['Job (profit, deadline)', 'Try slots', 'Result', 'Slots 1 2 3 4'],
            ['J2 (100, 1)', '1', 'slot 1', 'J2 _ _ _'], ['J6 (80, 4)', '4', 'slot 4', 'J2 _ _ J6'], ['J1 (60, 2)', '2', 'slot 2', 'J2 J1 _ J6'],
            ['J4 (40, 2)', '2, 1 full', 'reject', 'J2 J1 _ J6'], ['J7 (30, 3)', '3', 'slot 3', 'J2 J1 J7 J6'], ['J3 (20, 3)', '3, 2, 1 full', 'reject', 'same'], ['J5 (20, 1)', '1 full', 'reject', 'same']],
           [1.6 * inch, 1.3 * inch, 1.0 * inch, 2.0 * inch]),
      P('Schedule <b>J2, J1, J7, J6</b>; profit 100 + 60 + 30 + 80 = <b>270</b>. (J3 and J5 tie at 20; either order gives the same result.) Time O(n log n + nD); O(n²) when D ≤ n.')]
S += prob('D3', 'Optimal merge')
S += [P('Merges: 3 + 5 = <b>8</b>; 8 + 8 = <b>16</b>; 12 + 15 = <b>27</b>; 16 + 20 = <b>36</b>; 27 + 36 = <b>63</b>. Total = 8 + 16 + 27 + 36 + 63 = <b>150</b>.'),
      tree_drawing(('63', ('27', ('12',), ('15',)), ('36', ('16', ('8', ('3',), ('5',)), ('8 (file)',)), ('20',))), W=430, H=150),
      P('Check: depths 12: 2, 15: 2, 20: 2, file 8: 3, 3: 4, 5: 4 → 24 + 30 + 40 + 24 + 12 + 20 = 150.'),
      P('<b>(b)</b> Left to right: 18, 26, 38, 43, 63 → <b>188</b>, which is 38 more than optimal.')]
S += prob('D4', 'Huffman')
S += [P('Merges (smaller = left): f5 + e9 = 14; c12 + b13 = 25; 14 + d16 = 30; 25 + 30 = 55; a45 + 55 = 100.'),
      tree_drawing(('100', ('a 45',), ('55', ('25', ('c 12',), ('b 13',)), ('30', ('14', ('f 5',), ('e 9',)), ('d 16',)))), W=430, H=170),
      grid([['Char', 'a', 'b', 'c', 'd', 'e', 'f'], ['Code', '0', '101', '100', '111', '1101', '1100'], ['Bits', '45×1', '13×3', '12×3', '16×3', '9×4', '5×4']], [0.7 * inch] + [0.7 * inch] * 6, first_col_head=True),
      P('<b>(b)</b> 45 + 39 + 36 + 48 + 36 + 20 = <b>224 bits</b> (= internal sums 14 + 25 + 30 + 55 + 100). Fixed length: ⌈log₂ 6⌉ = 3 bits → 300 bits. Saved 76/300 ≈ <b>25.3%</b>.'),
      P('<b>(c)</b> face = 1100 · 0 · 100 · 1101 = <b>110001001101</b>.'),
      P('<b>(d)</b> 101 | 0 | 111 | 1100 | 1101 = <b>b a d f e</b> ("badfe").')]
S += prob('D5', 'When greedy fails')
S += [P('<b>(a)</b> Greedy: 9 + 1 + 1 = <b>3 coins</b>. Optimal: 5 + 6 = <b>2 coins</b>.'),
      P('<b>(b)</b> 63 = 25 + 25 + 10 + 1 + 1 + 1 → 6 coins (optimal for US coins).'),
      P('<b>(c)</b> Greedy-choice property: some optimal solution begins with the greedy choice. Optimal substructure: after that choice, the rest of an optimal solution is an optimal solution to the remaining subproblem. Coin change has optimal substructure (dp[a] = 1 + dp[a − c]) but in (a) the <b>greedy-choice property fails</b>: no optimal way to make 11 uses the 9.')]

S += prob('E1', 'Representations')
names = 'ABCDE'; Wm = {(u, v): w for u, v, w in G1e}; Wm.update({(v, u): w for u, v, w in G1e})
S += [P('<b>(a)</b> Matrix (— = no edge) and list:'),
      grid([[''] + list(names)] + [[a] + [str(Wm.get((a, b), '—')) for b in names] for a in names], [0.45 * inch] * 6, first_col_head=True),
      P('A: B3, C1 · B: A3, C7, D5 · C: A1, B7, D2, E6 · D: B5, C2, E7 · E: D7, C6'),
      P('<b>(b)</b> deg A 2, B 3, C 4, D 3, E 2 → sum 14 = 2 × 7 edges.'),
      P('<b>(c)</b> V − 1 = 4 edges. Kruskal: accept A–C 1, C–D 2, A–B 3; reject B–D 5 (cycle A–B–D–C); accept C–E 6 → <b>MST cost 12</b>.'),
      P('<b>(d)</b> Matrix Θ(V²), list Θ(V + E). A road network is sparse (each junction has few roads), so use an adjacency list.')]
S += prob('E2', 'Prim from A')
order, tot = V.prim('ABCDEFG', G2e, 'A')
S += [grid([['Step', 'Add edge', 'Tree', 'key[] for vertices not yet in the tree'],
            ['1', 'A–D (5)', 'A D', 'B 7, F 6, E 15'], ['2', 'D–F (6)', 'A D F', 'B 7, E 8, G 11'], ['3', 'A–B (7)', 'A D F B', 'C 8, E 7, G 11'],
            ['4', 'B–E (7)', '… E', 'C 5, G 9'], ['5', 'E–C (5)', '… C', 'G 9'], ['6', 'E–G (9)', 'all 7', '—']], [0.5 * inch, 1.0 * inch, 1.3 * inch, 3.7 * inch]),
      P(f'MST weight 5 + 6 + 7 + 7 + 5 + 9 = <b>{tot}</b>.')]
S += prob('E3', 'Kruskal')
S += [grid([['Edge', 'Result', 'Sets after'],
            ['A–D 5', 'accept', '{A,D} B C E F G'], ['C–E 5', 'accept', '{A,D} {C,E} B F G'], ['D–F 6', 'accept', '{A,D,F} {C,E} B G'],
            ['A–B 7', 'accept', '{A,B,D,F} {C,E} G'], ['B–E 7', 'accept', '{A,B,C,D,E,F} G'], ['B–C 8', 'reject (same set)', 'unchanged'],
            ['E–F 8', 'reject', 'unchanged'], ['B–D 9', 'reject', 'unchanged'], ['E–G 9', 'accept: 6 edges, stop', 'all one set']], [1.0 * inch, 1.8 * inch, 3.7 * inch]),
      P('Weight 5 + 5 + 6 + 7 + 7 + 9 = <b>39</b>, the same as Prim. (If you examined E–G 9 before B–D 9 you accept it and stop without ever looking at B–D. Both orders are correct.)')]
S += prob('E4', 'Dijkstra from S')
done, dist, par, rows_ = V.dijkstra('SABCDT', G4e, 'S', True)
tab = [['Finalize', 'S', 'A', 'B', 'C', 'D', 'T']]
for u, dd in rows_: tab.append([f'{u} ({dd[u]})'] + [fmt(dd[v]) for v in 'SABCDT'])
S += [grid(tab, [1.0 * inch] + [0.6 * inch] * 6),
      P('Updates: S → A 4, B 2. B → A 3 (2 + 1), C 10, D 12. A → C 8. C → D 10, T 14. D → T 12.'),
      P('<b>(b)</b> ' + '; '.join(f'{v}: {"→".join(V.path(par, v))} = {dist[v]}' for v in 'ABCDT') + '.'),
      P('<b>(c)</b> Matrix: V² = 36 steps. Heap: (V + E) log V ≈ 15 × 2.6 ≈ 39. On a graph this small they are about equal. The heap wins only when E is much smaller than V² on large graphs.')]
S += prob('E5', 'Bellman–Ford')
dist5, par5, passes5, neg5 = V.bellman('SABCD', [('A', 'C', 3), ('B', 'A', -2), ('S', 'A', 6), ('S', 'B', 4), ('C', 'D', 2), ('B', 'D', 5), ('A', 'D', 4)], 'S')
S += [grid([['After pass', 'S', 'A', 'B', 'C', 'D']] + [[str(i + 1)] + [fmt(p[v]) for v in 'SABCD'] for i, p in enumerate(passes5)], [1.0 * inch] + [0.7 * inch] * 5),
      P('<b>(a)</b> Pass 1: A = 6, B = 4, D = 9 (C is unreachable when its edge is relaxed). Pass 2: C = 9, A = 4 − 2 = 2, D = 2 + 4 = 6. Pass 3: C = 2 + 3 = 5. Pass 4 changes nothing, so you can stop early. Final: <b>A 2 (S→B→A), B 4 (S→B), C 5 (S→B→A→C), D 6 (S→B→A→D)</b>.')]
E2b = [('A', 'C', 3), ('B', 'A', -2), ('S', 'A', 6), ('S', 'B', 4), ('C', 'D', 2), ('B', 'D', 5), ('A', 'D', 4), ('D', 'B', -6)]
d_ = {v: math.inf for v in 'SABCD'}; d_['S'] = 0; prow = []
for k in range(5):
    for u, v, w in E2b:
        if d_[u] + w < d_[v]: d_[v] = d_[u] + w
    prow.append(dict(d_))
S += [P('<b>(b)</b> Cycle B → A → C → D → B: −2 + 3 + 2 − 6 = <b>−3</b>, a negative cycle.'),
      grid([['Pass', 'S', 'A', 'B', 'C', 'D']] + [[('check' if i == 4 else str(i + 1))] + [fmt(p[v]) for v in 'SABCD'] for i, p in enumerate(prow)], [1.0 * inch] + [0.7 * inch] * 5),
      P('After the 4 required passes, the check pass still lowers distances (A −7 → −11, …). Without a negative cycle everything would be final after V − 1 passes, so <b>a negative cycle is reachable</b> and shortest paths are undefined.'),
      P('<b>(c)</b> Here Dijkstra happens to be right: B (4) is finalized before A, so A drops to 2 before A is finalized. Nothing guarantees that. If S→B weighed 7, Dijkstra would finalize A at 6 first and then ignore the cheaper S→B→A = 7 − 2 = 5, because a finalized vertex is never updated. Bellman–Ford has no "finalized" step, so negative edges are safe for it.')]

S += prob('F1', '0/1 knapsack DP')
Vt, take = V.knap01([1, 4, 5, 7], [1, 3, 4, 5], 7)
rows = [['i (w, p) \\ c'] + [str(c) for c in range(8)]]
lab = ['0', '1 (1, 1)', '2 (3, 4)', '3 (4, 5)', '4 (5, 7)']
for i in range(5): rows.append([lab[i]] + [str(x) for x in Vt[i]])
S += [grid(rows, [1.0 * inch] + [0.55 * inch] * 8, first_col_head=True, hl=[(5, 8), (4, 8), (3, 4)]),
      P('<b>(b)</b> V[4,7] = 9 = V[3,7] → skip item 4. V[3,7] = 9 ≠ V[2,7] = 5 → take item 3, capacity 7 − 4 = 3. V[2,3] = 4 ≠ V[1,3] = 1 → take item 2, capacity 0. <b>Items {2, 3}, profit 9.</b>'),
      P('<b>(c)</b> Ratios: 1, 1.33, 1.25, 1.4. Greedy takes item 4 (w 5, p 7); then item 2 (w 3) does not fit in 2, nor item 3; item 1 fits → total <b>8 &lt; 9</b>.')]
S += prob('F2', 'Coin change')
dp, coinsused = V.coin([1, 5, 6, 9], 11)
S += [grid([['a'] + [str(i) for i in range(12)], ['dp[a]'] + [str(x) for x in dp]], [0.6 * inch] + [0.47 * inch] * 12, head=False, first_col_head=True),
      P('dp[7] = min(1 + dp[6], 1 + dp[2], 1 + dp[1]) = min(2, 3, 2) = 2. dp[10] = min(1 + dp[9], 1 + dp[5], 1 + dp[4], 1 + dp[1]) = min(2, 2, 5, 2) = 2. dp[11] = min(1 + dp[10], 1 + dp[6], 1 + dp[5], 1 + dp[2]) = min(3, 2, 2, 3) = <b>2</b>.'),
      P(f'<b>(b)</b> last_coin[11] = 5 (or 6 on a tie, depending on loop order) → 11 − 5 = 6 → last_coin[6] = 6 → 0. Coins <b>5 + 6</b>.'),
      P('<b>(c)</b> O(kA) time (A + 1 states × k coins = 4 × 12 here), O(A) space.')]
S += prob('F3', 'LCS')
dpl, lcs_s = V.lcs('AGGTAB', 'GXTXAYB')
E_ = '<font name="Cambria">∅</font>'
rows = [['', E_] + list('GXTXAYB')]
for i, ch_ in enumerate('∅AGGTAB'): rows.append([E_ if ch_ == '∅' else ch_] + [str(x) for x in dpl[i]])
S += [grid(rows, [0.45 * inch] * 9, first_col_head=True),
      P(f'<b>(b)</b> (6,7) B = B: record B → (5,6) A ≠ Y: left is larger (3 &gt; 2) → (5,5) A = A: record A → (4,4) T ≠ X: left (2 &gt; 1) → (4,3) T = T: record T → (3,2) G ≠ X: tie, go up → (2,2) G ≠ X: left (1 &gt; 0) → (2,1) G = G: record G → stop. Reversed: <b>{lcs_s}</b>, length <b>{dpl[-1][-1]}</b>.'),
      P('<b>(c)</b> Table O(mn) time and space (here 7 × 8 = 56 cells). Traceback O(m + n).')]
S += prob('F4', 'TSP')
C = [[0, 4, 1, 9], [3, 0, 6, 11], [4, 1, 0, 2], [6, 5, 8, 0]]
tours = V.tsp_all(C)
S += [grid([['Tour', 'Cost']] + [['→'.join(str(x + 1) for x in t), (f'<b>{c}</b>' if c == min(cc for _, cc in tours) else str(c))] for t, c in tours], [2.0 * inch, 0.8 * inch]),
      P('<b>(b)</b> Held–Karp:'),
      grid([['|S|', 'Values'],
            ['0', 'g(2,∅) = c21 = 3; g(3,∅) = 4; g(4,∅) = 6'],
            ['1', 'g(2,{3}) = 6 + 4 = 10; g(2,{4}) = 11 + 6 = 17; g(3,{2}) = 1 + 3 = 4; g(3,{4}) = 2 + 6 = 8; g(4,{2}) = 5 + 3 = 8; g(4,{3}) = 8 + 4 = 12'],
            ['2', 'g(2,{3,4}) = min(6 + 8, 11 + 12) = 14 (via 3); g(3,{2,4}) = min(1 + 17, 2 + 8) = 10 (via 4); g(4,{2,3}) = min(5 + 10, 8 + 4) = 12 (via 3)'],
            ['3', 'g(1,{2,3,4}) = min(4 + 14, 1 + 10, 9 + 12) = min(18, 11, 21) = <b>11</b> (via 3)']], [0.5 * inch, 6.0 * inch], center=False),
      P('Argmins: 1 → 3 (g(3,{2,4}) via 4) → 4 (g(4,{2}) via 2) → 2 → 1. Tour <b>1→3→4→2→1, cost 11</b>, which matches brute force.'),
      P('<b>(c)</b> States: for each i ∈ {2, 3, 4} and each S ⊆ the other two cities (4 subsets) = 12, plus the final g(1, {2,3,4}). In general Held–Karp is O(n²·2ⁿ) time and O(n·2ⁿ) space; brute force is O((n − 1)!).')]
S += prob('F5', 'Fibonacci')
naive6, memo6 = V.fib_calls(6)
S += [P(f'<b>(a)</b> Calls: F(6) 1, F(5) 1, F(4) 2, F(3) 3, F(2) 5, F(1) 8, F(0) 5 → <b>{naive6}</b> calls. fib(2) is computed <b>5</b> times.'),
      P(f'<b>(b)</b> Memoized: each of fib(6)…fib(2) is computed once and makes two calls; every second call is a cache hit or a base case. Total 1 + 2·5 = <b>{memo6}</b> calls. Distinct states: F(0)…F(6) = <b>7</b>.'),
      code('def fib_tab(n):                    def fib_two(n):\n    if n <= 1: return n                a, b = 0, 1\n    F = [0] * (n + 1); F[1] = 1        for _ in range(n):\n    for i in range(2, n + 1):              a, b = b, a + b\n        F[i] = F[i-1] + F[i-2]         return a\n    return F[n]'),
      P('<b>(c)</b> Tabulation O(n) time, O(n) table. Two-variable version O(n) time, O(1) space. (Naive O(2ⁿ) time, O(n) stack. Memo O(n) time, O(n) cache + O(n) stack.)')]

S += prob('G1', 'Certificates and classification')
S += [P('<b>(a)</b> Certificate: the subset {4, 5} (or {4, 3, 2}). Verifier: check each element is in the set (and used at most as often as it appears), add them up, and compare with 9: 4 + 5 = 9, so the answer is YES. O(n) time for a certificate of size ≤ n, so Subset Sum is in NP.'),
      grid([['Problem', 'Class', 'Reason'],
            ['(i) s–t path weight ≤ D, w ≥ 0', 'P', 'Run Dijkstra, compare with D'], ['(ii) Hamiltonian cycle', 'NP-complete', 'Vertex order is a certificate; NP-hard'],
            ['(iii) Find min-cost TSP tour', 'NP-hard', 'Optimization, not a YES/NO problem, so not in NP'], ['(iv) MST weight ≤ K', 'P', 'Prim or Kruskal, compare'],
            ['(v) 3-colorable?', 'NP-complete', 'A coloring is checkable edge by edge'], ['(vi) Common subsequence ≥ k', 'P', 'LCS DP in O(mn)']], [2.3 * inch, 1.1 * inch, 3.1 * inch], center=False),
      P('<b>(c)</b> Given weights, profits, capacity C and a target K: is there a subset with total weight ≤ C and total profit ≥ K?')]
S += prob('G2', '3-SAT to Clique')
S += [P('<b>(a)</b> 9 vertices (3 per clause). Between each pair of clauses there are 9 literal pairs; remove contradictions. C1–C2: x₁/¬x₁ and ¬x₂/x₂ → 7 edges. C1–C3: ¬x₂/x₂ and x₃/¬x₃ → 7. C2–C3: ¬x₁/x₁ and x₃/¬x₃ → 7. <b>21 edges</b>; no edges inside a clause.'),
      P('<b>(b)</b> Pick x₁ (C1), x₂ (C2), x₁ (C3): no pair contradicts, so the three are pairwise adjacent → a 3-clique. Set x₁ = T, x₂ = T, x₃ anything. Check: C1 true by x₁, C2 by x₂, C3 by x₁. (Another one: x₃ in C1 and C2 with x₂ in C3 → x₂ = x₃ = T.)'),
      P('<b>(c)</b> 3-SAT ≤<font size="8">p</font> Clique proves <b>Clique is NP-hard</b>: a fast Clique solver would solve 3-SAT, a known NP-complete problem. Together with the easy certificate (the k vertices), Clique is NP-complete. Reducing the other way, Clique ≤<font size="8">p</font> 3-SAT, only shows Clique is no harder than 3-SAT and says nothing about Clique\'s hardness. The arrow must point from the known hard problem to the new one.')]

# ---------- build ----------
def deco(c, d):
    c.saveState(); c.setFont('Segoe', 8.5); c.setFillColor(colors.HexColor('#7a7080'))
    c.drawString(0.75 * inch, 0.5 * inch, 'CSC 482 · White Board Problems · Final exam practice')
    c.drawRightString(letter[0] - 0.75 * inch, 0.5 * inch, f'{d.page}')
    c.setStrokeColor(RULE); c.line(0.75 * inch, 0.68 * inch, letter[0] - 0.75 * inch, 0.68 * inch); c.restoreState()
doc = BaseDocTemplate(OUT, pagesize=letter, leftMargin=0.75 * inch, rightMargin=0.75 * inch, topMargin=0.7 * inch, bottomMargin=0.85 * inch,
                      title='White Board Problems', author='CSC 482 study materials', subject='CSC 482 final exam practice problems')
fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='f')
doc.addPageTemplates([PageTemplate(id='p', frames=[fr], onPage=deco)])
doc.build(S)
print('wrote', OUT)
