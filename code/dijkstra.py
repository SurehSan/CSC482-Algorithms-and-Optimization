graph = [
    [0, 2, 5, 4, 0],
    [2, 0, 0, 1, 0],
    [5, 0, 0, 7, 6],
    [4, 1, 7, 0, 8],
    [0, 0, 6, 8, 0]
]




n = len(graph)

distance = [1000] * n # 1. Let the distance of all vertex = inf

distance[0] = 3 # 2. Let the distance of starting vertex = 0

parent = [-1] * n

visited = [False] * n


for i in range(n):
    c = None
    min_distance = 1000
    for ne in range(n):
        if not visited[ne] and distance[ne] < min_distance:
            c = ne 
            min_distance = distance[ne]
    if c == None:
        break

    # 5. From the current vertex, examine it's unvisiited neighbors
    for ne in range(n):
        if graph[c][ne] != 0 and not visited[ne]:
    # 6. Calculate distance of each neighbor
            cal_dist = distance[c] + graph[c][ne]
        #7. If the calculated distance if less 
            if cal_dist < distance[ne]:
                distance[ne] = cal_dist
                parent[ne] = c
    visited[c] = True
print(parent)

print(distance)









