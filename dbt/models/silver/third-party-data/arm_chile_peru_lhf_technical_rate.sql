{% set arm_fruits = ['grape','citrus','blueberry','pineapple','apple','plum','pear','avocado','kiwifruit','cherry','mango'] %}

with freq_table as (
    select 
        product
        ,pod_region
        ,median(predicted_loss_rate) as frequency
    from {{ ref('arm_chile_peru_lhf_predictions') }}
    group by
        product
        ,pod_region
)
, severity_table_deductible as (
    select 
        product
        ,prediction_regularized
        ,cap_value as policy_deductible 
        ,exp_x_wedge_d as exp_up_to_deductible
    from {{ source('prod_bronze','arm_chile_peru_lhf_loss_severity') }}
)
, severity_table_limit as (
    select 
        product
        ,cap_value as coverage_limit 
        ,exp_x_wedge_d as exp_up_to_limit
    from {{ source('prod_bronze','arm_chile_peru_lhf_loss_severity') }}    
)
, container_size as (
    select 
        product,
        average as avg_container_price
    from {{ source('prod_bronze','arm_chile_peru_lhf_shipment_size')}}
    where product in ({% for good in arm_fruits -%}'{{good}}',{% endfor %}'')
)
, container_size_clean as (
    select 
        subquery.product as container_product
        ,case 
            when 
                subquery.prediction_regularized >= subquery.container_price
            then 
                subquery.prediction_regularized * 1.05
            else
                subquery.container_price
        end as est_price_per_container
    from (
        select 
            t0.product
            ,t0.prediction_regularized
            ,coalesce(t1.avg_container_price
                , case 
                    when 
                        t0.product = 'avocado' 
                    then
                        40000
                    when 
                        t0.product = 'citrus'
                    then
                        25000
                    when 
                        t0.product = 'mango'
                    then
                        20000
                end
            ) as container_price
        from (select distinct product, prediction_regularized from severity_table_deductible) t0
        left join container_size t1
            on t0.product = t1.product
    ) subquery
)

select 
    {{ dbt_utils.surrogate_key(['ft.product', 'ft.pod_region', 'st_d.policy_deductible', 'st_l.coverage_limit']) }} as id
    ,ft.product
    ,ft.pod_region
    ,st_d.policy_deductible
    ,st_l.coverage_limit 
    ,st_l.coverage_limit - st_d.policy_deductible as policy_limit
    ,ft.frequency
    ,st_d.prediction_regularized as expected_loss_size
    ,st_d.exp_up_to_deductible
    ,st_l.exp_up_to_limit
    ,st_l.exp_up_to_limit - st_d.exp_up_to_deductible as expected_claim_severity
    ,ft.frequency * (st_l.exp_up_to_limit - st_d.exp_up_to_deductible) as expected_claim_per_container
    ,cs.est_price_per_container
    , (ft.frequency * (st_l.exp_up_to_limit - st_d.exp_up_to_deductible)) / cs.est_price_per_container as per_container_claim_rate
    , ((ft.frequency * (st_l.exp_up_to_limit - st_d.exp_up_to_deductible)) / cs.est_price_per_container) /consts.target_loss_ratio as per_container_premium_rate
from freq_table ft
inner join container_size_clean cs
    on ft.product = cs.container_product 
inner join severity_table_deductible st_d
    on ft.product = st_d.product
inner join severity_table_limit st_l
    on ft.product = st_l.product
    and st_d.policy_deductible < st_l.coverage_limit 
inner join lateral (
    select
      0.6 as target_loss_ratio
  ) as consts
