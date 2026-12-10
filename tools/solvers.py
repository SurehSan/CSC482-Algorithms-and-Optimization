"""Solvers used to verify every computed answer in the game and the whiteboard PDF."""
import heapq, itertools, math
from functools import lru_cache

def qs_partition(A, low, high, log=None):
    """Course scheme: pivot = A[low]; i from low+1 moves right while A[i] <= pivot;
    j from high moves left while A[j] > pivot; swap if i<j; else swap A[low],A[j]."""
    pivot = A[low]; i = low + 1; j = high
    while True:
        while i <= high and A[i] <= pivot: i += 1
        while A[j] > pivot: j -= 1
        if i < j:
            A[i], A[j] = A[j], A[i]
            if log is not None: log.append(('swap', i, j, A[:]))
        else:
            A[low], A[j] = A[j], A[low]
            if log is not None: log.append(('pivot', i, j, A[:]))
            return j

def quicksort(A, low, high, calls):
    if low < high:
        log = []
        p = qs_partition(A, low, high, log)
        calls.append((low, high, A[low:high+1][:], p, A[:]))
        quicksort(A, low, p - 1, calls)
        quicksort(A, p + 1, high, calls)

def bubble(A):
    A = A[:]; n = len(A); passes = []; comps = swaps = 0
    for k in range(n - 1):
        sw = False
        for i in range(n - 1 - k):
            comps += 1
            if A[i] > A[i+1]:
                A[i], A[i+1] = A[i+1], A[i]; swaps += 1; sw = True
        passes.append(A[:])
        if not sw: break
    return passes, comps, swaps

def merge_count(L, R):
    i = j = c = 0; out = []
    while i < len(L) and j < len(R):
        c += 1
        if L[i] <= R[j]: out.append(L[i]); i += 1
        else: out.append(R[j]); j += 1
    out += L[i:] + R[j:]
    return out, c

def mergesort(A, log, depth=0):
    if len(A) <= 1: return A
    m = len(A) // 2
    L = mergesort(A[:m], log, depth+1); R = mergesort(A[m:], log, depth+1)
    out, c = merge_count(L, R)
    log.append((depth, L, R, out, c))
    return out

def binsearch(A, key):
    low, high = 0, len(A) - 1; trace = []
    while low <= high:
        mid = low + (high - low) // 2
        trace.append((low, high, mid, A[mid]))
        if A[mid] == key: return mid, trace
        if key < A[mid]: high = mid - 1
        else: low = mid + 1
    trace.append((low, high, None, None))
    return -1, trace

def linprobe(keys, m):
    T = [None] * m; probes = {}
    for k in keys:
        h = k % m; p = 0
        while T[(h + p) % m] is not None: p += 1
        T[(h + p) % m] = k; probes[k] = p
    return T, probes

def frac_knap(items, cap):
    items = sorted(items, key=lambda t: -t[1] / t[2])
    total = 0; taken = []
    for name, p, w in items:
        if cap <= 0: break
        f = min(1, cap / w); total += f * p; cap -= f * w; taken.append((name, f))
    return total, taken

def knap01(p, w, C):
    n = len(p); V = [[0] * (C + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for c in range(C + 1):
            V[i][c] = V[i-1][c]
            if w[i-1] <= c: V[i][c] = max(V[i][c], p[i-1] + V[i-1][c - w[i-1]])
    c = C; take = []
    for i in range(n, 0, -1):
        if V[i][c] != V[i-1][c]: take.append(i); c -= w[i-1]
    return V, sorted(take)

def jobseq(jobs):
    jobs = sorted(jobs, key=lambda j: -j[1])
    D = min(len(jobs), max(j[2] for j in jobs)); slot = [None] * (D + 1); rej = []
    for name, p, d in jobs:
        for s in range(min(d, D), 0, -1):
            if slot[s] is None: slot[s] = name; break
        else: rej.append(name)
    prof = sum(p for name, p, d in jobs if name in slot)
    return slot[1:], rej, prof

def optmerge(sizes):
    h = list(sizes); heapq.heapify(h); cost = 0; seq = []
    while len(h) > 1:
        a = heapq.heappop(h); b = heapq.heappop(h); cost += a + b; seq.append(a + b); heapq.heappush(h, a + b)
    return cost, seq

def huffman_lengths(freq):
    cnt = itertools.count()
    h = [(f, next(cnt), {s: 0}) for s, f in freq.items()]; heapq.heapify(h)
    while len(h) > 1:
        f1, _, a = heapq.heappop(h); f2, _, b = heapq.heappop(h)
        m = {s: d + 1 for s, d in {**a, **b}.items()}
        heapq.heappush(h, (f1 + f2, next(cnt), m))
    L = h[0][2]
    return L, sum(freq[s] * L[s] for s in freq)

def kruskal(V, E):
    par = {v: v for v in V}
    def f(x):
        while par[x] != x: x = par[x]
        return x
    acc, rej = [], []
    for u, v, w in sorted(E, key=lambda e: e[2]):
        a, b = f(u), f(v)
        if a == b: rej.append((u, v, w))
        else: par[a] = b; acc.append((u, v, w))
    return acc, rej, sum(e[2] for e in acc)

def prim(V, E, s):
    adj = {v: [] for v in V}
    for u, v, w in E: adj[u].append((w, v)); adj[v].append((w, u))
    inT = {s}; order = []; tot = 0
    while len(inT) < len(V):
        best = min(((w, u, v) for u in inT for w, v in adj[u] if v not in inT))
        w, u, v = best; inT.add(v); order.append((u, v, w)); tot += w
    return order, tot

def dijkstra(V, E, s, directed=False):
    adj = {v: [] for v in V}
    for u, v, w in E:
        adj[u].append((v, w))
        if not directed: adj[v].append((u, w))
    dist = {v: math.inf for v in V}; par = {v: None for v in V}; dist[s] = 0
    done = []; rows = []
    while len(done) < len(V):
        u = min((v for v in V if v not in done), key=lambda v: (dist[v], v))
        done.append(u)
        for v, w in adj[u]:
            if v not in done and dist[u] + w < dist[v]: dist[v] = dist[u] + w; par[v] = u
        rows.append((u, dict(dist)))
    return done, dist, par, rows

def path(par, t):
    p = []
    while t is not None: p.append(t); t = par[t]
    return p[::-1]

def bellman(V, E, s):
    dist = {v: math.inf for v in V}; dist[s] = 0; par = {v: None for v in V}; passes = []
    for k in range(len(V) - 1):
        ch = False
        for u, v, w in E:
            if dist[u] + w < dist[v]: dist[v] = dist[u] + w; par[v] = u; ch = True
        passes.append(dict(dist))
        if not ch: break
    neg = any(dist[u] + w < dist[v] for u, v, w in E)
    return dist, par, passes, neg

def lcs(A, B):
    m, n = len(A), len(B); dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            dp[i][j] = 1 + dp[i-1][j-1] if A[i-1] == B[j-1] else max(dp[i-1][j], dp[i][j-1])
    i, j = m, n; r = []
    while i > 0 and j > 0:
        if A[i-1] == B[j-1]: r.append(A[i-1]); i -= 1; j -= 1
        elif dp[i-1][j] >= dp[i][j-1]: i -= 1
        else: j -= 1
    return dp, ''.join(reversed(r))

def tsp_all(C):
    n = len(C); res = []
    for perm in itertools.permutations(range(1, n)):
        t = (0,) + perm + (0,); res.append((t, sum(C[t[k]][t[k+1]] for k in range(n))))
    return res

def heldkarp(C):
    n = len(C)
    @lru_cache(None)
    def g(i, S):
        if not S: return C[i][0]
        return min(C[i][k] + g(k, S - frozenset([k])) for k in S)
    return g

def coin(coins, A):
    dp = [0] + [math.inf] * A; last = [None] * (A + 1)
    for a in range(1, A + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]: dp[a] = dp[a - c] + 1; last[a] = c
    r = []; a = A
    while a > 0: r.append(last[a]); a -= last[a]
    return dp, r

def greedy_coin(coins, A):
    r = []
    for c in sorted(coins, reverse=True):
        while A >= c: r.append(c); A -= c
    return r

def fib_calls(n):
    cnt = [0]
    def f(k):
        cnt[0] += 1
        return k if k <= 1 else f(k-1) + f(k-2)
    f(n); naive = cnt[0]
    cnt = [0]; memo = {}
    def g(k):
        cnt[0] += 1
        if k in memo: return memo[k]
        r = k if k <= 1 else g(k-1) + g(k-2)
        memo[k] = r; return r
    g(n)
    return naive, cnt[0]

def sec(t): print('\n=== ' + t)

if __name__ == '__main__':
    sec('GAME quicksort partitions')
    for arr in ([10,16,8,12,15,6,3,9,5], [12,4,18,7,3,15,9,20,6], [7,2,9,4,11,1,8], [5,3,8,1,9,2]):
        A = arr[:]; log = []; p = qs_partition(A, 0, len(A)-1, log); print(arr, '->', A, 'p=', p, log)
    sec('GAME bubble'); print(bubble([5,1,4,2,8])); print(bubble([4,3,2,1]))
    sec('GAME probe m7'); print(linprobe([10,17,24,5], 7))
    sec('GAME frac'); print(frac_knap([('A',30,5),('B',40,10),('C',24,3),('D',10,4)], 12))
    print(frac_knap([(i+1,p,w) for i,(p,w) in enumerate(zip([10,5,15,7,6,18,3],[2,3,5,7,1,4,1]))], 15))
    sec('GAME MST new'); V='ABCDE'; E=[('A','B',4),('A','C',1),('B','C',2),('B','D',5),('C','D',8),('C','E',10),('D','E',3)]
    print(kruskal(V,E)); print(prim(V,E,'A'))
    Vl=list(range(1,8)); El=[(1,2,28),(1,6,10),(2,3,16),(2,7,14),(3,4,12),(4,5,22),(4,7,18),(5,6,25),(5,7,24)]
    print(kruskal(Vl,El)); print(prim(Vl,El,1))
    sec('GAME dijkstra lecture'); V='ABCDE'; E=[('A','B',6),('A','D',1),('D','B',2),('D','E',1),('B','E',2),('B','C',5),('E','C',5)]
    d=dijkstra(V,E,'A'); print(d[0], d[1], path(d[2],'C'))
    sec('GAME new dijkstra'); V='SABCD'; E=[('S','A',7),('S','B',2),('B','A',3),('A','C',1),('B','C',8),('C','D',2),('B','D',9)]
    d=dijkstra(V,E,'S',True); print(d[0], d[1], path(d[2],'D'))
    sec('GAME bellman'); V='SABCD'; E=[('S','A',4),('S','B',5),('A','C',2),('B','A',-3),('C','D',3)]
    print(bellman(V,E,'S'))
    sec('GAME LCS'); print(lcs('ABCBDAB','BDCABA')[1], lcs('ABCBDAB','BDCABA')[0][-1][-1]); print(lcs('stone','longest')[1]); print(lcs('ABCD','ACBD')[1])
    print(lcs('DATA','TAGA')[1], lcs('DATA','TAGA')[0][-1][-1])
    sec('GAME TSP'); C=[[0,10,15,20],[5,0,9,10],[6,13,0,12],[8,8,9,0]]; print(tsp_all(C))
    g=heldkarp(C); print(g(1,frozenset({2,3})), g(3,frozenset({1,2})), g(0,frozenset({1,2,3})))
    sec('GAME coins'); print(coin([1,3,4],6), coin([1,4,6],8), greedy_coin([1,4,6],8)); print(coin([1,5,6,9],11), greedy_coin([1,5,6,9],11))
    sec('GAME huff'); print(huffman_lengths({'A':3,'B':5,'C':6,'D':4,'E':2})); print(huffman_lengths({'A':7,'B':3,'C':2,'D':6,'E':2}))
    print(huffman_lengths({'P':1,'Q':2,'R':4,'S':8}))
    sec('GAME optmerge'); print(optmerge([20,30,10,5,30]), optmerge([8,12,4,6,10]), optmerge([4,7,9,2]))
    sec('GAME jobs'); print(jobseq([('J1',20,2),('J2',15,2),('J3',10,1),('J4',5,3),('J5',1,3)]))
    print(jobseq([('A',50,2),('B',40,1),('C',30,2),('D',25,3),('E',15,3)]))
    print(jobseq([('P',100,2),('Q',19,1),('R',27,2),('S',25,1),('T',15,3)]))
    sec('GAME fib'); print(fib_calls(5), fib_calls(6))
    sec('GAME binsearch'); A=[3,6,8,12,14,17,25,29,31,36,42,47,53,55,62]
    print(binsearch(A,42)); print(binsearch(A,30)); print(binsearch(A,62))
    sec('GAME knap lecture'); V,t=knap01([1,2,5,6],[2,3,4,5],8); print(V[-1], t)

    print('\n\n############ WHITEBOARD ############')
    sec('A1'); n=16; c=0; i=1
    while i<n:
        j=0
        while j<n: c+=1; j+=2
        i*=2
    print('A1b count n=16:', c)
    sec('B2');
    @lru_cache(None)
    def T(n): return 1 if n==1 else 2*T(n//2)+n
    print('T(16)=',T(16))
    def T2(n): return 1 if n==0 else T2(n-1)+2*n
    print('T2(5)=',T2(5), 5*6+1)
    sec('C1'); A=[4,9,13,18,22,27,31,36,40,45,51,58,63,70,77,85]; print(binsearch(A,58)); print(binsearch(A,20))
    sec('C2'); T,pr=linprobe([22,1,13,11,24,33,18,42,31],11); print(T,pr)
    ch={}
    for k in [22,1,13,11,24,33,18,42,31]: ch.setdefault(k%11,[]).append(k)
    print(sorted(ch.items()))
    sec('C3'); print(bubble([29,10,14,37,13]))
    sec('C4'); log=[]; print(mergesort([38,27,43,3,9,82,10,15],log)); [print(x) for x in log]; print('total', sum(x[4] for x in log))
    sec('C5'); A=[13,19,9,5,12,8,7,4,21,2,6,11]; calls=[]; quicksort(A,0,len(A)-1,calls); [print(c) for c in calls]; print(A)
    A=[13,19,9,5,12,8,7,4,21,2,6,11]; log=[]; print(qs_partition(A,0,11,log)); [print(x) for x in log]
    sec('D1'); items=[(i+1,p,w) for i,(p,w) in enumerate(zip([12,10,8,11,14,7],[4,6,5,7,3,1]))]; print(frac_knap(items,18))
    print('ratios',[ (n, round(p/w,3)) for n,p,w in items])
    V,t=knap01([12,10,8,11,14,7],[4,6,5,7,3,1],18); print('01 opt', V[-1][-1], t)
    # 0/1 greedy by ratio
    cap=18; tot=0; tk=[]
    for n_,p,w in sorted(items,key=lambda x:-x[1]/x[2]):
        if w<=cap: cap-=w; tot+=p; tk.append(n_)
    print('01 greedy ratio', tot, tk)
    sec('D1b'); V,t=knap01([40,42,25,12],[4,7,5,3],10); print(V[-1][-1],t)
    cap=10;tot=0;tk=[]
    for n_,p,w in sorted([(1,40,4),(2,42,7),(3,25,5),(4,12,3)],key=lambda x:-x[1]/x[2]):
        if w<=cap: cap-=w; tot+=p; tk.append(n_)
    print('greedy',tot,tk)
    sec('D2'); print(jobseq([('J1',35,3),('J2',30,4),('J3',25,4),('J4',20,2),('J5',15,3),('J6',12,1),('J7',5,2)]))
    print(jobseq([('J1',60,2),('J2',100,1),('J3',20,3),('J4',40,2),('J5',20,1),('J6',80,4),('J7',30,3)]))
    sec('D3'); print(optmerge([15,3,8,12,5,20]))
    s=[15,3,8,12,5,20]; acc=s[0]; cost=0
    for x in s[1:]: acc+=x; cost+=acc
    print('left-to-right', cost)
    sec('D4'); print(huffman_lengths({'a':45,'b':13,'c':12,'d':16,'e':9,'f':5})); print(optmerge([45,13,12,16,9,5]))
    sec('D5'); print(coin([1,5,6,9],11), greedy_coin([1,5,6,9],11))
    sec('E2/E3'); V='ABCDEFG'; E=[('A','B',7),('A','D',5),('B','C',8),('B','D',9),('B','E',7),('C','E',5),('D','E',15),('D','F',6),('E','F',8),('E','G',9),('F','G',11)]
    print(prim(V,E,'A')); print(kruskal(V,E))
    sec('E4'); V='SABCDT'; E=[('S','A',4),('S','B',2),('B','A',1),('A','C',5),('B','C',8),('B','D',10),('C','D',2),('C','T',6),('D','T',2)]
    d=dijkstra(V,E,'S',True); print(d[0]); print(d[1]); [print(r) for r in d[3]]; print({v:path(d[2],v) for v in V})
    sec('E5'); V='SABCD'; E=[('A','C',3),('B','A',-2),('S','A',6),('S','B',4),('C','D',2),('B','D',5),('A','D',4)]
    r=bellman(V,E,'S'); print(r);
    E2=E+[('D','B',-6)]; r2=bellman(V,E2,'S'); print(r2)
    # cycle weight B->A->C->D->B
    print('cycle B->A->C->D->B weight', -2+3+2-6)
    # full V-1 passes for E2 for table
    dist={v:math.inf for v in V}; dist['S']=0
    for k in range(5):
        for u,v,w in E2:
            if dist[u]+w<dist[v]: dist[v]=dist[u]+w
        print('pass',k+1,dict(dist))
    sec('F1'); V,t=knap01([1,4,5,7],[1,3,4,5],7); [print(r) for r in V]; print(t)
    sec('F2'); print(coin([1,5,6,9],11))
    sec('F3'); dp,s=lcs('AGGTAB','GXTXAYB'); [print(r) for r in dp]; print(s)
    sec('F4'); C=[[0,12,10,19],[12,0,3,7],[10,3,0,6],[19,7,6,0]]; C=[[0,4,1,9],[3,0,6,11],[4,1,0,2],[6,5,8,0]]
    for t,c in tsp_all(C): print([x+1 for x in t],c)
    g=heldkarp(C)
    for i in [1,2,3]: print('g',i+1,'{}',g(i,frozenset()))
    for i in [1,2,3]:
        for k in [1,2,3]:
            if k!=i: print('g',i+1,{k+1},g(i,frozenset({k})))
    for i in [1,2,3]:
        S=frozenset({1,2,3})-{i}; print('g',i+1,{x+1 for x in S},g(i,S))
    print('answer', g(0,frozenset({1,2,3})))
    sec('F5'); print(fib_calls(6))
    sec('G2')
    cl=[[('x1',1),('x2',0),('x3',1)],[('x1',0),('x2',1),('x3',1)],[('x1',1),('x2',1),('x3',0)]]
    edges=0
    for a in range(3):
        for b in range(a+1,3):
            for la in cl[a]:
                for lb in cl[b]:
                    if not (la[0]==lb[0] and la[1]!=lb[1]): edges+=1
    print('edges',edges)
