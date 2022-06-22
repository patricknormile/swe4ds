with temps as (
  select
    te.*,
    case
      when te.polarity = true then 'above'
      when te.polarity = false then 'below'
      else 'error'
    end polarity_string
  from
    {{ ref('temperature_excursion')}} te
    left join {{ ref('shipment_device')}} sd on te.device_id = sd.device_id
    left join {{ref('shipment')}} s on sd.shipment_id = s.id
    left join {{ ref('company')}} c on s.company_id = c.id
  where
    s.id is null
    or (
      (
        te.exc_start_date_time > (s.start_date_time + interval '1 hour')
        or te.exc_stop_date_time > (s.start_date_time + interval '1 hour')
      )
      and te.exc_stop_date_time < (s.end_date_time + interval '30 days')
    )
)

select distinct * from temps
