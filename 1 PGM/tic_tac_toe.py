board = [" "," "," ",
         " "," "," ",
         " "," "," "]

wins = [
    [0,1,2],
    [3,4,5],
    [6,7,8],

    [0,3,6],
    [1,4,7],
    [2,5,8],

    [0,4,8],
    [2,4,6]

]

def display_board():
    print()
    print(board[0] + "|" + board[1] + "|" + board[2])
    print("-----")
    print(board[3] + "|" + board[4] + "|" + board[5])
    print("-----")
    print(board[6] + "|" + board[7] + "|" + board[8])
    print()

def check_win():
    for win in wins:
        a = win[0]
        b = win[1]
        c = win[2]

        if board[a] == board[b] == board[c] and board[a] != " ":
          return board[a]
    
    return None

def full():
    for i in range (9):
        if board[i] == " ":
            return False
    return True

def minimax(is_maximizing):
    winner = check_win()
    if winner == "O":
        return 1
    elif winner == "X":
        return -1
    elif full():
        return 0

    if is_maximizing:
        best_score = -100
        for i in range(9):
            if board[i] == " ":
                board[i] = "O"
                score = minimax(False)
                board[i] = " "
                if score > best_score:
                    best_score = score
        return best_score

    else:
        best_score = 100
        for i in range(9):
            if board[i] == " ":
                board[i] = "X"
                score = minimax(True)
                board[i] = " "
                if score < best_score:
                    best_score = score
        return best_score

def best_move():
    best_score = -100
    move = 0
    for i in range(9):
        if board[i] == " ":
            board[i] = "O"
            score = minimax(False)
            board[i] = " "
            if score > best_score:
                best_score = score
                move = i
    board[move] = "O"

print("Welcome to Tic Tac Toe!")    
print("You are X and the computer is O.")   
while True:
    display_board()
    if check_win() == "X":
        print("You win!")
        break
    elif check_win() == "O":
        print("Computer wins!")
        break
    elif full():
        print("It's a tie!")
        break

    move = int(input("Enter your move (1-9): ")) - 1
    if board[move] != " ":
        print("Invalid move. Try again.")
        continue
    board[move] = "X"
    best_move()

