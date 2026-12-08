import duckdb

folder = "Day04"

# input_file = f"{folder}/example.csv"
input_file = f"{folder}/input.csv"

input = duckdb.read_csv(
    input_file, 
    header = False,
    columns = {
        "barcode": "varchar"
    }
)

sql_part1 = """--sql
    with recursive find_instructions (depth, barcode, distinct_colors, cost)
    as ( -- base case
        select 
            1 as depth,
            barcode,
            [list_unique( list_filter( string_split(barcode, ''), lambda x : x != '?'))] as distinct_colors,
            null::int as cost
        from 
            input
        union all
        -- recursive step
        select
            t.depth + 1 as depth,
            t.barcode,
            apply( 
                generate_series(0,t.depth,1), 
                lambda y : list_unique( list_filter( string_split(t.barcode, ''), lambda x, i : i%(t.depth + 1) = y and x != '?'))
            ) as distinct_colors,
            case 
                when list_max(distinct_colors) < 2 then t.depth
                else null
            end as cost
        from 
            find_instructions as t
        where 
            t.cost is null
            and t.depth <= (select max(len(barcode)) from input)
    )

    select sum(cost) as anwer_part1 from find_instructions where cost is not null
"""
duckdb.sql(sql_part1).show()


sql_positions_by_color = """--sql
    with barcode_table as (
        select
            row_number() over () as position,
            color
        from 
            (select unnest(string_split(string_agg(barcode, ''), '')) as color from input)
    ),
    positions_by_color as (
        select 
            color,
            list(position) as positions
        from 
            barcode_table as b
        where 
            color != '?'
        group by 
            color
    )

    select * from positions_by_color
"""
positions_by_color = duckdb.sql(sql_positions_by_color)
# positions_by_color.show()

sql_part2 = """--sql
    with recursive find_instruction (depth, should_be_unique, is_answer)
    as (
        -- base case
        select 
            1 as depth,
            flatten(list(
                list_distinct(apply(p.positions, lambda x : x % 1))
            ))  as should_be_unique,
            false as prev_is_answer
        from 
            positions_by_color as p
        union all 
        -- recursive step
        select 
            max(r.depth) + 1 as depth,
            flatten(list(
                list_distinct(apply(p.positions, lambda x : x % (r.depth + 1) )) -- all positions in instruction of length "depth+1" that should be certain color
            )) as should_be_unique,  -- same position in instruction cannot be two different colors
            len(r.should_be_unique) = list_unique(r.should_be_unique) as prev_is_answer
        from 
            positions_by_color as p
            inner join find_instruction as r on 1=1
        where 
            not prev_is_answer
            -- and r.depth < 100 -- safety stop
        group by all
    )

    select max(depth) as answer_part2 from find_instruction
"""
duckdb.sql(sql_part2).show()
