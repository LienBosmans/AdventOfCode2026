import duckdb

folder = "Day06"

# input_file = f"{folder}/example.csv"
input_file = f"{folder}/input.csv"

input = duckdb.read_csv(
    input_file, 
    header = False,
    sep = '🎄', # dummy separator so everything is ingested in one column
    columns = {
        "schema": "varchar"
    }
)

sql_edges = """--sql
    with connections as (
        select 
            string_split(schema, '-')[1]::int as from_light,
            string_split(string_split(schema, '-')[2], ',')::int[] as to_lights
        from 
            input
    ),
    edges as (
        select
            from_light,
            unnest(to_lights) as to_light
        from 
            connections
    )

    select * from edges
"""
edges = duckdb.sql(sql_edges)
# edges.show()

sql_nodes = """--sql
    with nodes as (
        select from_light as light from edges
        union select to_light as light from edges
    ),
    add_stats as (
        select 
            nodes.light as light,
            list_filter(
                list_distinct(flatten(list([edges.from_light, edges.to_light]))), 
                lambda x : x != nodes.light
            ) as neighbors,
            list_count(neighbors) as neighbor_count
        from 
            nodes
            inner join edges
                on nodes.light in (edges.from_light, edges.to_light)
        group by 
            nodes.light
    )

    select * from add_stats
"""
nodes = duckdb.sql(sql_nodes)
# nodes.show()

sql_part1 = """--sql
    with recursive move_in (depth, light)
    as (
        -- base case
        select 0 as depth, light
        from nodes
        where neighbor_count < 4 -- corners and edges
        union all
        -- recursive step
        select 
            move_in.depth + 1 as depth,
            case 
                when move_in.light = edges.to_light
                    then edges.from_light
                else edges.to_light
            end as light
        from 
            move_in
            inner join edges 
                on (
                    move_in.light in (edges.from_light, edges.to_light)
                    and (
                        edges.from_light not in (select light from recurring.move_in)
                        or edges.to_light not in (select light from recurring.move_in)
                    )
                )
        -- where depth < 100 -- safety stop
        group by all
    )

    select light as answer_part1 from move_in order by depth desc limit 1
"""
duckdb.sql(sql_part1).show()

sql_edge_info = """--sql
    with all_directional_edges as (
        select from_light, to_light from edges
        union all select to_light, from_light from edges
    ),
    edge_info as (
        select 
            e.from_light, 
            fn.neighbors as from_neighbors,
            fn.neighbor_count as from_neighbor_count,
            e.to_light,
            tn.neighbors as to_neightbors,
            tn.neighbor_count as to_neighbor_count
        from 
            all_directional_edges as e
            left join nodes as fn
                on e.from_light = fn.light
            left join nodes as tn
                on e.to_light = tn.light
    )

    select * from edge_info
"""
edges2 = duckdb.sql(sql_edge_info)
# edges2.show()


sql_part2a = """--sql
    with recursive assign_coordinates_to_edge (light, position, direction)
    as (
        -- base case, start in a random corner
        ( 
            select 
                light,
                [1,1] as position,
                0 as direction
            from nodes
            where neighbor_count = 2
            order by light
            limit 1           
        )
        union all 
        -- recursive step
        select 
            max(edges.to_light) as light, -- start in a random direction
            case
                when n.direction = 0 then [n.position[1], n.position[2] + 1]
                when n.direction = 1 then [n.position[1] + 1, n.position[2]]
                when n.direction = 2 then [n.position[1], n.position[2] - 1]
                when n.direction = 3 then [n.position[1] - 1, n.position[2]]
                else [null, null]
            end as position,
            case 
                when arg_max(edges.to_neighbor_count, edges.to_light) = 2
                    then n.direction + 1
                else n.direction
            end as direction
        from 
            assign_coordinates_to_edge as n
            inner join edges2 as edges
                on (
                    n.light = edges.from_light
                    and edges.to_light not in (select light from recurring.assign_coordinates_to_edge)
                    and edges.to_neighbor_count < 4
                )
        where 
            n.direction = 0 -- top row is sufficient
        group by 
            n.direction, n.position
    )

    select * from assign_coordinates_to_edge
"""
top_row_coordinates = duckdb.sql(sql_part2a)
# top_row_coordinates.show()

sql_part2b = """--sql
    with recursive assign_coordinates_to_rest (light, position)
    as (
        -- base case
        select 
            light, 
            position
        from 
            top_row_coordinates
        union all
        -- recursive step
        select 
            edges.to_light as light,
            [n.position[1] + 1, n.position[2]] as position
        from 
            assign_coordinates_to_rest as n
            inner join edges2 as edges
                on (
                    n.light = edges.from_light
                    and edges.to_light not in (select light from recurring.assign_coordinates_to_rest)
                )
    )

    select * from assign_coordinates_to_rest order by position
"""
light_coordinates = duckdb.sql(sql_part2b)
# light_coordinates.show()

sql_temp = """--sql
    with problem_statement as (
        select
            light,
            position as position_0,
            [ position[2], position[1] ] as position_0_flip,
            [ position[1], (-1)*position[2] ] as position_90,
            [ position[2], (-1)*position[1] ] as position_90_flip,
            [ (-1)*position[1], position[2] ] as position_180,
            [ (-1)*position[2], position[1] ] as position_180_flip,
            [ (-1)*position[1], (-1)*position[2] ] as position_270,
            [ (-1)*position[2], (-1)*position[1] ] as position_270_flip,
            case
                when light = 1 then [47,30] -- [11,20] / [47,30]
                when light = 2 then [29,59] -- [10,22] / [29,59]
                when light = 3 then [56,35] -- [12,20] / [56,35]
                else [null, null]
            end as new_position
        from
            light_coordinates
        where
            light in (1,2,3)
    ),
    try_different_orientations as (
        select 
            light,
            new_position,
            position_0,
            [ new_position[1] - position_0[1],   new_position[2] - position_0[2]   ] as translation_0,
            position_90,
            [ new_position[1] - position_90[1],  new_position[2] - position_90[2]  ] as translation_90,
            position_180,
            [ new_position[1] - position_180[1], new_position[2] - position_180[2] ] as translation_180,
            position_270,
            [ new_position[1] - position_270[1], new_position[2] - position_270[2] ] as translation_270,
            position_0_flip,
            [ new_position[1] - position_0_flip[1],   new_position[2] - position_0_flip[2]   ] as translation_0_flip,
            position_90_flip,
            [ new_position[1] - position_90_flip[1],  new_position[2] - position_90_flip[2]  ] as translation_90_flip,
            position_180_flip,
            [ new_position[1] - position_180_flip[1], new_position[2] - position_180_flip[2] ] as translation_180_flip,
            position_270_flip,
            [ new_position[1] - position_270_flip[1], new_position[2] - position_270_flip[2] ] as translation_270_flip
        from 
            problem_statement
    ),
    pick_correct_orientation as (
        select 
            case 
                when list_unique(list(translation_0)) = 1 then '0'
                when list_unique(list(translation_90)) = 1 then '90'
                when list_unique(list(translation_180)) = 1 then '180'
                when list_unique(list(translation_270)) = 1 then '270'
                when list_unique(list(translation_0_flip)) = 1 then '0_flip'
                when list_unique(list(translation_90_flip)) = 1 then '90_flip'
                when list_unique(list(translation_180_flip)) = 1 then '180_flip'
                when list_unique(list(translation_270_flip)) = 1 then '270_flip'
                else null
            end as orientation,
            case 
                when list_unique(list(translation_0)) = 1 then flatten(list_distinct(list(translation_0)))
                when list_unique(list(translation_90)) = 1 then flatten(list_distinct(list(translation_90)))
                when list_unique(list(translation_180)) = 1 then flatten(list_distinct(list(translation_180)))
                when list_unique(list(translation_270)) = 1 then flatten(list_distinct(list(translation_270)))
                when list_unique(list(translation_0_flip)) = 1 then flatten(list_distinct(list(translation_0_flip)))
                when list_unique(list(translation_90_flip)) = 1 then flatten(list_distinct(list(translation_90_flip)))
                when list_unique(list(translation_180_flip)) = 1 then flatten(list_distinct(list(translation_180_flip)))
                when list_unique(list(translation_270_flip)) = 1 then flatten(list_distinct(list(translation_270_flip)))
                else null
            end as translation
        from 
            try_different_orientations
    ),
    move_point as (
        select 
            case 
                when o.orientation = '0'   then [ l.position[1] + o.translation[1], (-1)*l.position[2] + o.translation[2] ]
                when o.orientation = '90'  then [ l.position[1] + o.translation[1], (-1)*l.position[2] + o.translation[2] ]
                when o.orientation = '180' then [ (-1)*l.position[1] + o.translation[1], l.position[2] + o.translation[2] ]
                when o.orientation = '270' then [ (-1)*l.position[1] + o.translation[1], (-1)*l.position[2] + o.translation[2] ]
                when o.orientation = '0_flip'   then [ l.position[2] + o.translation[1], (-1)*l.position[1] + o.translation[2] ]
                when o.orientation = '90_flip'  then [ l.position[2] + o.translation[1], (-1)*l.position[1] + o.translation[2] ]
                when o.orientation = '180_flip' then [ (-1)*l.position[2] + o.translation[1], l.position[1] + o.translation[2] ]
                when o.orientation = '270_flip' then [ (-1)*l.position[2] + o.translation[1], (-1)*l.position[1] + o.translation[2] ]
                else null
            end as answer_part2
        from 
            pick_correct_orientation as o
            inner join light_coordinates as l
                on l.light = 2026 -- 7 / 2026 
    )

    select array_to_string(answer_part2, ',') as answer_part2 from move_point
"""
duckdb.sql(sql_temp).show()
