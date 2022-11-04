select
  te.*,
  case
    when te.polarity is true then 'above'
    when te.polarity is false then 'below'
  end as polarity_string
from
  {{ ref('temperature_excursion') }} as te
where
  te.exc_start_date_time >= '2018-01-01'
  and (
    te.exc_stop_date_time >= te.exc_start_date_time
    or te.exc_stop_date_time is null
  )
  and exists (
    select
      1
    from
      {{ ref('shipment_device') }} as sd
      inner join {{ ref('shipment') }} as s on sd.shipment_id = s.id
    where
      te.device_id = sd.device_id
      and (
        te.exc_start_date_time >= s.departed_at
        and (
          te.exc_start_date_time <= s.arrived_at
          or s.arrived_at is null
        )
      )
      or (
        te.exc_start_date_time <= s.departed_at
        and (
          te.exc_stop_date_time >= s.departed_at
          or te.exc_stop_date_time is null
        )
      )
  )
