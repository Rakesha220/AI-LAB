import heapq


# Goal State
goal = (1, 2, 3,
        4, 5, 6,
        7, 8, 0)


# Manhattan Distance Heuristic
def heuristic(state):

    distance = 0

    for i in range(9):

        if state[i] != 0:

            current_row = i // 3
            current_col = i % 3

            goal_pos = state[i] - 1

            goal_row = goal_pos // 3
            goal_col = goal_pos % 3

            distance += abs(current_row - goal_row)
            distance += abs(current_col - goal_col)

    return distance


# Check whether puzzle is solvable
def is_solvable(state):

    arr = [x for x in state if x != 0]

    inversions = 0

    for i in range(len(arr)):

        for j in range(i + 1, len(arr)):

            if arr[i] > arr[j]:
                inversions += 1

    return inversions % 2 == 0


# Generate neighboring states
def get_neighbors(state):

    neighbors = []

    zero = state.index(0)

    row = zero // 3
    col = zero % 3

    moves = [
        (-1, 0, "UP"),
        (1, 0, "DOWN"),
        (0, -1, "LEFT"),
        (0, 1, "RIGHT")
    ]

    for dr, dc, move in moves:

        new_row = row + dr
        new_col = col + dc

        if 0 <= new_row < 3 and 0 <= new_col < 3:

            new_pos = new_row * 3 + new_col

            new_state = list(state)

            new_state[zero], new_state[new_pos] = (
                new_state[new_pos],
                new_state[zero]
            )

            neighbors.append((tuple(new_state), move))

    return neighbors


# Display Puzzle
def display(state):

    for i in range(0, 9, 3):

        print(*state[i:i+3])


# A* Search Algorithm
def solve_puzzle(start):

    if not is_solvable(start):

        print("\nPuzzle is NOT SOLVABLE!")
        return

    # Priority Queue
    pq = []

    heapq.heappush(
        pq,
        (heuristic(start), 0, start)
    )

    visited = set()

    parent = {}

    g_cost = {start: 0}

    visited_count = 0

    while pq:

        f, g, current = heapq.heappop(pq)

        if current in visited:
            continue

        visited.add(current)
        visited_count += 1

        # Goal Check
        if current == goal:

            path = []

            while current != start:

                previous, move = parent[current]

                path.append((current, move))

                current = previous

            path.reverse()

            print("\nSolution Found!")

            print("\nInitial State:")
            display(start)

            for step, (state, move) in enumerate(path, 1):

                print("\nStep", step, "- Blank moves", move)
                display(state)

            print("\nTotal Moves:", len(path))

            print("Visited States:", visited_count)

            return

        # Explore Neighbors
        for neighbor, move in get_neighbors(current):

            new_g = g + 1

            if new_g < g_cost.get(neighbor, float('inf')):

                g_cost[neighbor] = new_g

                parent[neighbor] = (current, move)

                h = heuristic(neighbor)

                new_f = new_g + h

                heapq.heappush(
                    pq,
                    (new_f, new_g, neighbor)
                )

    print("\nNo Solution Found!")


# Five Test Cases

test_cases = [

    # Test Case 1
    (1, 2, 3,
     4, 0, 6,
     7, 5, 8),

    # Test Case 2
    (1, 2, 3,
     4, 5, 6,
     0, 7, 8),

    # Test Case 3
    (1, 2, 3,
     5, 0, 6,
     4, 7, 8),

    # Test Case 4
    (1, 2, 3,
     4, 5, 6,
     7, 8, 0),

    # Test Case 5
    (1, 2, 3,
     4, 5, 6,
     8, 7, 0)

]


# Execute All Test Cases

for i, puzzle in enumerate(test_cases, 1):

    print("\n================================")
    print("TEST CASE", i)
    print("================================")

    print("\nEnter Initial Puzzle:")

    display(puzzle)

    print("\nGoal State:")

    display(goal)

    print("\nApplying A* Search Algorithm...")

    solve_puzzle(puzzle)

    print("\n================================")