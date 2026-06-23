from board import Board
from dice import Dice
from player import Player

class Game:
    def __init__(self, players):
        self.board = Board()
        self.dice = Dice()
        self.players = players
        self.winner = None

    def setup_board(self):
        # Add some snakes
        self.board.add_snake(16, 6)
        self.board.add_snake(47, 26)
        self.board.add_snake(49, 11)
        self.board.add_snake(56, 53)
        self.board.add_snake(62, 19)
        self.board.add_snake(64, 60)
        self.board.add_snake(87, 24)
        self.board.add_snake(93, 73)
        self.board.add_snake(95, 75)
        self.board.add_snake(98, 78)

        # Add some ladders
        self.board.add_ladder(1, 38)
        self.board.add_ladder(4, 14)
        self.board.add_ladder(9, 31)
        self.board.add_ladder(21, 42)
        self.board.add_ladder(28, 84)
        self.board.add_ladder(36, 44)
        self.board.add_ladder(51, 67)
        self.board.add_ladder(71, 91)
        self.board.add_ladder(80, 100)

    def play(self):
        while not self.winner:
            for player in self.players:
                roll = self.dice.roll()
                print(f"{player.name} rolled a {roll}")

                player.move(roll)

                if player.position > self.board.size:
                    player.position -= roll # Can't move if roll is too high
                    print(f"{player.name} needs to land exactly on {self.board.size} to win.")
                    continue

                print(f"{player.name} is now at position {player.position}")

                # Check for snakes
                if player.position in self.board.snakes:
                    new_position = self.board.snakes[player.position]
                    print(f"Oh no! {player.name} landed on a snake at {player.position} and moved to {new_position}")
                    player.position = new_position

                # Check for ladders
                if player.position in self.board.ladders:
                    new_position = self.board.ladders[player.position]
                    print(f"Yay! {player.name} found a ladder at {player.position} and climbed to {new_position}")
                    player.position = new_position

                if player.position == self.board.size:
                    self.winner = player
                    print(f"Congratulations {player.name}! You won!")
                    break
