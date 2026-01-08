## Shut the box / Canoga simulator

We have a game that came from grandparents from the north. It looks like this:

![Shut the Box Game](shut_the_box.jpg)

No one knew what the official rules are, we just knew to roll the dice and close the tiles. The internet have about infinite variations of the game with variable number of players (1-4) and tiles (1-9,10,12). 

https://www.amazon.com/canoga-game/s?k=canoga+game

To determine what is the optimal (fun/rewarding/challenging) way to play this game, I created this python script to run a set of similations to explore the desired number of:

- tiles
- attempts
- strategies


The code had been written by an AI Assistant (Anthropic Opus 4.5) with the promps and results as follows.

---
### Prompt 1
Let's write a program that fits into a single file . It will be a "Shut the box" game similator. 

Here are "Shut the box" game rules:

- you have 2 regular dice with numbers 1-6
- you have an array of numbers 1-10 , let's call them tiles
- you start the game by rolling both dice. 
- add the numbers of dice
- if the resulting number is in the array of tiles - close it (delete from array)
- if the resulting number is not in array - use any other combination of numbers that are equal in sum to the resulting number and close them
- if the resulting number cannot be closed by a single or multiple tiles - take a penalty point
- repeat rolling the dice and closing the tiles untill either all tiles are closed, or penalty points are 3


I imagine there fill be a roll_dice() function that will return a number.

I imagine there will be a an array tiles = [] with numbers 1-10.

Make number of penalties parametrizeable.
Make number of tiles parametrizeable.


### Prompt 2

Change the program so i can run play_shut_the_box in a loop of N times and at the end print the resulting summary of wins, losses and minimum turns.

### Prompt 3

After determining Valid combinations to close insert a set of strategies:
- close highest possible number
- close most numbers possible
- close 6,7,8 last
- random

---

shut_the_box.py is the code that was generated along those prompts and tested. 

### Parameters

- Number of Tiles (Parametrizable): The array of numbered tiles used in the game
- Number of Penalties (Parametrizable): The maximum number of penalty points before losing
A penalty occurs when the dice roll cannot be matched by any combination of remaining tiles
- Number of Simulations (N): How many times to run the play_shut_the_box function in a loop
Used to gather statistics on wins, losses, and minimum turns
- Quiet mode (true/false): print every dice turn. It is automatically set False for N of simulations under 3 
- compare_mode (true/false): focus of simulations of differet strategies

Strategy Selection(enum):

- Close highest possible number
- Close most numbers possible
- Close 6,7,8 last - Save tiles 6, 7, 8 for later (these are the most common dice sums)
- Random - Randomly select from valid combinations

### Results

compare_mode = False

Single run
```
==================================================
Welcome to Shut the Box!
Tiles: 1-10, Max Penalties: 4
Strategy: highest_number
==================================================

--- Turn 1 ---
Current tiles: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
Penalties: 0/4
Rolled: 1 + 1 = 2
Valid combinations to close: [[2]]
Closing tiles: [2] (strategy: highest_number)

--- Turn 2 ---
Current tiles: [1, 3, 4, 5, 6, 7, 8, 9, 10]
Penalties: 0/4
Rolled: 3 + 5 = 8
Valid combinations to close: [[8], [1, 7], [3, 5], [1, 3, 4]]
Closing tiles: [8] (strategy: highest_number)

--- Turn 3 ---
Current tiles: [1, 3, 4, 5, 6, 7, 9, 10]
Penalties: 0/4
Rolled: 4 + 6 = 10
Valid combinations to close: [[10], [1, 9], [3, 7], [4, 6], [1, 3, 6], [1, 4, 5]]
Closing tiles: [10] (strategy: highest_number)

--- Turn 4 ---
Current tiles: [1, 3, 4, 5, 6, 7, 9]
Penalties: 0/4
Rolled: 2 + 4 = 6
Valid combinations to close: [[6], [1, 5]]
Closing tiles: [6] (strategy: highest_number)

--- Turn 5 ---
Current tiles: [1, 3, 4, 5, 7, 9]
Penalties: 0/4
Rolled: 5 + 2 = 7
Valid combinations to close: [[7], [3, 4]]
Closing tiles: [7] (strategy: highest_number)

--- Turn 6 ---
Current tiles: [1, 3, 4, 5, 9]
Penalties: 0/4
Rolled: 4 + 1 = 5
Valid combinations to close: [[5], [1, 4]]
Closing tiles: [5] (strategy: highest_number)

--- Turn 7 ---
Current tiles: [1, 3, 4, 9]
Penalties: 0/4
Rolled: 6 + 2 = 8
Valid combinations to close: [[1, 3, 4]]
Closing tiles: [1, 3, 4] (strategy: highest_number)

--- Turn 8 ---
Current tiles: [9]
Penalties: 0/4
Rolled: 5 + 3 = 8
No valid combination for 8. Penalty!

--- Turn 9 ---
Current tiles: [9]
Penalties: 1/4
Rolled: 3 + 3 = 6
No valid combination for 6. Penalty!

--- Turn 10 ---
Current tiles: [9]
Penalties: 2/4
Rolled: 6 + 6 = 12
No valid combination for 12. Penalty!

--- Turn 11 ---
Current tiles: [9]
Penalties: 3/4
Rolled: 6 + 5 = 11
No valid combination for 11. Penalty!

==================================================
GAME OVER!
You reached 4 penalties.
Remaining tiles: [9]
Score (sum of remaining tiles): 9
==================================================
```

N runs to explore variety of tiles and penalties

```
Strategy: highest_number
Total games: 10000

  Number of tiles: 12
  Max penalties: 0
  Wins: 0
  Losses: 10000
  Win rate: 0.00%

  Number of tiles: 12
  Max penalties: 3
  Wins: 183
  Losses: 9817
  Win rate: 1.83%

  Number of tiles: 10
  Max penalties: 3
  Wins: 1422
  Losses: 8578
  Win rate: 14.22%

  Number of tiles: 10
  Max penalties: 4
  Wins: 1954
  Losses: 8046
  Win rate: 19.54%
```

compare_mode = True

```
Comparing strategies with 1000 games each...

Running 1000 games with strategy: highest_number...
Running 1000 games with strategy: most_tiles...
Running 1000 games with strategy: save_678...
Running 1000 games with strategy: random...

============================================================
STRATEGY COMPARISON
============================================================
Strategy             Wins     Win Rate     Min Turns
------------------------------------------------------------
highest_number       190      19.00%       6
most_tiles           80       8.00%       7
save_678             68       6.80%       7
random               90       9.00%       6
============================================================
```

### Conclusion

After all this fun, we can see that playing the game with 2 dice and 12 tiles is nearly impossible to complete. This makes sence provided the probablity of rolling a 12 is 2.7% and 11 - 5.6%. Even after 10 attempts, the probablity of rolling 12 and 11 is miserable.

However, playing the game with 10 tiles and max penalties around 3-4, yields 14-20% win rate respectively. This is about the good reward rate for playing a quick game over a miltiple attempts. Especially, if kids are trying to get a win :)

A strategy of closing the highest number first seems to be dominant with 20% success rate compared to 4-5% for other strategies. Also makes sense, since lowest numbers provide better flexibility in the end game.