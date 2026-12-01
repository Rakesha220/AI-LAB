# Alpha-Beta Pruning Algorithm

# Count leaf nodes in a tree
def count_leaves(node):

    if not isinstance(node, list):
        return 1

    count = 0

    for child in node:
        count += count_leaves(child)

    return count


# Alpha-Beta Pruning
def alpha_beta(node, alpha, beta, maximizing, stats):

    # If node is a leaf
    if not isinstance(node, list):

        stats["visited"] += 1
        return node

    # Maximizing player
    if maximizing:

        value = float('-inf')

        for i, child in enumerate(node):

            value = max(
                value,
                alpha_beta(child, alpha, beta, False, stats)
            )

            alpha = max(alpha, value)

            # Pruning condition
            if alpha >= beta:

                skipped = sum(
                    count_leaves(x) for x in node[i+1:]
                )

                stats["pruned"] += skipped

                print("Alpha-Beta Pruning:", skipped,
                      "leaf node(s) skipped")

                break

        return value

    # Minimizing player
    else:

        value = float('inf')

        for i, child in enumerate(node):

            value = min(
                value,
                alpha_beta(child, alpha, beta, True, stats)
            )

            beta = min(beta, value)

            # Pruning condition
            if alpha >= beta:

                skipped = sum(
                    count_leaves(x) for x in node[i+1:]
                )

                stats["pruned"] += skipped

                print("Alpha-Beta Pruning:", skipped,
                      "leaf node(s) skipped")

                break

        return value


# Five Test Cases
test_cases = [

    # Test Case 1
    {
        "tree": [[3, 5], [6, 9]],
        "player": True
    },

    # Test Case 2
    {
        "tree": [[3, 5, 6], [1, 2, 9], [7, 4, 8]],
        "player": True
    },

    # Test Case 3
    {
        "tree": [[8, 7], [5, 6], [3, 9, 10]],
        "player": False
    },

    # Test Case 4
    {
        "tree": [
            [[3, 5], [6, 9]],
            [[1, 2], [0, -1]],
            [[7, 4], [8, 6]]
        ],
        "player": True
    },

    # Test Case 5
    {
        "tree": [
            [[12, 8], [5, 7]],
            [[4, 6], [9, 10]],
            [[11, 3], [2, 1]]
        ],
        "player": False
    }

]


# Execute all test cases

for i, test in enumerate(test_cases, 1):

    print("\n====================================")
    print("TEST CASE", i)
    print("====================================")

    print("\nEnter Game Tree:", test["tree"])

    if test["player"]:
        print("Player: MAXIMIZING")
    else:
        print("Player: MINIMIZING")

    stats = {
        "visited": 0,
        "pruned": 0
    }

    print("\nAlpha-Beta Pruning Process:\n")

    result = alpha_beta(
        test["tree"],
        float('-inf'),
        float('inf'),
        test["player"],
        stats
    )

    print("\nOptimal Minimax Value:", result)

    print("Visited Leaf Nodes:", stats["visited"])

    print("Pruned Leaf Nodes:", stats["pruned"])

    print("\n====================================")