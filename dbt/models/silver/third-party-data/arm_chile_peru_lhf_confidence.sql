with overall as (
    select 
        emperical_mean
        ,stddev_loss
        ,int((stddev_loss / emperical_mean)*(stddev_loss / emperical_mean) * (1.645/0.1)*(1.645/0.1)) as full_credibility_n -- don't have square?
        -- this formula is not perfect because the std is unweighted but it is good enough
    from (
        select 
            sum(cast(claim_opened_probability as double) * cast(loads_shipments as double)) / sum(cast(loads_shipments as double)) as emperical_mean
            ,stddev(claim_opened_probability) as stddev_loss
        from {{ ref('arm_shipments') }}
    )
) ,
product_level as (
    select 
        product
        ,sum(loads_shipments) as product_total
    from {{ ref('arm_shipments') }}
    group by
        product
)
select 
    product
    ,case 
        when 
            confidence_pct < 1.0 
        then
            confidence_pct
        else 
            1.0
    end as confidence_pct
from (
    select 
        pl.product
        ,sqrt(cast(pl.product_total as double) / ov.full_credibility_n) as confidence_pct
    from product_level pl, overall ov
)
order by product