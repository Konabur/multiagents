import random


def random_connected_graph(n: int, extra_edges: int = 2) -> dict[int, list[int]]:
    """
    Генерирует случайный связный неориентированный граф.
    n — число вершин
    extra_edges — сколько дополнительных рёбер добавить
    """
    graph = {i: [] for i in range(n)}

    for v in range(1, n):
        u = random.randrange(0, v)
        graph[u].append(v)
        graph[v].append(u)

    possible_edges = [
        (i, j)
        for i in range(n)
        for j in range(i + 1, n)
        if j not in graph[i]
    ]
    random.shuffle(possible_edges)

    for i in range(min(extra_edges, len(possible_edges))):
        u, v = possible_edges[i]
        graph[u].append(v)
        graph[v].append(u)

    return graph
