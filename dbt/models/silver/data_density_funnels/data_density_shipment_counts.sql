{{
    config(
        materialized=('table' if target.name == 'prod' else 'view')
    )
}}
with fully_qualified as (
  select
    'fully_qualified' as qual_level,
    count(distinct s.id) `shipment_count`
  from
    {{ref('device')}} d 
    left join {{ref('shipment_device')}} sd  on d.id = sd.device_id
    left join (
      select
        *
      from
        {{ref('device_data')}} dd
      where
        case
          when null is not null then year_month >= date_format(null, 'yyyymm')
          and recorded_at >= null
          else true
        end
        and case
          when null is not null then year_month <= date_format(null, 'yyyymm')
          and recorded_at <= null
          else true
        end
    ) as dd on d.id = dd.device_id
    left join {{ref('shipment')}} s on sd.shipment_id = s.id
    join {{ref('company')}} c  on s.company_id = c.id
  where
    (s.end_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.start_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and s.conveyance_1 <> 'no conveyance recorded'
    and dd.temperature is not null
    and s.destination is not null
    and s.origin is not null
    and s.origin_street_address is not null
    and s.destination_street_address is not null
    and s.goods is not null
    and c.industry is not null
),
minus_industry as (
  select
    'all_minus_industry' as qual_level,
    count(distinct s.id) `shipment_count`
  from
    {{ref('device')}} d 
    left join {{ref('shipment_device')}} sd  on d.id = sd.device_id
    left join (
      select
        *
      from
        {{ref('device_data')}} dd
      where
        case
          when null is not null then year_month >= date_format(null, 'yyyymm')
          and recorded_at >= null
          else true
        end
        and case
          when null is not null then year_month <= date_format(null, 'yyyymm')
          and recorded_at <= null
          else true
        end
    ) as dd on d.id = dd.device_id
    left join {{ref('shipment')}} s on sd.shipment_id = s.id
    join {{ref('company')}} c  on s.company_id = c.id
  where
    (s.end_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.start_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and s.conveyance_1 <> 'no conveyance recorded'
    and dd.temperature is not null
    and s.destination is not null
    and s.origin is not null
    and s.origin_street_address is not null
    and s.destination_street_address is not null
    and s.goods is not null
    and c.industry is null
),
all_minus_industry_conveyance as (
  select
    'all_minus_industry_conveyance' as qual_level,
    count(distinct s.id) `shipment_count`
  from
    {{ref('device')}} d 
    left join {{ref('shipment_device')}} sd  on d.id = sd.device_id
    left join (
      select
        *
      from
        {{ref('device_data')}} dd
      where
        case
          when null is not null then year_month >= date_format(null, 'yyyymm')
          and recorded_at >= null
          else true
        end
        and case
          when null is not null then year_month <= date_format(null, 'yyyymm')
          and recorded_at <= null
          else true
        end
    ) as dd on d.id = dd.device_id
    left join {{ref('shipment')}} s on sd.shipment_id = s.id
    join {{ref('company')}} c  on s.company_id = c.id
  where
    (s.end_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.start_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.conveyance_1 = 'no conveyance recorded' or s.conveyance_1 is null)
    and dd.temperature is not null
    and s.destination is not null
    and s.origin is not null
    and s.origin_street_address is not null
    and s.destination_street_address is not null
    and s.goods is not null
    and c.industry is null
),
all_minus_industry_conveyance_goods as (
  select
    'all_minus_industry_conveyance_goods' as qual_level,
    count(distinct s.id) `shipment_count`
  from
    {{ref('device')}} d 
    left join {{ref('shipment_device')}} sd  on d.id = sd.device_id
    left join (
      select
        *
      from
        {{ref('device_data')}} dd
      where
        case
          when null is not null then year_month >= date_format(null, 'yyyymm')
          and recorded_at >= null
          else true
        end
        and case
          when null is not null then year_month <= date_format(null, 'yyyymm')
          and recorded_at <= null
          else true
        end
    ) as dd on d.id = dd.device_id
    left join {{ref('shipment')}} s on sd.shipment_id = s.id
    join {{ref('company')}} c  on s.company_id = c.id
  where
    (s.end_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.start_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.conveyance_1 = 'no conveyance recorded' or s.conveyance_1 is null)
    and dd.temperature is not null
    and s.destination is not null
    and s.origin is not null
    and s.origin_street_address is not null
    and s.destination_street_address is not null
    and s.goods is null
    and c.industry is null
),
all_minus_industry_conveyance_goods_origin_street_address as (
  select
    'all_minus_industry_conveyance_goods_origin_street_address' as qual_level,
    count(distinct s.id) `shipment_count`
  from
    {{ref('device')}} d 
    left join {{ref('shipment_device')}} sd  on d.id = sd.device_id
    left join (
      select
        *
      from
        {{ref('device_data')}} dd
      where
        case
          when null is not null then year_month >= date_format(null, 'yyyymm')
          and recorded_at >= null
          else true
        end
        and case
          when null is not null then year_month <= date_format(null, 'yyyymm')
          and recorded_at <= null
          else true
        end
    ) as dd on d.id = dd.device_id
    left join {{ref('shipment')}} s on sd.shipment_id = s.id
    left join {{ref('company')}} c  on s.company_id = c.id
  where
     (s.end_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.start_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.conveyance_1 = 'no conveyance recorded' or s.conveyance_1 is null)
    and dd.temperature is not null
    and s.destination is not null
    and s.origin is not null
    and s.origin_street_address is null
    and s.destination_street_address is not null
    and s.goods is null
    and c.industry is null
),
all_minus_industry_conveyance_goods_origin_street_address_txt as (
  select
    'all_minus_industry_conveyance_goods_origin_street_address_txt' as qual_level,
    count(distinct s.id) `shipment_count`
  from
    {{ref('device')}} d 
    left join {{ref('shipment_device')}} sd  on d.id = sd.device_id
    left join (
      select
        *
      from
        {{ref('device_data')}} dd
      where
        case
          when null is not null then year_month >= date_format(null, 'yyyymm')
          and recorded_at >= null
          else true
        end
        and case
          when null is not null then year_month <= date_format(null, 'yyyymm')
          and recorded_at <= null
          else true
        end
    ) as dd on d.id = dd.device_id
    left join {{ref('shipment')}} s on sd.shipment_id = s.id
    left join {{ref('company')}} c  on s.company_id = c.id
  where
     (s.end_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.start_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.conveyance_1 = 'no conveyance recorded' or s.conveyance_1 is null)
    and dd.temperature is not null
    and s.destination is not null
    and s.origin is null
    and s.origin_street_address is null
    and s.destination_street_address is not null
    and s.goods is null
    and c.industry is null
),
all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address as (
  select
    'all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address' as qual_level,
    count(distinct s.id) `shipment_count`
  from
    {{ref('device')}} d 
    left join {{ref('shipment_device')}} sd  on d.id = sd.device_id
    left join (
      select
        *
      from
        {{ref('device_data')}} dd
      where
        case
          when null is not null then year_month >= date_format(null, 'yyyymm')
          and recorded_at >= null
          else true
        end
        and case
          when null is not null then year_month <= date_format(null, 'yyyymm')
          and recorded_at <= null
          else true
        end
    ) as dd on d.id = dd.device_id
    left join {{ref('shipment')}} s on sd.shipment_id = s.id
    left join {{ref('company')}} c  on s.company_id = c.id
  where
     (s.end_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.start_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.conveyance_1 = 'no conveyance recorded' or s.conveyance_1 is null)
    and dd.temperature is not null
    and s.destination is not null
    and s.origin is null
    and s.origin_street_address is null
    and s.destination_street_address is null
    and s.goods is null
    and c.industry is null
),
all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address_txt as (
  select
    'all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address_txt' as qual_level,
    count(distinct s.id) `shipment_count`
  from
    {{ref('device')}} d 
    left join {{ref('shipment_device')}} sd  on d.id = sd.device_id
    left join (
      select
        *
      from
        {{ref('device_data')}} dd
      where
        case
          when null is not null then year_month >= date_format(null, 'yyyymm')
          and recorded_at >= null
          else true
        end
        and case
          when null is not null then year_month <= date_format(null, 'yyyymm')
          and recorded_at <= null
          else true
        end
    ) as dd on d.id = dd.device_id
    left join {{ref('shipment')}} s on sd.shipment_id = s.id
    left join {{ref('company')}} c  on s.company_id = c.id
  where
     (s.end_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.start_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )
    and (s.conveyance_1 = 'no conveyance recorded' or s.conveyance_1 is null)
    and dd.temperature is not null
    and s.destination is null
    and s.origin is null
    and s.origin_street_address is null
    and s.destination_street_address is null
    and s.goods is null
    and c.industry is null
),
all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address_txt_stop as (
  select
    'all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address_txt_stop' as qual_level,
    count(distinct s.id) `shipment_count`
  from
    {{ref('device')}} d 
    left join {{ref('shipment_device')}} sd  on d.id = sd.device_id
    left join (
      select
        *
      from
        {{ref('device_data')}} dd
      where
        case
          when null is not null then year_month >= date_format(null, 'yyyymm')
          and recorded_at >= null
          else true
        end
        and case
          when null is not null then year_month <= date_format(null, 'yyyymm')
          and recorded_at <= null
          else true
        end
    ) as dd on d.id = dd.device_id
    left join {{ref('shipment')}} s on sd.shipment_id = s.id
    left join {{ref('company')}} c  on s.company_id = c.id
  where
     ((s.end_date_time) < (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    ) or (s.end_date_time is null))
    and ((s.start_date_time) >= (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    ))
    and (s.conveyance_1 = 'no conveyance recorded' or s.conveyance_1 is null)
    and dd.temperature is not null
    and s.destination is null
    and s.origin is null
    and s.origin_street_address is null
    and s.destination_street_address is null
    and s.goods is null
    and c.industry is null
),
all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address_txt_stop_start as (
  select
    'all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address_txt_stop_start' as qual_level,
    count(distinct s.id) `shipment_count`
  from
    {{ref('device')}} d 
    left join {{ref('shipment_device')}} sd  on d.id = sd.device_id
    left join (
      select
        *
      from
        {{ref('device_data')}} dd
      where
        case
          when null is not null then year_month >= date_format(null, 'yyyymm')
          and recorded_at >= null
          else true
        end
        and case
          when null is not null then year_month <= date_format(null, 'yyyymm')
          and recorded_at <= null
          else true
        end
    ) as dd on d.id = dd.device_id
    left join {{ref('shipment')}} s on sd.shipment_id = s.id
    left join {{ref('company')}} c  on s.company_id = c.id
  where
     ((s.end_date_time) < (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    ) or (s.end_date_time is null))
    and (((s.start_date_time) < (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )) or s.start_date_time is null)
    and (s.conveyance_1 = 'no conveyance recorded' or s.conveyance_1 is null)
    and dd.temperature is not null
    and s.destination is null
    and s.origin is null
    and s.origin_street_address is null
    and s.destination_street_address is null
    and s.goods is null
    and c.industry is null
),
all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address_txt_stop_start_temp as (
  select
    'all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address_txt_stop_start_temp' as qual_level,
    count(distinct s.id) `shipment_count`
  from
    {{ref('device')}} d 
    left join {{ref('shipment_device')}} sd  on d.id = sd.device_id
    left join (
      select
        *
      from
        {{ref('device_data')}} dd
      where
        case
          when null is not null then year_month >= date_format(null, 'yyyymm')
          and recorded_at >= null
          else true
        end
        and case
          when null is not null then year_month <= date_format(null, 'yyyymm')
          and recorded_at <= null
          else true
        end
    ) as dd on d.id = dd.device_id
    left join {{ref('shipment')}} s on sd.shipment_id = s.id
    left join {{ref('company')}} c  on s.company_id = c.id
  where
     ((s.end_date_time) < (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    ) or (s.end_date_time is null))
    and (((s.start_date_time) < (
      cast('2018-01-01 00:00:00.000000000' as timestamp)
    )) or s.start_date_time is null)
    and (s.conveyance_1 = 'no conveyance recorded' or s.conveyance_1 is null)
    and dd.temperature is null
    and s.destination is null
    and s.origin is null
    and s.origin_street_address is null
    and s.destination_street_address is null
    and s.goods is null
    and c.industry is null
),
raw_shipment_count as (
  select
    'raw_shipment_count' as qual_level,
    count(distinct s.id) `shipment_count`
  from
    {{ref('shipment')}} s
)

select
  *
from
  fully_qualified
union
select
  *
from
  minus_industry
union
select
  *
from
  all_minus_industry_conveyance
union
select
  *
from
  all_minus_industry_conveyance_goods
union
select
  *
from
  all_minus_industry_conveyance_goods_origin_street_address
union
select
  *
from
  all_minus_industry_conveyance_goods_origin_street_address_txt
union
select
  *
from
  all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address
union
select
  *
from
  all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address_txt
union
select
  *
from
  all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address_txt_stop
union
select
*
from
  all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address_txt_stop_start
union
select
  *
from
  all_minus_industry_conveyance_goods_origin_street_address_txt_destination_street_address_txt_stop_start_temp
union
select
  *
from
  raw_shipment_count