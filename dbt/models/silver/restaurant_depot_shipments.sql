with rd as (select
    *   
from
    {{ ref('shipment') }}
where
    company_name like '%Restaurant Depot%'),

--make all shipment names lowercase, and remove any spaces from names to get them all standardized, then look for matches. 
no_space as (
select 
    *,
    replace(name, " ", "") name_no_space
from rd),
--make all names lowercase to account for capitalization differences
lower_name as (
select
    *,
    lower(name_no_space) lower_name
from
    no_space),
--replace dashes with no space.
no_dash as (
select
    *,
    replace(lower_name, "-", "") no_dash
from
    lower_name),
--remove marten prefix from some longer names
no_marten as (
select
    * except(lower_name, name_no_space, no_dash),
    case
        when no_dash like '%marten%' and no_dash not like '%trek%' then right(no_dash, 13)
    else no_dash
    end name_cleaned
from
    no_dash),
--remove extraneous parenthesis & other special chars from names
special_chars as (
select
    * except(name_cleaned),
    case 
        when name_cleaned like '%)' then replace(name_cleaned, ')', '')
        when name_cleaned like '%(%' then replace(name_cleaned, '(', '')
        when name_cleaned like '(trailer%' then replace(name_cleaned, '(trailer', 'trailer')
        when name_cleaned like '%marten712/457pd(%' then replace(name_cleaned,'marten712/457pd(','')
        when name_cleaned like '%d(%' then replace(name_cleaned, 'd(', '')
        when name_cleaned like '%/%' then replace(name_cleaned, '/','')
        when name_cleaned like '%/marten%' then replace(name_cleaned, '/marten', '')
        when name_cleaned like '%7trailer%' then replace(name_cleaned, '7trailer', 'trailer')
        when name_cleaned like '%12trailer%' then replace(name_cleaned, '12trailer', 'trailer')
        when name_cleaned like '%12457trl%' then replace(name_cleaned, '12457trl','trailer')
        when name_cleaned like '%marten712/457%' then replace(name_cleaned, 'marten712/457', '')
        when name_cleaned like '%/marten%' then replace(name_cleaned, 'pd(', '')
    else name_cleaned
    end name_cleaned
from no_marten)
select * from special_chars
