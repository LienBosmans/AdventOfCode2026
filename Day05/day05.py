import duckdb

folder = "Day05"

# input_file = f"{folder}/example.csv"
input_file = f"{folder}/input.csv"

input = duckdb.read_csv(
    input_file, 
    header = False,
    columns = {
        "buttons": "varchar"
    }
)

sql_buttons = """--sql
    with buttons as (
        select 
            unnest(string_split(
                replace( replace(buttons, '[', ''), ']', ''),
                ' '
            )) as button
        from 
            input
    ),
    add_types as (
        select
            row_number() over () as button_id,
            button,
            case
                when button = 'bksp' then 'bksp'
                when button = 'oct' then 'oct'
                when contains(button, '->') then 'replace'
                when contains(button, '/') then 'divide'
                when contains(button, '*') then 'multiply'
                else 'append'
            end as operation,
            case 
                when operation in ('bksp', 'oct') then null
                when operation = 'replace' then string_split(button, '->')[1]::int
                else replace(replace(button, '/', ''), '*', '')::int
            end as value1,
            case 
                when operation = 'replace' then string_split(button, '->')[2]::int
                else null
            end as value2
        from 
            buttons
    )

    select * from add_types
"""
buttons = duckdb.sql(sql_buttons)
# buttons.show()


sql_part1 = """--sql
    with recursive press_buttons (presses, num)
    as (
        -- base case
        select
            0 as presses,
            0 as num
        union all
        -- recursive step
        select 
            p.presses + 1 as presses,
            case 
                when b.operation = 'append'
                    then concat(p.num::varchar, b.value1::varchar)::int
                when b.operation = 'multiply'
                    then p.num * b.value1
                when b.operation = 'divide'
                    then p.num // b.value1
                when b.operation = 'replace'
                    then replace(p.num::varchar, b.value1::varchar, b.value2::varchar)::int
                when b.operation = 'bksp'
                    then ifnull(try_cast(list_slice(p.num::varchar, 0, -2) as int), 0)
                when b.operation = 'oct'
                    then to_base(p.num, 8)::int
                else null
            end as num
        from 
            press_buttons as p
            inner join buttons as b on 1=1
        where 
            p.presses < 3
        group by all
    )

    select sum(distinct num) as answer_part1 from press_buttons
"""
duckdb.sql(sql_part1).show()


sql_part2 = """--sql
    with recursive press_buttons (presses, num)
    as (
        -- base case
        select
            0 as presses,
            0 as num
        union all
        -- recursive step
        select 
            p.presses + 1 as presses,
            case
                when p.num in (select t.num from recurring.press_buttons as t where t.presses < p.presses)
                    then null
                when b.operation = 'append'
                    then concat(p.num::varchar, b.value1::varchar)::int
                when b.operation = 'multiply'
                    then p.num * b.value1
                when b.operation = 'divide'
                    then p.num // b.value1
                when b.operation = 'replace'
                    then replace(p.num::varchar, b.value1::varchar, b.value2::varchar)::int
                when b.operation = 'bksp'
                    then ifnull(try_cast(list_slice(p.num::varchar, 0, -2) as int), 0)
                when b.operation = 'oct'
                    then to_base(p.num, 8)::int
                else null
            end as num
        from 
            press_buttons as p
            inner join buttons as b on 1=1
        where
            p.num is not null
            and len(p.num::varchar) < 5 -- at most 4 digits
            -- and p.presses < 1000 -- safety stop
        group by all
    )

    select
        sum(distinct num) as answer_part2 
    from
        press_buttons
    where
        len(num::varchar) < 5
"""
duckdb.sql(sql_part2).show()
