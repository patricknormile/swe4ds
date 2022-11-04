
{{
    config(
        materialized=('incremental'),
        unique_key='id'
    )
}}
with shipment_current as (
  select
    {{dbt_utils.star(from=source('prod_bronze', 'shipment__history'), except=["__as_of", "__until"])}}
  from
    {{ source('prod_bronze', 'shipment__history') }}
  where
    __until is null
    {%- if is_incremental() %}
    and updated_at > (SELECT max(updated_at) FROM {{ this }})
    {%- endif %}
),
with_corrected_stop as (
  select
    {{dbt_utils.star(from=source('prod_bronze', 'shipment__history'), except=["stop", "__as_of", "__until"])}},
    coalesce(cs.corrected_stop*1000, s.stop) as stop,
    cs.shipment_id is not null as stop_correction_attempted,
    cs.corrected_stop is not null as stop_correction_performed,
    case
      when cs.corrected_stop is not null then cs.corrected_stop*1000 - s.stop
      else null
    end as stop_correction_delta
  from
    shipment_current s
    left join {{ source('prod_bronze', 'shipment_corrected_stop') }} cs on s.id = cs.shipment_id
),
shipment_silver_inner as (
  select
    c.name company_name,
    s.id,
    s.name,
    s.description,
    s.start,
    s.stop,
    s.stop is not null as has_stopped,
    (s.stop - s.start)/86400000 duration_days,
    s.origin_id,
    s.destination_id,
    s.insured_value_id,
    s.goods,
    gm.target goods_category,
    s.company_id,
    coalesce(s.stopped_by_gateway, false) stopped_by_gateway,
    coalesce(s.auto_generated, false) auto_generated,
    case
      when start > 0 then to_timestamp(start / 1000)
    end as departed_at,
    date_part('hour', to_timestamp(start/1000)) start_hour_utc,
    date_part('hour', to_timestamp(start/1000) - interval '5' hour) cdt_start_hour,
    case
      when stop > 0 then to_timestamp(stop / 1000)
    end as arrived_at,
    date_part('hour', to_timestamp(stop/1000)) stop_hour_utc,
    date_part('hour', to_timestamp(stop/1000) - interval '5' hour) cdt_stop_hour,
    to_timestamp(start / 1000) start_date_time,
    to_timestamp(stop / 1000) end_date_time,
     date_part(
      'month',
        to_timestamp(start / 1000)
    ) departure_month,
    date_part(
      'year',
        to_timestamp(start / 1000)
    ) departure_year,
    date_part(
      'month',
        to_timestamp(stop / 1000)
    ) arrival_month,
    date_part(
      'year',
        to_timestamp(stop / 1000)
    ) arrival_year,
    o.name origin,
    d.name destination,
    s.stop_correction_attempted,
    s.stop_correction_performed,
    s.stop_correction_delta,
    s.identifiers : billOfLading as bill_of_lading,
    s.identifiers : containerNumber as container_number,
    s.identifiers : purchaseOrder as purchase_order,
    s.identifiers : airWaybill as air_waybill,
    s.identifiers : advancedShipNotice as advanced_ship_notice,
    s.updated_at,
    s.created_at
  from
    with_corrected_stop as s
    left join {{ ref('company') }} c  on s.company_id = c.id
    left join {{ ref('place') }} o on s.origin_id = o.id
    left join {{ ref('place') }} d on s.destination_id = d.id
    left join {{ source('prod_bronze', 'shipment__goods_mapping') }} gm on s.goods = gm.source
  where
    s.company_id in (select id from {{ ref('company') }})
    -- Exclude old records.
    and start > unix_timestamp('2018-01-01T00:00:00Z'::timestamp) * 1000
    -- Exclude short (or negative) durations.
    -- and (stop is null or stop - start >= 3600*1000)
),
deduplicated as (
  select
    *,
    row_number() over (partition by origin_id, destination_id, start, stop, company_id order by updated_at asc) as row_num
  from
    shipment_silver_inner
)
select
  `id`,
  `company_name`,
  `name`,
  `description`,
  `start`,
  `stop`,
  `has_stopped`,
  `duration_days`,
  `origin_id`,
  `destination_id`,
  `insured_value_id`,
  `goods`,
  `goods_category`,
  `company_id`,
  `stopped_by_gateway`,
  `auto_generated`,
  `departed_at`,
  `start_hour_utc`,
  `cdt_start_hour`,
  `arrived_at`,
  `stop_hour_utc`,
  `cdt_stop_hour`,
  `start_date_time`,
  `end_date_time`,
  `departure_month`,
  `departure_year`,
  `arrival_month`,
  `arrival_year`,
  `origin`,
  `destination`,
  `stop_correction_attempted`,
  `stop_correction_performed`,
  `stop_correction_delta`,
  `bill_of_lading`,
  `container_number`,
  `purchase_order`,
  `air_waybill`,
  `advanced_ship_notice`,
  `created_at`,
  `updated_at`
from
  deduplicated
where row_num = 1

