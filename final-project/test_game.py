# Test Air Pictionary Game Logic

from game import GameController
from classifier import CATEGORIES

game = GameController(CATEGORIES)

game.start_round()

print("Target:", game.target)
print("Round:", game.round_number)
print("Status:", game.status)

# Simulate three correct CNN predictions
for i in range(3):

    game.update([(game.target, 0.95)])

    print(
        "Match count:", game.match_count,
        "| Status:", game.status,
        "| Score:", game.score
    )