with
orig as (
    select * from {{ source('prod_bronze', 'gavi_dos_device') }}
),
niger_burundi as (
    select * from {{ source('prod_bronze', 'niger_burundi_dos_device') }}
),
burkina_cote_gavi_device as (
    select * from {{ source('prod_bronze', 'burkina_cote_gavi_device') }}
),
drc_dos as (
    select * from {{ source('prod_bronze', 'drc_dos') }}
)

select * from orig
union all
select * from niger_burundi
union all
select * from burkina_cote_gavi_device
union all
select * from drc_dos



