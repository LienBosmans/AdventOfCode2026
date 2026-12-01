import duckdb

folder = "Day01"

# input_file = f"{folder}/example.csv"
input_file = f"{folder}/input.csv"

input = duckdb.read_csv(
    input_file, 
    header = False,
    columns = {
        "id": "integer"
    }
)

sql_part1 = """--sql
    with top_three_id as (
        select 
            id,
            count(id) as count_id
        from 
            input
        group by id
        order by count_id desc
        limit 3
    )

    select product(id)::bigint as answer_part1 from top_three_id
"""

duckdb.sql(sql_part1).show()

sql_part1 = """--sql
    with bottom_three_id as (
        select 
            id,
            count(id) as count_id
        from 
            input
        group by id
        order by count_id asc
        limit 3
    )

    select product(id)::bigint as answer_part2 from bottom_three_id
"""

duckdb.sql(sql_part1).show()
