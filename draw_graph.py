import networkx as nx
import matplotlib.pyplot as plt

def draw_graph(graph, values):
    """
    graph: dict[int, list[int]]
    values: dict[int, int | float]
    """
    plt.clf()  # очищаем прошлый кадр

    G = nx.Graph()
    for u, nbrs in graph.items():
        for v in nbrs:
            G.add_edge(u, v)

    pos = nx.spring_layout(G, seed=42)

    # подписи: номер агента + значение
    labels = {
        n: f"{n}\n{values.get(n, '?')}"
        for n in G.nodes
    }

    nx.draw(
        G,
        pos,
        with_labels=False,
        node_color="lightblue",
        node_size=1600,
        edge_color="gray",
    )

    nx.draw_networkx_labels(
        G,
        pos,
        labels=labels,
        font_size=10,
        font_weight="bold"
    )

    plt.show(block=False)

def wait():
    plt.pause(10)

