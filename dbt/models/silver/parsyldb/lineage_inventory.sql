
{{
    config(
        materialized=('incremental' if target.name == 'prod' else 'view'),
        unique_key='row_id'
    )
}}

with cleaned as (
	 select
    row_number() over (order by received_datetime, shipped_datetime, product_code, inbound_purchase_order_number,
			outbound_sales_order_number desc) as row_num,
    `facility_id`,
    `facility_name`,
    `product_code`,
    `product_description`,
    `warehouse_customer_name`,
    `quantity`,
    case when `received_datetime` = '1900-01-01 00:00:00.000' then null else to_timestamp(`received_datetime`) end as `received_datetime`,
    `inbound_purchase_order_number`,
    case when `origin_location_code`='nan' then null else `origin_location_code` end as `origin_location_code`,
    case when `origin_location_name`='nan' then null else `origin_location_name` end as `origin_location_name`,
    case when `origin_address_line1`='nan' then null else `origin_address_line1` end as `origin_address_line1`,
    case when `origin_city`='nan' then null else `origin_city` end as `origin_city`,
    case when `origin_state`='nan' then null else `origin_state` end as `origin_state`,
    `average_temperature`,
    `front_temperature`,
    `middle_temperature`,
    `back_temperature`,
    case when `shipped_datetime` = '1900-01-01 00:00:00.000' then null else to_timestamp(`shipped_datetime`) end as `shipped_datetime`,
    `outbound_sales_order_number`,
    case when `destination_location_code`='nan' then null else `destination_location_code` end as `destination_location_code`,
    case when `destination_location_name`='nan' then null else `destination_location_name` end as `destination_location_name`,
    case when `destination_address_line1`='nan' then null else `destination_address_line1` end as `destination_address_line1`,
    case when `destination_city`='nan' then null else `destination_city` end as `destination_city`,
    case when `destination_state`='nan' then null else `destination_state` end as `destination_state`
  from
    {{ source('prod_bronze', 'lineage_inventory') }}
  where warehouse_customer_name !='nan'
),
dwell_table as (select
    row_num,
    datediff(to_date(shipped_datetime),to_date(received_datetime)) as `dwell_time`
  from cleaned
),
temp_fill as (select
    row_num,
    case when front_temperature is not null then 1 else 0 end as front_fill,
    case when middle_temperature is not null then 1 else 0 end as middle_fill,
    case when back_temperature is not null then 1 else 0 end as back_fill,
    case when front_temperature is not null then front_temperature else 0 end as front_temp,
    case when middle_temperature is not null then middle_temperature else 0 end as middle_temp,
    case when back_temperature is not null then back_temperature else 0 end as back_temp
  from cleaned),
with_temp_corrected as (
	select cleaned.row_num,
    case when average_temperature is null then (front_temp +	back_temp +	middle_temp) / (front_fill+middle_fill+back_fill)
        else average_temperature
        end as `avg_temperature`
    from cleaned
    inner join temp_fill
    on cleaned.row_num = temp_fill.row_num
),
temp_bands as (
	select row_num,
	case
		when avg_temperature < 0 then 'ultra cold'
		when avg_temperature < 32 then 'frozen'
		when avg_temperature < 41 then 'fresh'
		when avg_temperature > 41 then 'not refrigerated'
		else 'no temp'
		end as `temp_category`
	from with_temp_corrected
)

select
cleaned.`row_num`,
`facility_id`,
`facility_name`,
`product_code`,
`product_description`,
`warehouse_customer_name`,
`quantity`,
`received_datetime`,
`inbound_purchase_order_number`,
`origin_location_code`,
`origin_location_name`,
`origin_address_line1`,
`origin_city`,
`origin_state`,
with_temp_corrected.`avg_temperature`,
`shipped_datetime`,
`outbound_sales_order_number`,
`destination_location_code`,
`destination_location_name`,
`destination_address_line1`,
`destination_city`,
`destination_state`,
dwell_table.`dwell_time`,
temp_bands.`temp_category`
from cleaned
	inner join with_temp_corrected
	    on cleaned.row_num = with_temp_corrected.row_num
	inner join dwell_table
	    on cleaned.row_num = dwell_table.row_num
	inner join temp_bands
	    on cleaned.row_num = temp_bands.row_num