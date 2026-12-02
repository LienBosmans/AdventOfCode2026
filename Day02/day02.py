import duckdb

folder = "Day02"

# input_file = f"{folder}/example.csv"
input_file = f"{folder}/input.csv"

input = duckdb.read_csv(
    input_file, 
    header = False,
    columns = {
        "program": "varchar"
    }
)

lookup_sql = """--sql
    with rainbow as (
        select
            unlist(['r','o','y','g','b','v']) as color,
            unlist([1,2,3,4,5,6]) as position
    ),
    lookup as (
        select
            from_c.position as from_position,
            from_c.color as from_color,
            to_c.color as to_color,
            case
                when from_c.position  < to_c.position
                    then to_c.position - from_c.position
                else 6 + to_c.position - from_c.position
            end as distance
        from 
            rainbow as from_c
            inner join rainbow as to_c
                on 1=1
    )

    select * from lookup
"""
# duckdb.sql(lookup_sql).show()
lookup = duckdb.sql(lookup_sql)

sql_part1 = """--sql
    with program as (
        select
            unnest(string_split(program, '')) as color,
            unnest(generate_series(1, len(program))) as step
        from input
    ),
    add_next_color as (
        select
            step,
            ifnull(lag(color,1) over (order by step), 'r') as prev_color,
            color
        from 
            program
    ),
    distances as (
        select
            program.step,
            program.prev_color,
            program.color,
            lookup.distance
        from 
            add_next_color as program
            left join lookup
                on (
                    program.prev_color = lookup.from_color
                    and program.color = lookup.to_color
                )
    )

    select sum(distance) as answer_part1 from distances
"""
duckdb.sql(sql_part1).show()

sql_part2 = """--sql
    with program as (
        select
            unnest(string_split(program, '')) as color,
        from input   
    ),
    color_stats as (
        select 
            program.color,
            lookup.from_position as color_order,
            count(program.color) as count_color
        from 
            program
            inner join lookup
                on (
                    program.color = lookup.from_color
                    and program.color = lookup.to_color
                )
        group by program.color, lookup.from_position
    ),
    distances as (
        select 
            color,
            case
                when color = 'r' then count_color*6
                else (count_color - 1)*6
            end as distance_same_color,
            arg_max(lookup.to_color, lookup.distance) as next_color,
            case 
                when next_color = 'r' then null
                else max(lookup.distance)
            end as distance_next_color
        from 
            color_stats
            left join lookup
                on (
                    color_stats.color = lookup.from_color
                    and not lookup.to_color = color_stats.color
                    and lookup.to_color in (select color from color_stats)
                )
        group by 
            color_stats.color, color_stats.count_color
    )

    -- select * from distances
    select 
        sum(distance_same_color) + sum(distance_next_color) as answer_part2 
    from distances
"""
duckdb.sql(sql_part2).show()
