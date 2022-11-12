with subtable as (
    select 
        product 
        , case 
            when 
                Causa_Probable_ = 'DELAY-RETARDO'
            then 
                'Delay'
            when 
                Causa_Probable_ = 'TEMPERATURA'
            then 
                'Temperature'
            when 
                Causa_Probable_ = 'EN INVESTIGACIÓN'
            then 
                'Under Investigation'
            when 
                Causa_Probable_ = 'NRT (not related to transport)'
            then 
                'Not Related to Transport'
            when 
                Causa_Probable_ = 'A/C - A/M'
            then 
                'A/C - A/M'
            when 
                Causa_Probable_ = 'DAÑO FÍSICO'
            then
                'Physical Damage'
            when 
                Causa_Probable_ = 'DAÑO EN TRANSPORTE TERRESTRE'
            then 
                'Damage in Ground Transportation'
        end as probable_cause
        , case
            when
                ESTADO = 'Finalizado'
            then 
                'Denied'
            when 
                ESTADO = 'Pagado'
            then 
                'Paid'
            when 
                ESTADO = 'Siniestro'
            then 
                'Claim In Process'
            when 
                ESTADO = 'Recupero'
            then 
                'Paid + Subrogation'
            when 
                ESTADO = 'Judicial'
            then 
                'In Court'
        end as claim_status
        ,1.0 as total_losses 


    from {{source('prod_bronze','arm_claims_complete_cleaned')}}
    where upper(client_member) != 'Tercerro'
          and ETA_POD_ >= '2021-01-01'
)
, grouptable as (
    select
        product
        ,probable_cause
        ,claim_status
        ,sum(total_losses) as total_losses
    from subtable
    where product in ('grape','pineapple','apple','blueberry','cherry','citrus','walnut','avocado',
    'pear','kiwifruit','stone fruit','plum','mango')
    group by
        product
        ,probable_cause
        ,claim_status
)
select 
    {{ dbt_utils.surrogate_key(['grouptable.product', 'grouptable.probable_cause', 'grouptable.claim_status']) }} as id
    ,product
    ,probable_cause
    ,claim_status
    ,total_losses
from grouptable