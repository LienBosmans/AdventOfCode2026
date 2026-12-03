# Advent of Code 2026
Solving Advent of Code puzzles with SQL (DuckDB - Python API). See [Advent of Code website](https://adventofcode.com/2026/) for puzzle descriptions.

## Day 01: Dusty Shed

SQL is very good at counting stuff. It's also good at sorting stuff and filtering the results. (*That is, once you figure out if you need to top or limit the results*). If you cannot solve this puzzle... you should learn some basic SQL and try again.

-   Difficulty rating:  0/5
-   Used functions:  `count`, `product`
-   Recursive SQL:  NO
-   Solution:  [day01.py](/Day01/day01.py)


## Day 02: Fulminating Farmland

This puzzle gave me the nagging feeling that I should be using modular functions... but I chose to ignore it and made a little lookup table for distances between colors instead. (*Finding the previous color is easy with some lagging after all.*) Part 2 can be solved by multiplying counts by 6 and doing some argmaxxing to jump between colors, no path finding required.

-   Difficulty rating:  1/5
-   Used functions:  `arg_max`, `count`, `generate_series`, `ifnull`, `lag`, `max`, `string_split`, `sum`, `unlist`, `unnest`
-   Recursive SQL:  NO
-   Solution:  [day02.py](/Day02/day02.py)


## Day 03: Foggy Forest

Today is about squares and where to find them. First, create a table containing the coordinates of all the trees. Then join it with itself a couple times until you have 4 corners that make a shape with 4 equal length sides (*no rectangles allowed*) and 2 equal length diagonals (*also no rhombuses allowed*). The difficulty of measuring distance depends on the part but doesn't go beyond Pythagoras level. Make sure you get rid of duplicates before you do the final count.

-   Difficulty rating:  1/5
-   Used functions:  `apply (lambda)`, `count`, `row_number`, `string_split`, `unnest`
-   Recursive SQL:  NO
-   Solution:  [day03.py](/Day03/day03.py)
