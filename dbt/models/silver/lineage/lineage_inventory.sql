-- condense duplicated rows. This is very rare.
with deduplicated as (select
    `facility_id`,
    `facility_name`,
    `product_code`,
    `product_description`,
    `warehouse_customer_name`,
    `quantity` * count(*) as `quantity`, -- equivalent of summing over shipments with the same quantity
    `received_datetime`,
    `inbound_purchase_order_number`,
    `origin_location_code`,
    `origin_location_name`,
    `origin_address_line1`,
    `origin_city`,
    `origin_state`,
    avg(`average_temperature`) as `average_temperature`,
    avg(`front_temperature`) as `front_temperature`,
    avg(`middle_temperature`) as `middle_temperature`,
    avg(`back_temperature`) as `back_temperature`,
    `shipped_datetime`,
    `outbound_sales_order_number`,
    `destination_location_code`,
    `destination_location_name`,
    `destination_address_line1`,
    `destination_city`,
    `destination_state`
    from {{ source('prod_bronze', 'lineage_inventory') }}
    group by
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
        `shipped_datetime`,
        `outbound_sales_order_number`,
        `destination_location_code`,
        `destination_location_name`,
        `destination_address_line1`,
        `destination_city`,
        `destination_state`
),
-- add unique id and fix filler values
 cleaned as (
   select
     {{ dbt_utils.surrogate_key([ 'facility_id',
            'facility_name',
            'product_code',
            'product_description',
            'warehouse_customer_name',
            'quantity',
            'received_datetime',
            'inbound_purchase_order_number',
            'origin_location_code',
            'origin_location_name',
            'origin_address_line1',
            'origin_city',
            'origin_state',
            'shipped_datetime',
            'outbound_sales_order_number',
            'destination_location_code',
            'destination_location_name',
            'destination_address_line1',
            'destination_city',
            'destination_state']) }} as `id`,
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
    case when `destination_state`='nan' then null else `destination_state` end as `destination_state`,
    datediff(to_date(shipped_datetime),to_date(received_datetime)) as `dwell_time`,
    case when lower(`destination_location_name`) like "%dump%"
		or lower(`destination_location_code`) like "%dump%"
		or lower(`outbound_sales_order_number`) like "%dump%"
		or lower(`destination_address_line1`) like "%dump%"
		then true
		else false
		end as `dumped`,
	case when lower(`destination_location_name`) like "%return%"
		or lower(`destination_location_code`) like "%return%"
		or lower(`outbound_sales_order_number`) like "%return%"
		or lower(`destination_address_line1`) like "%return%"
		then true
		else false
		end as `returned`
  from
    deduplicated
  where warehouse_customer_name !='nan'
),
-- prep rows for calculating averages across columns
temp_fill as (select
      `id`,
      case when front_temperature is not null then 1 else 0 end as front_fill,
      case when middle_temperature is not null then 1 else 0 end as middle_fill,
      case when back_temperature is not null then 1 else 0 end as back_fill,
      case when average_temperature is not null then 1 else 0 end as avg_fill,
      coalesce(front_temperature,0) as front_temp,
      coalesce(middle_temperature,0) as middle_temp,
      coalesce(back_temperature,0) as back_temp,
      coalesce(average_temperature,0) as avg_temp
      from cleaned
),
-- calculate averages
temp_averages as (select
    `id`,
    try_divide((front_temp +	back_temp +	middle_temp), (front_fill+middle_fill+back_fill)) as `front_middle_back`,
    try_divide((front_temp +	back_temp +	avg_temp), (front_fill+middle_fill+avg_fill)) as `front_back_avg`,
    try_divide((front_temp +	avg_temp +	middle_temp), (front_fill+avg_fill+back_fill)) as `front_middle_avg`,
    try_divide((avg_temp +	back_temp +	middle_temp), (avg_fill+middle_fill+back_fill)) as `avg_middle_back`
  from temp_fill
),
-- remove excessively high averages. Set excesses to 0 to prep for calculating the final average. Update fill counts.
-- Removing outliers would be better but I think this will be ok because we are only removing some and then reporting a final average.
temp_corrected as (select
  cleaned.*,
  case when abs(average_temperature) > 3*abs(front_middle_back)
        or abs(average_temperature)>200
    then 0
    else avg_temp end as avg_temp,
  case when abs(average_temperature) > 3*abs(front_middle_back)
      or abs(average_temperature)>200
    then 0
    else avg_fill end as avg_fill,
  case when abs(middle_temperature) > 3*abs(front_back_avg)
      or abs(middle_temperature)>200
    then 0
    else middle_temp end as middle_temp,
  case when abs(middle_temperature) > 3*abs(front_back_avg)
      or abs(middle_temperature)>200
    then 0
    else middle_fill end as middle_fill,
  case when abs(back_temperature) > 3*abs(front_middle_avg)
      or abs(back_temperature)>200
    then 0
    else back_temp end as back_temp,
  case when abs(back_temperature) > 3*abs(front_middle_avg)
      or abs(back_temperature)>200
    then 0
    else back_fill end as back_fill,
  case when abs(front_temperature) > 3*abs(avg_middle_back)
      or abs(front_temperature)>200
    then 0
    else front_temp end as front_temp,
  case when abs(front_temperature) > 3*abs(avg_middle_back)
      or abs(front_temperature)>200
    then 0
    else front_fill end as front_fill
  from temp_averages
  inner join temp_fill
    on temp_averages.id=temp_fill.id
  inner join cleaned
    on temp_averages.id=cleaned.id
),
-- calc the final average
final_temp as (select
  temp_corrected.*,
  coalesce(temp_category, 'no_temp') as temp_category,
  try_divide((front_temp +	back_temp +	middle_temp + avg_temp), (front_fill+middle_fill+back_fill+avg_fill)) as `avg_temperature`
  from temp_corrected
  inner join {{ source('prod_bronze', 'lineage_temperatures') }} as temp_bands
    on temp_bands.product_description = temp_corrected.product_description
    and temp_bands.warehouse_customer_name = temp_corrected.warehouse_customer_name
    and temp_bands.product_code = temp_corrected.product_code
),
-- add in commodity categorizations
commodity as (select
    commodity,
    product_description,
    warehouse_customer_name
    from {{ source('prod_bronze', 'lineage_commodities_poc') }}
    where score > 0.55
),
-- add recommended temperatures for commodity categories / temp categories
commodity_temps as (select
    final_temp.*,
    commodity,
    case
        when commodity in ('meat', 'egg') and temp_category = 'fresh' then 26.6
        when commodity = 'dairy' and temp_category = 'fresh' then 26.6
        when commodity = 'dairy' and temp_category in ('frozen', 'ultra cold') then -29
        when commodity = 'seafood' and temp_category = 'fresh' then 32
        when commodity = 'produce' and temp_category = 'fresh' then 30.2
        when commodity = 'produce' and temp_category = 'not refrigerated' then 41
        when temp_category = 'fresh' then 32
        else null
    end as min_recommended_temp,
    case
        when commodity in ('meat', 'egg') and temp_category = 'fresh' then 41
        when commodity in ('meat', 'egg') and temp_category in ('frozen', 'ultra cold') then 32
        when commodity = 'dairy' and temp_category = 'fresh' then 44.6
        when commodity = 'dairy' and temp_category in ('frozen', 'ultra cold') then 1.4
        when commodity = 'seafood' and temp_category = 'fresh' then 41
        when commodity = 'seafood' and temp_category in ('frozen', 'ultra cold') then 1.4
        when commodity in ('fruit','vegetable') and temp_category = 'fresh' then 41
        when commodity in ('fruit','vegetable') and temp_category = 'not refrigerated' then 77
        when temp_category in ('frozen', 'ultra cold') then 32
        when temp_category = 'fresh' then 41
        else null
    end as max_recommended_temp
    from final_temp
    left join commodity
        on commodity.product_description = final_temp.product_description
        and commodity.warehouse_customer_name = final_temp.warehouse_customer_name
),
temp_excursion as (select
	*,
	case when avg_temperature > max_recommended_temp or avg_temperature < min_recommended_temp then true
		else false
		end as excursion_flag
	from commodity_temps)

select
  `id`,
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
  `avg_temperature`,
  `shipped_datetime`,
  `outbound_sales_order_number`,
  `destination_location_code`,
  `destination_location_name`,
  `destination_address_line1`,
  `destination_city`,
  `destination_state`,
  `dwell_time`,
  `temp_category`,
  `dumped`,
  `returned`,
  `commodity`,
  `min_recommended_temp`,
  `max_recommended_temp`,
  `excursion_flag`
from temp_excursion
