# Advent of Code 2026
Solving Advent of Code puzzles with SQL (DuckDB - Python API). See [Advent of Code website](https://adventofcode.com/2026/) for puzzle descriptions.

## Day 01: Dusty Shed

SQL is very good at counting stuff. It's also good at sorting stuff and filtering the results. (*That is, once you figure out if you need to top or limit.*). If you cannot solve this puzzle... you should learn some basic SQL and try again.

-   Difficulty rating:  0/5
-   Functions used:  `count`, `product`
-   Joins used: -
-   Recursive CTEs:  0
-   Solution:  [day01.py](/Day01/day01.py)


## Day 02: Fulminating Farmland

This puzzle gave me the nagging feeling that I should be using modular functions... but I chose to ignore it and made a little lookup table for distances between colors instead. (*Finding the previous color is easy with some lagging after all.*) Part 2 can be solved by multiplying counts by 6 and doing some argmaxxing to jump between colors, no path finding required.

-   Difficulty rating:  1/5
-   Functions used:  `arg_max`, `count`, `generate_series`, `ifnull`, `lag`, `max`, `string_split`, `sum`, `unnest`
-   Joins used: `inner`
-   Recursive CTEs:  0
-   Solution:  [day02.py](/Day02/day02.py)


## Day 03: Foggy Forest

Day 3 is all about squares and where to find them. First, create a table containing the coordinates of all the trees. Then join it with itself a couple times until you have 4 corners that make a shape with 4 equal length sides (*no rectangles allowed*) and 2 equal length diagonals (*also no rhombuses allowed*). The difficulty of measuring distance depends on the part but doesn't go beyond Pythagoras level. Make sure you get rid of duplicates before you do the final count.

-   Difficulty rating:  1/5
-   Functions used:  `apply (lambda)`, `count`, `row_number`, `string_split`, `unnest`
-   Joins used: `inner`
-   Recursive CTEs:  0
-   Solution:  [day03.py](/Day03/day03.py)


## Day 04: Perilous Pier

If you don't succeed at first (*I started with a lookup table*), then try, try, try (*, try, try, try, try, try, try*) again until you get recursion right.

Part 1 is solved by cutting the barcodes into individual color stripes and assigning each stripe to an increasing number of "modulo groups", like dealing cards to a growing group of players. If any player has more than one color in their hand (*wildcards don't count as color, obviously*), an extra player joins the game and the cards are dealt again. This works fine because the barcodes have at most 8 stripes. So, you need at most 8 rounds of recursion before each player/instruction figures out their assigned color.

Part 2 doesn't have short barcodes. Part 2 has one gigantic barcode and it turns out the game does not scale to that many players. New card game! This time there are at most 6 players, one for each color. A player's hand consists of all the positions in the barcode that match their color. Every round a new modulo is applied to their hand. Modulo 1 turns all cards into zeros, module 2 turns them into zeros and ones, ... The game is over when no two players/colors have the same card/position in their hand. (*You could build the printer instructions from those positions but, as a mathematician, I'm content knowing a problem can be solved without seeing an actual solution.*)

-   Difficulty rating:  3/5
-   Functions used:  `apply (lambda)`, `flatten`, `generate_series`, `len`, `list`, `list_distinct`, `list_filter (lambda)`, `list_max`, `list_unique`, `max`, `row_number`, `string_agg`, `string_split`, `sum`, `unnest`
-   Joins used: `inner`
-   Recursive CTEs:  2
-   Solution:  [day04.py](/Day04/day04.py)


## Day 05: Rhythmic Factory

The ingredients on the 5th day are string manipulation and basic math, with a recipe straightforward enough to avoid any puzzled feelings. To avoid infinite loops and memory issues in part 2, just make sure that you don't reprocess numbers already discovered in an earlier recursion. (*Very easy once you discover [how to access the union table](https://duckdb.org/docs/2.0/sql/query_syntax/with#accessing-the-union-table-with-recurring) in the DuckDB documentation.*)

-   Difficulty rating:  2/5
-   Functions used:  `contains`, `len`, `list_slice`, `replace`, `row_number`, `string_split`, `sum`, `to_base`, `try_cast`, `unnest`
-   Joins used: `inner`
-   Recursive CTEs:  2
-   Solution:  [day05.py](/Day05/day05.py)

## Day 06: Obscured Airfield

The first part of day 6 is easy enough. Start by creating an overview of all the lights and their direct neighbors. Filter that list down to the lights living on the outskirts, only having 2 or 3 neighbors. Now move from the outskirts to the center of the grid, one recursion step at a time. The last light you hit is positioned right in the middle.

For the second part I decided to just assign each light a coordinate in a random grid and then figure out how to rotate and translate that grid later. Use a recursive CTE to assign coordinates to the "top" row of lights: start in a random (*but deterministicly random*) corner, go to a random (*again, deterministicly random*) neighbor of that corner and keep moving to the next edgy neighbor until you hit a corner. Then, use another recursive CTE to assign coordinates to the rest of the lights: start in the top row and keep moving to neighbors you didn't visit yet (*so down*). Awesome, you have a grid! Now take an hour to realize that you can flip a square, resulting in 8 possible orientations not just 4. Try for each option if lights 1-2-3 can be moved to their desired location with a simple translation. Pick the orientation for which that works out. Flip and rotate light 2026 in the same way and apply the translation. You done!

-   Difficulty rating:  2/5
-   Functions used:  `arg_max`, `flatten`, `list`, `list_distinct`, `list_filter (lambda)`, `list_unique`, `max`, `string_split`, `unnest`
-   Joins used:  `inner`, `left`
-   Recursive CTEs:  3
-   Solution:  [day06.py](/Day06/day06.py)

## Day 07: Obscured Airfield

Part 1 is easy. Part 2 solution is postponed until further notice.

-   Difficulty rating:  5/5
-   Functions used (so far):  `array_to_string`, `left`, `string_split`
-   Joins used (so far):  `inner`
-   Recursive CTEs (so far):  2
-   Solution (part 1):  [day07.py](/Day07/day0.py)
