with cleaned as (
   select
      {{ dbt_utils.surrogate_key([ 'inbound_order_detail_id','outbound_order_detail_id','item.item_id','pallet.id']) }} as `id`,
      cast(inbound.facility_id as int) as facility_id,
      facility.name as facility_name,
      item.item_id,
      item.product_code,
      item.description as product_description,
      item.item_category_description,
      inbound.customer_id,
      inbound.customer_name,
      cast(inbound.ultimate_parent_customer_enterprise_id as int) as ultimate_parent_customer_enterprise_id,
      inbound.ultimate_parent_customer_name as warehouse_customer_name,
      inbound.inbound_order_detail_id,
      case
        when inbound.received_datetime > current_timestamp() then null else inbound.received_datetime
      end as received_datetime,
      inbound.purchase_order_number as inbound_purchase_order_number,
      inbound.origin_location_code,
      inbound.origin_location_name,
      inbound.origin_address_line1,
      inbound.origin_city,
      inbound.origin_state,
      cast(inbound.origin_zip as string) as origin_zip,
      try_cast(inbound.average_temperature as float) as average_temperature,
      try_cast(inbound.front_temperature as float) as front_temperature,
      try_cast(inbound.middle_temperature as float) as middle_temperature,
      try_cast(inbound.back_temperature as float) as back_temperature,
      -- inbound and outbound orders should have positive pallet and case changes.
      case when pallet.net_pallet_change<0 and (pallet.transaction_status='S' or pallet.transaction_status='O')
          then null
          else pallet.net_pallet_change end as net_pallet_change,
      case when pallet.net_case_quantity_change<0 and (pallet.transaction_status='S' or pallet.transaction_status='O')
          then null
          else pallet.net_case_quantity_change end as net_case_quantity_change,
      pallet.id as pallet_id,
      pallet_transaction_datetime,
      transaction_status_description,
      transaction_status,
      outbound.outbound_order_detail_id,
      case when outbound.shipped_datetime <= current_timestamp() then shipped_datetime end as shipped_datetime,
      outbound.sales_order_number as outbound_sales_order_number,
      outbound.destination_location_code,
      outbound.destination_location_name,
      outbound.destination_address_line1,
      outbound.destination_city,
      outbound.destination_state,
      cast(outbound.destination_zip as string) as destination_zip,
      -- only calculate dwell if it makes sense. there are some bogus dates in the dataset
      case when (outbound.shipped_datetime >= inbound.received_datetime
                  and inbound.received_datetime < current_timestamp()
                  and outbound.shipped_datetime < current_timestamp())
          then datediff(to_date(shipped_datetime),to_date(received_datetime))
          else null end as `dwell_time`,
      case
        when lower(`destination_location_name`) like "%dump%"
          or lower(`destination_location_code`) like "%dump%"
          or lower(outbound.`sales_order_number`) like "%dump%"
          or lower(`destination_address_line1`) like "%dump%"
          or lower(`destination_location_name`) like "%destroy%"
          or lower(`destination_location_code`) like "%destroy%"
          or lower(outbound.`sales_order_number`) like "%destroy%"
          or lower(`destination_address_line1`) like "%destroy%"
        then true
        else false
      end as `dumped`,
    case
      when lower(`destination_location_name`) like "%return%"
        or lower(`destination_location_code`) like "%return%"
        or lower(outbound.`sales_order_number`) like "%return%"
        or lower(`destination_address_line1`) like "%return%"
        or lower(`origin_location_code`) like "%return%"
        or lower(inbound.`purchase_order_number`) like "%return%"
      then true
      else false
    end as `returned`
  from
    {{ source('prod_bronze', 'lineage_inbound_order_details') }} as inbound
  inner join {{ source('prod_bronze' , 'lineage_item') }} as item
       on inbound.item_id = item.item_id
       and inbound.facility_id = item.facility_id
  inner join {{ source('prod_bronze' , 'lineage_facility') }} as facility
       on inbound.facility_id = facility.id
  left join {{ source('prod_bronze','lineage_pallet_transactions')}} as pallet
       on inbound.lot_id = pallet.lot_id
       and inbound.facility_id = pallet.facility_id
  left join {{ source('prod_bronze', 'lineage_outbound_order_details') }} as outbound
       on outbound.ods_outbound_order_id = pallet.ods_outbound_order_id
       and outbound.facility_id = pallet.facility_id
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
  inner join {{ source('prod_bronze', 'lineage_item_temperatures') }} as temp_bands
    on temp_bands.item_id = temp_corrected.item_id
),
-- add in commodity categorizations
commodity as (select
    commodity,
    description as product_description,
    item_category_description
    from {{ source('prod_bronze', 'lineage_commodities') }}
    where score > 0.60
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
    end as max_recommended_temp
    from final_temp
    left join commodity
        on commodity.product_description = final_temp.product_description
        and commodity.item_category_description = final_temp.item_category_description
),
temp_excursion as (
  select
	  *,
    case
      when avg_temperature > max_recommended_temp or avg_temperature < min_recommended_temp then true
      else false
    end as excursion_flag
	from commodity_temps
)

select
  `id`,
  `facility_id`,
  `facility_name`,
  `item_id`,
  `product_code`,
  `product_description`,
  `item_category_description`,
  `customer_id`,
  `customer_name`,
  `ultimate_parent_customer_enterprise_id`,
  `warehouse_customer_name`,
  `inbound_order_detail_id`,
  `net_pallet_change`,
  `net_case_quantity_change`,
  `pallet_id`,
  `pallet_transaction_datetime`,
  `transaction_status`,
  `transaction_status_description`,
  `received_datetime`,
  `inbound_purchase_order_number`,
  `origin_location_code`,
  `origin_location_name`,
  `origin_address_line1`,
  `origin_city`,
  `origin_state`,
  `origin_zip`,
  `avg_temperature`,
  `outbound_order_detail_id`,
  `shipped_datetime`,
  `outbound_sales_order_number`,
  `destination_location_code`,
  `destination_location_name`,
  `destination_address_line1`,
  `destination_city`,
  `destination_state`,
  `destination_zip`,
  `dwell_time`,
  `temp_category`,
  `dumped`,
  `returned`,
  `commodity`,
  `min_recommended_temp`,
  `max_recommended_temp`,
  `excursion_flag`
from temp_excursion
