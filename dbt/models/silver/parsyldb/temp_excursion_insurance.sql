with temps as (
  select
    te.*,
    case
      when te.polarity is true then 'above'
      when te.polarity is false then 'below'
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
      te.exc_start_date_time > (s.start_date_time + interval '1 hour') {# where, first excursion starts one hour after the start of the shipment #}
      and
      te.exc_stop_date_time < (s.end_date_time + interval '30 days')   {# where no excursion end date is more than 30 days after the shipment ended. #}
    )
)

select distinct * from temps
