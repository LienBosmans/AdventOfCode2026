import duckdb

folder = "Day07"

# input_file = f"{folder}/example.csv"
input_file = f"{folder}/input.csv"

input = duckdb.read_csv(
    input_file, 
    header = False,
    sep = '🎄', # dummy separator so everything is ingested in one column
    columns = {
        "instruction": "varchar"
    }
)

sql_parse_instructions = """--sql
    with points as (
        select 
            string_split(instruction, ' is ')[1] as point_id,
            string_split(instruction, ' is ')[2] as instruction
        from    
            input
    ),
    parse_instruction as (
        select 
            point_id,
            instruction,
            case 
                when left(instruction,2) = 'at' then 0
                when left(instruction,7) = 'between' then 2
                else 1
            end as instruction_type,
            case
                when instruction_type = 1
                    then string_split(instruction, ' from ')[2]
                when instruction_type = 2
                    then string_split(string_split(instruction, 'between ')[2], ' and ')[1]
                else null
            end as input1,
            case
                when instruction_type = 2
                    then string_split(instruction, ' and ')[2]
                else null
            end as input2,
            case 
                when instruction_type = 0
                    then string_split(string_split(instruction, 'at ')[2], ',')::int[]
                when instruction_type = 1
                    then string_split(string_split(instruction, ' from')[1], ',')::int[]
                else [null, null]
            end as xy
        from 
            points
    )

    select * from parse_instruction
"""
instructions = duckdb.sql(sql_parse_instructions)
# instructions.show()

sql_part1a = """--sql
    with recursive find_relevant_instructions (point_id, instruction_type, input1, input2, xy)
    as (
        -- base case
        select 
            point_id,
            instruction_type,
            input1,
            input2,
            xy
        from instructions
        where point_id = 'SHOVEL'
        union all 
        -- recursive step
        select 
            i.point_id,
            i.instruction_type,
            i.input1,
            i.input2,
            i.xy
        from 
            find_relevant_instructions as f
            inner join instructions as i
                on i.point_id in (f.input1, f.input2)
    )

    select * from find_relevant_instructions order by instruction_type, point_id
"""
shovel_instructions = duckdb.sql(sql_part1a)
# shovel_instructions.show()

sql_part1b = """--sql
    with recursive find_shovel (depth, point_id, instruction_type, input1, input2, position)
    as (
        -- base case
        select 
            0 as depth,
            point_id,
            instruction_type,
            input1,
            input2,
            xy as position
        from shovel_instructions
        where instruction_type = 0
        union all
        -- recursive step
        select
            f.depth + 1 as depth,
            i.point_id,
            i.instruction_type,
            i.input1,
            i.input2,
            case 
                when i.instruction_type = 0  -- should be covered in base case but included for completeness
                    then xy
                when i.instruction_type = 1
                    then [
                        f.position[1] + (select xy[1] from shovel_instructions where point_id = i.point_id), 
                        f.position[2] + (select xy[2] from shovel_instructions where point_id = i.point_id)
                    ]
                when i.instruction_type = 2
                    then [
                        ((select position[1] from recurring.find_shovel where point_id = i.input1) + (select position[1] from recurring.find_shovel where point_id = i.input2))/2.0, 
                        ((select position[2] from recurring.find_shovel where point_id = i.input1) + (select position[2] from recurring.find_shovel where point_id = i.input2))/2.0
                    ]
            end as position
        from 
            find_shovel as f
            inner join shovel_instructions as i
                on (
                    f.point_id = i.input1 and i.input2 is null
                    or (
                        f.point_id in (i.input1, i.input2)
                        and i.input1 in (select point_id from recurring.find_shovel) -- wait until both points are known
                        and i.input2 in (select point_id from recurring.find_shovel) -- wait until both points are known
                    )
                )
        -- where depth < 1000 -- safety stop
        group by all -- duplicates appear when both "between" points are discovered in the same operations
    )

    select array_to_string(position, ',') as answer_part1 from find_shovel where point_id = 'SHOVEL'
"""
duckdb.sql(sql_part1b).show()
