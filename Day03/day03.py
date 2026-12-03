import duckdb

folder = "Day03"

# input_file = f"{folder}/example.csv"
input_file = f"{folder}/input.csv"

raw_input = duckdb.read_csv(
    input_file,
    header = False,
    columns = {
        "map_row": "VARCHAR"
    }
)

sql_input = """--sql
    with map_rows as (
        select 
            row_number() over () as row_index,
            string_split(map_row, '') as map_row_list
        from
            raw_input
    ),
    map_cols as (
        select 
            row_index,
            apply(map_row_list, lambda x, i: [x,i::varchar]) as map_row_list_with_col_info
        from
            map_rows
    ),
    map as (
        select 
            row_index,
            unnest(map_row_list_with_col_info)[2]::integer as col_index,
            unnest(map_row_list_with_col_info)[1] as grid_value,
            case when grid_value = '#' then 1 else 0 end as is_tree
        from 
            map_cols
    )

    select * from map
"""
input = duckdb.sql(sql_input)
# input.show()

sql_part1 = """--sql
    with trees as (
        select 
            row_number() over () as tree_id,
            row_index,
            col_index
        from 
            input
        where
            is_tree = 1
    ),
    squares as (
        select
            (tl.tree_id, tl.row_index, tl.col_index) as top_left,
            (tr.tree_id, tr.row_index, tr.col_index) as top_right,
            (bl.tree_id, bl.row_index, bl.col_index) as bottom_left,
            (br.tree_id, br.row_index, br.col_index) as bottom_right
        from 
            trees as tl
            inner join trees as tr
                on (
                    tl.row_index = tr.row_index
                    and tl.col_index < tr.col_index
                )
            inner join trees as bl
                on (
                    tl.col_index = bl.col_index
                    and tl.row_index > bl.row_index
                    and (tr.col_index - tl.col_index) = (tl.row_index - bl.row_index) -- square
                )
            inner join trees as br
                on (
                    tr.col_index = br.col_index
                    and bl.row_index = br.row_index
                )
    )

    select count(*) as answer_part1 from squares
"""
duckdb.sql(sql_part1).show()

sql_part2 = """--sql
    with trees as (
        select 
            row_number() over () as tree_id,
            row_index,
            col_index
        from 
            input
        where
            is_tree = 1
    ),
    tree_pairs as (
        select
            l.row_index as l_row,
            l.col_index as l_col,
            r.row_index as r_row,
            r.col_index as r_col,
            (r_row - l_row)**2 + (r_col - l_col)**2 as d_sq
        from 
            trees as l
            inner join trees as r
                on (
                    l.col_index < r.col_index
                    and l.row_index <= r.row_index
                )
    ),
    tree_squares as (
        select
            (t.l_row, t.l_col) as tl,
            (t.r_row, t.r_col) as tr,
            (b.l_row, b.l_col) as bl,
            (b.r_row, b.r_col) as br,
            t.d_sq as t_dsq,
            b.d_sq as b_dsq,
            (t.l_row - b.l_row)**2 + (t.l_col - b.l_col)**2 as l_dsq,
            (t.r_row - b.r_row)**2 + (t.r_col - b.r_col)**2 as r_dsq
        from 
            tree_pairs as t
            inner join tree_pairs as b
                on (
                    t.d_sq = b.d_sq
                    and (t.l_row - b.l_row)**2 + (t.l_col - b.l_col)**2 = t.d_sq -- l_dsq
                    and (t.r_row - b.r_row)**2 + (t.r_col - b.r_col)**2 = t.d_sq -- r_dsq
                    and list_unique([(t.l_row, t.l_col), (t.r_row, t.r_col), (b.l_row, b.l_col), (b.r_row, b.r_col)]) = 4 -- 4 different points
                    and (t.l_row - b.r_row)**2 + (t.l_col - b.r_col)**2 = (t.r_row - b.l_row)**2 + (t.r_col - b.l_col)**2 -- no diamonds
                )
    ),
    remove_duplicates as (
        select 
            list_sort([tl, tr, bl, br]) as trees,
            t_dsq as square_size
        from 
            tree_squares
        group by all
    )

    select count(*) as answer_part2 from remove_duplicates
"""
duckdb.sql(sql_part2).show()

