with base as (
  select
    {{ dbt_utils.star(from=ref('temperature_excursion')) }},
    case polarity
      when true then 'above'
      when false then 'below'
    end as polarity_string
  from
    {{ ref('temperature_excursion') }}
), within_shipment as (
	select
		{{ dbt_utils.star(from=ref('temperature_excursion'), relation_alias="te") }},
    polarity_string,
    s.id as shipment_id,
    s.arrived_at,
    s.departed_at
	from
		base as te
		inner join {{ ref('shipment_device') }} as sd on te.device_id = sd.device_id
		inner join {{ ref('shipment') }} as s on sd.shipment_id = s.id
		inner join {{ ref('company') }} as c on s.company_id = c.id
	where
    te.exc_start_date_time >= '2018-01-01'
    and c.market <> 'Global Health'
		and (
      (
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
), spanning_multiple as (
  select
		exc_id
	from
		within_shipment
	group by
		exc_id
	having
		count(distinct shipment_id) > 1
), final as (
  select
    {{
      dbt_utils.star(
        from=ref('temperature_excursion'),
        relation_alias="te",
        except=["exc_start_date_time", "exc_stop_date_time"]
      )
    }},
    polarity_string,
    greatest(te.exc_start_date_time, te.departed_at) as exc_start_date_time,
    least(te.exc_stop_date_time, te.arrived_at) as exc_stop_date_time
  from
    within_shipment as te
  where
    not exists (
      select
        1
      from
        spanning_multiple
      where te.exc_id = spanning_multiple.exc_id
    )
)

select * from final
