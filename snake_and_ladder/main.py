from game import Game
from player import Player

def main():
    num_players = int(input("Enter the number of players: "))
    players = []
    for i in range(num_players):
        name = input(f"Enter name for player {i+1}: ")
        players.append(Player(name))

    game = Game(players)
    game.setup_board()
    game.play()

if __name__ == "__main__":
    main()
