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
),

{# Assign Country Names to origins & destinations #}
renamed_with_countries as (
    select
        *,
        {#Origin Countries#}
        case
            when origin = 'puerto moin' then 'Costa Rica'
            when origin = 'callao' then 'Peru'
            when origin = 'valparaiso' then 'Chile'
            when origin = 'paita' then 'Peru'
            when origin = 'san antonio' then 'Chile'
        else 'No Origin Recorded'
        end as origin_country,
        {#Destination Countries#}
        case
            when destination = 'aalsmeer' then 'Netherlands'
            when destination = 'aarhus' then 'Denmark'
            when destination = 'abidjan, cote d ivoire ivory coast' then 'Ivory Coast'
            when destination = 'acajutla' then 'El Salvador'
            when destination = 'algeciras' then 'Spain'
            when destination = 'ambarli' then 'Turkey'
            when destination = 'amberes' then 'Belgium'
            when destination = 'apapa lagos' then 'Nigeria'
            when destination = 'aqaba' then 'Jordan'
            when destination = 'auckland' then 'New Zealand'
            when destination = 'balboa' then 'Panama'
            when destination = 'bangkok' then 'Thailand'
            when destination = 'barcadera, aruba' then 'Aruba'
            when destination = 'barcelona' then 'Spain'
            when destination = 'bari' then 'Italy'
            when destination = 'barranquilla' then 'Colombia'
            when destination = 'beirut' then 'Lebanon'
            when destination = 'belawan' then 'Indonesia'
            when destination = 'bobadela' then 'Portugal'
            when destination = 'bremerhaven' then 'Germany'
            when destination = 'bronka' then 'Russia'
            when destination = 'brooklyn' then 'USA'
            when destination = 'buenaventura' then 'Colombia'
            when destination = 'burgas' then 'Bulgaria'
            when destination = 'busan' then 'South Korea'
            when destination = 'calcuta' then 'India'
            when destination = 'caldera' then 'Costa Rica'
            when destination = 'callao' then 'Peru'
            when destination = 'cartagena' then 'Colombia'
            when destination = 'casablanca' then 'Morocco'
            when destination = 'caucedo' then 'Dominican Republic'
            when destination = 'chennai' then 'India'
            when destination = 'chittagong' then 'Bangladesh'
            when destination = 'civitavecchia' then 'Italy'
            when destination = 'constanta' then 'Romania'
            when destination = 'copenhagen' then 'Denmark'
            when destination = 'corinto' then 'Nicaragua'
            when destination = 'dalian' then 'China'
            when destination = 'damman' then 'Saudi Arabia'
            when destination = 'davao mindanao' then 'Philippines'
            when destination = 'degrad des cannes' then 'French Guiana'
            when destination = 'djibouti' then 'Djibouti'
            when destination = 'dover' then 'UK'
            when destination = 'dublin' then 'Ireland'
            when destination = 'dunkerque' then 'France'
            when destination = 'ennore' then 'India'
            when destination = 'etobicoke' then 'Canada'
            when destination = 'evyap port' then 'Turkey'
            when destination = 'felixstowe' then 'UK'
            when destination = 'fort-de-france' then 'Martinique'
            when destination = 'fos-sur-mer' then 'France'
            when destination = 'galveston' then 'USA'
            when destination = 'gdynia' then 'Poland'
            when destination = 'genova' then 'Italy'
            when destination = 'gioia tauro' then 'Italy'
            when destination = 'gloucester holt' then 'USA'
            when destination = 'gothenburg' then 'Sweden'
            when destination = 'guatemala city' then 'Guatemala'
            when destination = 'guayaquil' then 'Ecuador'
            when destination = 'haiphong' then 'Vietnam'
            when destination = 'halifax' then 'Canada'
            when destination = 'hamad' then 'Qatar'
            when destination = 'hamburg' then 'Germany'
            when destination = 'helsingborg' then 'Sweden'
            when destination = 'helsinki' then 'Finland'
            when destination = 'heredia' then 'Costa Rica'
            when destination = 'ho chi minh city' then 'Vietnam'
            when destination = 'hong kong' then 'China'
            when destination = 'houston' then 'USA'
            when destination = 'immingham' then 'USA'
            when destination = 'incheon' then 'South Korea'
            when destination = 'jakarta' then 'Indonesia'
            when destination = 'jebel ali' then 'United Arab Emirates'
            when destination = 'jeddah' then 'Saudi Arabia'
            when destination = 'kaliningrad' then 'Russia'
            when destination = 'kaohsiung' then 'Taiwan'
            when destination = 'keelung' then 'Taiwan'
            when destination = 'king abdullah port' then 'Saudi Arabia'
            when destination = 'kingston' then 'Washington'
            when destination = 'klaipeda' then 'Lithuania'
            when destination = 'kobe' then 'Japan'
            when destination = 'koper' then 'Slovenia'
            when destination = 'kota kinabalu' then 'Malaysia'
            when destination = 'kotka' then 'Finland'
            when destination = 'la guaira' then 'Venezuela'
            when destination = 'laem chabang' then 'Thailand'
            when destination = 'las palmas de gran canaria' then 'Gran Canaria'
            when destination = 'lat krabang' then 'Thailand'
            when destination = 'lazaro cardenas' then 'Mexico'
            when destination = 'le havre' then 'UK'
            when destination = 'leixoes' then 'Portugal'
            when destination = 'limassol' then 'Cyprus'
            when destination = 'limon' then 'Costa Rica'
            when destination = 'lisboa' then 'Portugal'
            when destination = 'livorno' then 'Italy'
            when destination = 'london gateway' then 'UK'
            when destination = 'long beach' then 'USA'
            when destination = 'los angeles lax' then 'USA'
            when destination = 'malaga' then 'Spain'
            when destination = 'manatee' then 'USA'
            when destination = 'manila' then 'Philippines'
            when destination = 'manzanillo, mx' then 'Mexico'
            when destination = 'manzanillo, pa' then 'Panama'
            when destination = 'marseille' then 'France'
            when destination = 'marsella' then 'France'
            when destination = 'miami' then 'USA'
            when destination = 'milton canada' then 'Canada'
            when destination = 'montevideo' then 'Uruguay'
            when destination = 'montreal' then 'Canada'
            when destination = 'nagoya' then 'Japan'
            when destination = 'nansha' then 'China'
            when destination = 'napoli' then 'Italy'
            when destination = 'new york' then 'USA'
            when destination = 'nhava sheva jawaharlal nehru' then 'India'
            when destination = 'ningbo' then 'China'
            when destination = 'norfolk' then 'USA'
            when destination = 'novorossiysk' then 'Russia'
            when destination = 'oakland' then 'USA'
            when destination = 'odessa' then 'Ukraine'
            when destination = 'osaka' then 'Japan'
            when destination = 'oslo' then 'Norway'
            when destination = 'paita' then 'Peru'
            when destination = 'penang' then 'Malaysia'
            when destination = 'philadelphia' then 'USA'
            when destination = 'piraeus' then 'Greece'
            when destination = 'pointe des galets' then 'Reunion Island'
            when destination = 'pointe-a-pitre' then 'Guadeloupe'
            when destination = 'port everglades' then 'USA'
            when destination = 'port hueneme, ca' then 'USA'
            when destination = 'port klang' then 'Malaysia'
            when destination = 'port of london gateway' then 'UK'
            when destination = 'port said' then 'Egypt'
            when destination = 'posorja' then 'Ecuador'
            when destination = 'puerto caldera' then 'Costa Rica'
            when destination = 'puerto cortes' then 'Honduras'
            when destination = 'puerto limon' then 'Costa Rica'
            when destination = 'puerto moin' then 'Costa Rica'
            when destination = 'puerto moin cma' then 'Costa Rica'
            when destination = 'puerto quetzal' then 'Guatemala'
            when destination = 'qasr ahmed {misurata}' then 'Libya'
            when destination = 'qingdao' then 'China'
            when destination = 'rades' then 'Tunisia'
            when destination = 'ravenna' then 'Italy'
            when destination = 'riachos' then 'Portugal'
            when destination = 'riga' then 'Latvia'
            when destination = 'rio de janeiro' then 'Brazil'
            when destination = 'rodman' then 'Panama'
            when destination = 'rotterdam' then 'Netherlands'
            when destination = 'salerno' then 'Italy'
            when destination = 'san antonio' then 'Chile'
            when destination = 'san jose' then 'Guatemala'
            when destination = 'san juan' then 'Puerto Rico'
            when destination = 'san pedro sula' then 'Honduras'
            when destination = 'san salvador' then 'El Salvador'
            when destination = 'santa cruz de tenerife' then 'Tenerife'
            when destination = 'savannah georgia' then 'USA'
            when destination = 'seattle' then 'USA'
            when destination = 'setubal' then 'Portugal'
            when destination = 'shanghai' then 'China'
            when destination = 'shekou' then 'China'
            when destination = 'shidao' then 'China'
            when destination = 'shuaiba' then 'Kuwait'
            when destination = 'shuwaikh' then 'Kuwait'
            when destination = 'sines' then 'Portugal'
            when destination = 'singapore' then 'Singapore'
            when destination = 'sohar' then 'Oman'
            when destination = 'sokhna' then 'Egypt'
            when destination = 'sousse' then 'Tunisia'
            when destination = 'southampton' then 'UK'
            when destination = 'st. petersburg' then 'Russia'
            when destination = 'surabaya' then 'Java'
            when destination = 'taichung' then 'Taiwan'
            when destination = 'taipei' then 'Taiwan'
            when destination = 'tallinn' then 'Estonia'
            when destination = 'tanger med' then 'Gibraltar'
            when destination = 'tarragona' then 'Spain'
            when destination = 'tegucigalpa' then 'Honduras'
            when destination = 'thessaloniki' then 'Greece'
            when destination = 'tianjin' then 'China'
            when destination = 'tokyo' then 'Japan'
            when destination = 'toronto' then 'Canada'
            when destination = 'tripoli' then 'Lebanon'
            when destination = 'tunis' then 'Tunisia'
            when destination = 'vado ligure' then 'Italy'
            when destination = 'valencia' then 'Spain'
            when destination = 'vancouver' then 'Canada'
            when destination = 'venezia {venice}' then 'Italy'
            when destination = 'vigo' then 'Spain'
            when destination = 'vladivostok' then 'Russia'
            when destination = 'vlissingen flushing' then 'Belgium'
            when destination = 'wilmington' then 'USA'
            when destination = 'xingang' then 'China'
            when destination = 'yantai' then 'China'
            when destination = 'yantian' then 'China'
            when destination = 'yokohama' then 'Japan'
        else 'No Destination Recorded'
         end as destination_country
    from
        renamed   
)
select * from renamed_with_countries
