view: alarm_pct_company {
  derived_table: {
    sql:with shipment_inner as (select
  shipment_id,
  c.id company_id,
  ship_end_date_time,
  severity,
  case
    when severity = 2 then 1
    else 0
  end alarm_bool
from
  `parsyl`.`prod_silver`.temp_exc_info_shipments te
  join `parsyl`.`prod_silver`.shipment s on te.shipment_id = s.id
  join `parsyl`.`prod_silver`.company c on s.company_id = c.id
group by
  shipment_id,
  ship_end_date_time,
  severity,
  c.id)

select
    company_id,
    (sum(alarm_bool)/count(distinct shipment_id)) alarm_pct
from
    shipment_inner
group by
    company_id;;
  }

  dimension: company_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.company_id ;;
  }

  dimension: alarm_pct_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.alarm_pct ;;
  }

  measure: alarm_pct {
    type: sum_distinct
    sql: ${alarm_pct_dim} ;;
  }

  }
