from flask import Flask, send_from_directory, request, jsonify
import heapq
import time
from collections import deque
import os

# Point Flask to the frontend folder for HTML
app = Flask(__name__, static_folder='../frontend', template_folder='../frontend')

# --- CORE SETTINGS & LOGIC ---
GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
NODE_LIMIT = 250000

def get_heuristic(state):
    distance = 0
    for i, val in enumerate(state):
        if val == 0: continue
        target_idx = val - 1
        r1, c1 = divmod(i, 3)
        r2, c2 = divmod(target_idx, 3)
        distance += abs(r1 - r2) + abs(c1 - c2)
        if r1 == r2:
            for k in range((r1 * 3), (r1 * 3) + 3):
                if k != i and state[k] != 0 and (state[k]-1)//3 == r1 and val > state[k]:
                    distance += 2
    return distance

def get_neighbors(state):
    s_list = list(state)
    b = s_list.index(0)
    r, c = divmod(b, 3)
    res = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            n_idx = nr * 3 + nc
            ns = s_list[:]
            ns[b], ns[n_idx] = ns[n_idx], ns[b]
            res.append(tuple(ns))
    return res

def is_solvable(state):
    inv = 0
    f = [x for x in state if x != 0]
    for i in range(len(f)):
        for j in range(i + 1, len(f)):
            if f[i] > f[j]: inv += 1
    return inv % 2 == 0

# --- SEARCH ENGINES ---
def solve_astar(start):
    t0 = time.perf_counter()
    pq, nodes, visited = [(get_heuristic(start), 0, start, [])], 0, {start: 0}
    while pq:
        _, g, curr, path = heapq.heappop(pq)
        nodes += 1
        if curr == GOAL: return path, nodes, (time.perf_counter()-t0)*1000
        if nodes >= NODE_LIMIT: break
        for n in get_neighbors(curr):
            if n not in visited or g + 1 < visited[n]:
                visited[n] = g + 1
                heapq.heappush(pq, (g + 1 + get_heuristic(n), g + 1, n, path + [n]))
    return None, nodes, 0

def solve_bfs(start):
    t0 = time.perf_counter()
    q, nodes, visited = deque([(start, [])]), 0, {start}
    while q:
        curr, path = q.popleft()
        nodes += 1
        if curr == GOAL: return path, nodes, (time.perf_counter()-t0)*1000
        if nodes >= NODE_LIMIT: break
        for n in get_neighbors(curr):
            if n not in visited:
                visited.add(n)
                q.append((n, path + [n]))
    return None, nodes, 0

def solve_dfs(start, depth_limit=40):
    t0 = time.perf_counter()
    stack, nodes, visited = [(start, [], 0)], 0, {}
    while stack:
        curr, path, depth = stack.pop()
        nodes += 1
        if curr == GOAL: return path, nodes, (time.perf_counter()-t0)*1000
        if depth < depth_limit and nodes < NODE_LIMIT:
            if curr not in visited or visited[curr] > depth:
                visited[curr] = depth
                for n in get_neighbors(curr): stack.append((n, path + [n], depth + 1))
    return None, nodes, 0

def solve_greedy(start):
    t0 = time.perf_counter()
    pq, nodes, visited = [(get_heuristic(start), start, [])], 0, {start}
    while pq:
        _, curr, path = heapq.heappop(pq)
        nodes += 1
        if curr == GOAL: return path, nodes, (time.perf_counter()-t0)*1000
        if nodes >= NODE_LIMIT: break
        for n in get_neighbors(curr):
            if n not in visited:
                visited.add(n)
                heapq.heappush(pq, (get_heuristic(n), n, path + [n]))
    return None, nodes, 0

# --- ROUTES ---
@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/solve', methods=['POST'])
def solve_single():
    data = request.json
    state, algo = tuple(data.get('state')), data.get('algo')
    if not is_solvable(state): return jsonify({"success": False, "error": "Unsolvable state"})
    if algo == 'AStar': res = solve_astar(state)
    elif algo == 'BFS': res = solve_bfs(state)
    elif algo == 'DFS': res = solve_dfs(state)
    else: res = solve_greedy(state)
    return jsonify({"success": True if res[0] else False, "path": res[0], "nodes": res[1], "time": round(res[2], 2)})

@app.route('/benchmark', methods=['POST'])
def benchmark():
    state = tuple(request.json.get('state'))
    if not is_solvable(state): return jsonify({"success": False})
    algos = [("A* (Optimal)", solve_astar), ("BFS (Blind)", solve_bfs), ("DFS (Deep)", solve_dfs), ("Greedy", solve_greedy)]
    comparison = []
    for name, func in algos:
        path, nodes, t = func(state)
        comparison.append({"name": name, "moves": len(path) if path else "LIMIT", "nodes": nodes, "time": f"{t:.1f}ms"})
    best_path, _, _ = solve_astar(state)
    return jsonify({"success": True, "results": comparison, "best_path": best_path})

if __name__ == '__main__':
    app.run(port=5001, debug=True)