{#Set current list of ARM goods-current as of Nov. 2022#}

{% set current_arm_goods = ['watermelon', 'almonds without a shell', 'grape', 'nfc juice', 'citrus', 'rosehip', 'frozen mango',
'blueberry', 'pineapple', 'fertilizer', 'granados', 'apple', 'cantaloupe', 'plum', 'pear','dehydrated chamomile', 'stone fruit', 'frozen avocado', 'avocado', 'tuberculos', 'kiwifruit', 'kion','cherry',
'frozen orange pulp', 'vid seedlings', 'cassava (spanish common name yuca)', 'malanga', 'castanes',
'frozen pineapple', 'banana', 'mango', 'raisin', 'walnut', 'general load', 'frozen'] %}

{# First, select base columns to be used in shipment_unified, and add 'data_source' column. #}
with base_columns as (
    select 
        shipment_id,
        product,
        pol,
        pol_etd,
        pod_final_destination,
        pod_eta,
        pod_region,
        conveyance,
        claim_opened_probability,
        'arm' as data_source,
        'Cold Chain' as market
    from 
        {{ ref("arm_shipments") }}
),

{# Add surrogate key, goods category, and rename columns according to proposal spreadsheet #}
renamed as (
    select
        {{ dbt_utils.surrogate_key(['shipment_id', 'data_source'])}} row_id,
        product as goods,
        {# The for loop below compares goods to the 
        list of ARM goods that is current as of Nov. 2022. If new data are added to the
        ARM shipments table and they don't match the current list, they will be null
        and this table will get flagged for update. This is just in case we get ARM data where
        the goods are not produce, since they could be not produce in the future.#}
        case
        {% for good in current_arm_goods -%}
        when product = '{{good}}' then 'Produce'
        {% endfor %}
        end as goods_category_cleaned,
        pol as origin,
        pol_etd as departed_at,
        pod_final_destination as destination,
        pod_eta as arrived_at,
        pod_region as world_region,
        conveyance as conveyance_1,
        case
            when claim_opened_probability > 0 then true else false 
        end as had_claim,
        data_source,
        market
    from 
        base_columns
)

select * from renamed
