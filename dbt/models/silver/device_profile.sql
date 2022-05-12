/*trying out materialized as incremental because the device_temp_time table is 
changing all the time, so seems like best strategy. 

added year month to the base CTE in this model (right before i join with
the product profile table to add profile types)

but--need to have a unique key to partition on, and the base table (understandably)
has a ton of duplicates in it. 

it's not inconceivable that a device be used for one container and then on one profile 
and then get switched to a new one...but would that happen more than once a month? 

my thought is it's unlikely, so what if i selected all distinct rows from the base
CTE here because year month would be the one changing most often, then we would
capture any device profiles that are changing from month to month. 

then the unique key on that table would be a combo of device id, container id, profile id, and year month
thus allowing the incremental strategy to work? 
*/
{{
    config(
        materialized='incremental',
        partition_by=['year_month'],
        unique_key='id'
    )
}}
with base as (
select
    dt.device_id,
    dt.year_month,
    dt.date_time::date as `date`,
    lower(substr(conv(dt.profile_id::string, 10, 16) from 9 for 8)) profile_id
from
    {{ref('device_temp_time')}} dt
{%- if is_incremental() %}
where
    date_time >= (select max(`date`) - interval '5' day from {{ this }}) 
    and year_month >= date_format((select max(`date`) - interval '5' day from {{ this }}), 'yyyyMM')
{%- endif %} 
group by
    dt.date_time,
    dt.year_month,
    dt.device_id,
    dt.profile_id
)
select 
b.*,
p.profile_type,
dc.container_id,
xxhash64(b.device_id, b.`date`, b.profile_id, dc.container_id) as id
from base b
join {{ref('device_container')}} dc on dc.device_id = b.device_id
join {{ref('product_profile')}} p on b.profile_id = p.profile_id --removing left joins--if the product profile is null, it's not helpful. 



/* does this make use of the incremental strategy correctly? */

