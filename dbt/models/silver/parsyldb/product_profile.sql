with profiles as (
  select
    {#/*
     Because there are no tables that reference the original `id` column, we
     use the `profile_id` column from the original table as `id`, and we drop
     the original `id` from the projection.
    */#}
    {{dbt_utils.star(
      from=source('prod_bronze', 'product_profile__history'),
      except=["id", "profile_id", "__as_of", "__until"]
    )}},
    profile_id AS id,
    profile : humidityInterval humidity_interval,
    profile : lightInterval light_interval,
    profile : temperatureInterval temperature_interval,

    profile : thresholds[0].id id_lower,
    (profile : thresholds[0].duration)::int duration_lower,
    case (profile : thresholds[0].duration_type)::smallint
      when 0 then 'Cumulative'
      else 'Continuous'
    end duration_type_lower,
    (profile : thresholds[0].polarity)::boolean polarity_lower,
    (profile : thresholds[0].trigger)::boolean trigger_lower,
    profile : thresholds[0].type type_lower,
    (profile : thresholds[0].value)::float value_lower,

    profile : thresholds[1].id id_middle,
    (profile : thresholds[1].duration)::int duration_middle,
    case (profile : thresholds[1].duration_type)::smallint
      when 0 then 'Cumulative'
      else 'Continuous'
    end duration_type_middle,
    (profile : thresholds[1].polarity)::boolean polarity_middle,
    (profile : thresholds[1].trigger)::boolean trigger_middle,
    profile : thresholds[1].type type_middle,
    (profile : thresholds[1].value)::float value_middle,

    profile : thresholds[2].id id_upper,
    (profile : thresholds[2].duration)::int duration_upper,
    case (profile : thresholds[2].duration_type)::smallint
      when 0 then 'Cumulative'
      else 'Continuous'
    end duration_type_upper,
    (profile : thresholds[2].polarity)::boolean polarity_upper,
    (profile : thresholds[2].trigger)::boolean trigger_upper,
    profile : thresholds[2].type type_upper,
    (profile : thresholds[2].value)::float value_upper
  from
    {{ source('prod_bronze', 'product_profile__history') }}
  where
    __until is null
    and name not like '%Test%'
    and name not like '%Demo%'
    and name not like '%Parsyl%'
    and name not like '%Log Tag%'
    and name not like '%Training%'
    and name not like '%Sydney%'
    and name not like '%Puppy%'
    and name not like '%Souley%'
    and name not like '%Trek Pro Asset Video%'
    and name not like '%user%'
    and name not like '%Tab (5%'
    and name not like '%Type%'
    and name not like '%Office Shipments%'
    and name not like '%Shipments Quick Start%'
    and name not like '%Thermostat%'
    and name not like '%Gumdrops%'
    and name not like '%Profile tester%'
    and name not like '%No start%'
    and name not like '%No thresholds%'
    and name not like '%Every 30%'
    and name not like '%Data%'
    and name not like '%30 Seconds%'
    and name not like '%Acclimation%'
    and name not like '%Delete%'
    and name not like '%GPS%'
    and name not like '%Impact%'
    and name not like '%Fast%'
    and name not like '%Real Time%'
    and name not like '%Production%'
    and name not like '%Temperature (10s)%'
    and name not like '%Sensitive Machinery%'
    and name not like '%Power Supply%'
    and name not like '%White Tale%'
    and name not like '%General One%'
    and name not like '%christa%'
    and name not like '%No Thresholds%'
    and name not like '%Pro Calibration%'
    and name not like '%Dock%'
    and name not like '%Basic%'
    and name not like '%Terrarium%'
    and name not like '%Trade%'
    and name != 'V'
    and name not like '%Status%'
    and name not like '%Cream%'
    and name != 'Fruits and vegetables'
),
final as (
select
*,
case
  when name like '%Frozen%' or name like '%frozen%' or name like '%Freezer%' or name like '%FROZEN%' then 'frozen'
  when name like '%Fresh%' or name like '%fresh%' then 'fresh'
  when name like '%Vacc%' or name like '%vacc%' or name like '%VACC%' then 'vaccine'
  when name like '%Live%' or name like '%live%' then 'live'
  when name like '%Beer%' then 'fresh' --again i'd say it's a safe assumption that beer is always refrigerated.
  when name like '%Coffee%' then 'ambient' --if research serves, coffee is more sensitive to humidity than temp.
  when name like '%Cocoa%' then 'ambient' --i'd say it's pretty reliable that cocoa is stored at ambient temps.
  when name like '%Surgical%' then 'ambient' --surgical equipment storage is ambient, more concerned about humidity and shock.
  when name like '%Avocados%' then 'fresh'
  when name like '%Bed Nets%' then 'ambient'
  when name like '%Cold Room%' then 'fresh' --cold rooms look in between freezer and fridge temps.
  when name like '%Cooler%' then 'fresh'
  when name like '%Dry Storage%' then 'ambient'
  when name like '%Room Temp%' then 'ambient'
  when name like '%HPV%' then 'vaccine'
  when name like '%Niceland%' then 'fresh'
  when name like '%Mason%' then 'fresh'
  when type_lower = 'temperature' and type_middle = 'temperature' and value_lower <= 0 and value_middle <= 0 then 'frozen' --general profile for subzero temps
  when type_lower = 'temperature' and type_middle = 'temperature' and value_lower between 0 and 15 and value_middle between 0 and 15 then 'fresh' --general profile for colder things that don't have temp values at ambient.
  when type_lower = 'temperature' and type_middle = 'temperature' and value_lower = 20 and value_middle = 2 then 'fresh' --general 2-20C profile, not quite frozen and not quite ambient.
  when type_upper = 'temperature' and value_upper = 0 then 'fresh' --catches honey smoked salmon at a not-quite-frozen temp.
  when type_lower = 'temperature' and type_middle = 'temperature' and value_lower >= 15 and value_middle >= 15 and value_upper >= 15 then 'ambient' --catching all temp thresholds that are at or above ambient
  when type_lower = 'temperature' and type_middle = 'temperature' and type_upper is null and value_lower > 20 and value_middle > 20 then 'ambient' --catches wine configured somewhat differently with no upper threshold.
  when type_lower = 'temperature' and value_lower < 0 and type_middle is null and type_upper is null then 'frozen' --handful of entries that are pretty clearly for frozen things bc only temp threshold value is negative but there's not multiple temp values.
  when type_lower = 'temperature' and value_lower > 20 and type_middle = 'temperature' and value_middle > 0 then 'ambient'
  when type_lower = 'temperature' and value_lower = 20 and type_middle = 'temperature' and value_middle = 5 then 'fresh' --fruit and veg profiles that are not quite ambient but not as consistently entered as the other fresh ones.
  when type_lower = 'temperature' and type_middle = 'temperature' and value_lower > 20 and value_middle > 20 then 'ambient'
  when type_lower = 'temperature' and type_middle = 'temperature' and value_lower = 35 and value_middle = 5 then 'fresh' --range is enough in the fresh range (this is a general 5-35 C profile) i think.
  when type_lower = 'temperature' and type_middle = 'temperature' and value_lower = 25 and value_middle = 8 then 'fresh' --generic 8-25 model, not quite frozen/ambient.
  when type_lower = 'temperature' and value_lower <= 20 and type_middle is null then 'fresh' --catches low-specificity fruit/veg entries, white tale warehouse, trout, and lobsta.
  when type_lower = 'temperature' and type_middle = 'temperature' and type_upper = 'temperature' and value_lower < 10 and value_middle < 20 and value_upper <= 10 then 'fresh' --catches weird wine profile.
else 'no profile recorded'
end profile_type
from
  profiles
where
  id_lower is not null)

select * from final
