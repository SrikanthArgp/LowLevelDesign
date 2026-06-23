class Board:
    def __init__(self, size=100):
        self.size = size
        self.snakes = {}
        self.ladders = {}

    def add_snake(self, start, end):
        self.snakes[start] = end

    def add_ladder(self, start, end):
        self.ladders[start] = end
