with
orig as (
    select * from {{ source('prod_bronze', 'gavi_dos_device') }}
),
niger_burundi as (
    select * from {{ source('prod_bronze', 'niger_burundi_dos_device') }}
)

select * from orig
union all
select * from niger_burundi

