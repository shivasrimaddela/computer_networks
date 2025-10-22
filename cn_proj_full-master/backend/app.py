from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

graph = None
next_hop = None
n = 0
links = []

def init_graph(num_routers):
    global graph, next_hop, n, links
    n = num_routers
    graph = np.full((n, n), float('inf'))
    next_hop = np.full((n, n), -1)
    links = []
    for i in range(n):
        graph[i][i] = 0
        next_hop[i][i] = i
    return graph, next_hop

def get_init():
    global graph, next_hop
    pass_results = []

    def convert_value(value):
        if value in [float('inf'), np.inf]:
            return "∞"
        return int(value)

    def convert_hop(value):
        return int(value) if value != -1 else "N/A"

    pass_results.append({
        "pass_num": 0,
        "routing_table": [[convert_value(value) for value in row] for row in graph],
        "next_hop": [[convert_hop(value) for value in row] for row in next_hop]
    })

    return pass_results

def add_link(u, v, dist):
    global graph, next_hop, links
    graph[u][v] = dist
    graph[v][u] = dist
    next_hop[u][v] = v
    next_hop[v][u] = u
    links.append((u, v, dist))

def distance_vector_routing():
    global graph, next_hop
    routing_table = graph.copy()
    pass_num = 1
    pass_results = []

    while True:
        updated = False
        new_table = routing_table.copy()

        for i in range(n):
            for j in range(n):
                if i != j:
                    for k in range(n):
                        if routing_table[i][j] > routing_table[i][k] + routing_table[k][j]:
                            new_table[i][j] = routing_table[i][k] + routing_table[k][j]
                            next_hop[i][j] = next_hop[i][k] if next_hop[i][k] != -1 else j
                            updated = True

        def convert_value(value):
            if value in [float('inf'), np.inf]:
                return "∞"
            return int(value)
        def convert_hop(value):
            return int(value) if value != -1 else "N/A"

        pass_results.append({
            "pass_num": pass_num,
            "routing_table": [[convert_value(value) for value in row] for row in new_table],
            "next_hop": [[convert_hop(value) for value in row] for row in next_hop]
        })

        if not updated:
            break

        routing_table = new_table
        pass_num += 1

    return pass_results

@app.route('/init', methods=['POST'])
def init():
    data = request.json
    num_routers = data.get('num_routers')
    if not isinstance(num_routers, int) or num_routers <= 0:
        return jsonify({"error": "Invalid number of routers provided"}), 400
    init_graph(num_routers)
    return jsonify({"message": f"Graph initialized with {num_routers} routers"}), 200

@app.route('/add_link', methods=['POST'])
def add_link_route():
    if graph is None or next_hop is None or n == 0:
        return jsonify({"error": "Graph not initialized"}), 400
    data = request.json
    links_in = data.get('links', [])
    if not isinstance(links_in, list) or any(
        not isinstance(link, dict) or 
        'u' not in link or 'v' not in link or 'distance' not in link for link in links_in):
        return jsonify({"error": "Invalid links data"}), 400
    for link in links_in:
        u, v, distance = link['u'], link['v'], link['distance']
        if not (isinstance(u, int) and isinstance(v, int) and isinstance(distance, int)):
            return jsonify({"error": "Link values must be integers"}), 400
        if not (0 <= u < n and 0 <= v < n and distance > 0):
            return jsonify({"error": "Invalid link parameters"}), 400
        add_link(u, v, distance)
    return jsonify({"message": f"{len(links_in)} links added successfully"}), 200

@app.route('/get_routing_table', methods=['GET'])
def get_routing_table():
    if graph is None or next_hop is None or n == 0:
        return jsonify({"error": "Graph not initialized"}), 400
    pass_results = distance_vector_routing()
    return jsonify({"pass_results": pass_results}), 200

@app.route('/initial_routing_table', methods=['GET'])
def initial_routing_table():
    if graph is None or next_hop is None or n == 0:
        return jsonify({"error": "Graph not initialized"}), 400
    res = get_init()
    return jsonify({"initial_table": res}), 200

if __name__ == '__main__':
    app.run(debug=True)
