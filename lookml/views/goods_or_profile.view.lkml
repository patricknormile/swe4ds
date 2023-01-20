view: goods_or_profile {
  derived_table: {
    sql:select
    s.id,
    s.goods,
    s.goods_category_cleaned,
    dps.profile_type,
    case
      when (s.goods is not null or s.goods_category_cleaned is not null or profile_type is not null) then true
      else false
    end commodity_check
  from
    `parsyl`.`prod_silver`.shipment s
    join `parsyl`.`prod_silver`.device_profile_shipment dps on s.id = dps.shipment_id;;
  }

  #shipment id.
  dimension: id {
    type: string
    primary_key: yes
    sql: ${TABLE}.id ;;
  }

  dimension: goods {
    type: string
    hidden: yes
    sql: ${TABLE}.goods ;;
  }

  dimension: goods_category_cleaned {
    type: string
    hidden: yes
    sql: ${TABLE}.goods_category_cleaned ;;
  }

  dimension: profile_type {
    type: string
    hidden: yes
    sql: ${TABLE}.profile_type ;;
  }

  dimension: commodity_check {
    type: yesno
    sql: ${TABLE}.commodity_check ;;
  }


  }
