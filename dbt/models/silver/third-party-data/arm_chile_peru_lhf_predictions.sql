select 
    t0.*, 
    row_number() over(partition by t0.product, t0.pod_region order by t0.pol_etd, t0.pod_eta) as row_id
from (
    select 
        product,
        case 
            when pod_region = 'Europa'
                then 'Europe'
            when pod_region = 'Asia' 
                then 'Asia'
            when pod_region = 'USA Costa Este'
                then 'USA East Coast'
            when pod_region = 'Mediterraneo'
                then 'Mediterranean'
            when pod_region = 'Costa Oeste Sud America'
                then 'South America West Coast'
            when pod_region = 'USA Costa Oeste'
                then 'USA West Coast'
            when pod_region = 'Rusia'
                then 'Russia'
            when pod_region = 'India'
                then 'India'
            when pod_region = 'Medio Oriente'
                then 'Middle East'
            when pod_region = 'Costa Este Sud America'
                then 'South America East Coast'
            when pod_region = 'Canada Este'
                then 'Canada East Coast'
            when pod_region = 'Mexico'
                then 'Mexico'
            when pod_region = 'Caribe'
                then 'Caribbean'
            when pod_region = 'Canada Oeste'
                then 'Canada West Coast'
            when pod_region = 'Africa'
                then 'Africa'
            when pod_region = 'Oceania'
                then 'Oceania'
            when pod_region = 'Novorossiysk'
                then 'Russia'
            when pod_region = 'Brasil'
                then 'South America East Coast'
        end as pod_region,
        container_40ft,
        container_type,
        coalesce(atmosphere_control,'UNK') as atmosphere_control,
        direct_or_transhipment,
        pol_etd,
        pod_eta,
        prediction_ensemble as predicted_loss_rate ,
        prediction_ensemble_cred_blend as predicted_loss_rate_blended

    from {{source('prod_bronze','arm_chile_peru_fruit_predictions')}}
    where product in ('grape','pineapple','apple','blueberry','cherry','citrus','walnut','avocado',
    'pear','kiwifruit','stone fruit','plum','mango')
    and pod_region not in ('Novorossiysk','Brasil')
) t0