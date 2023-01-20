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
    (profile : thresholds[0].duration)::bigint duration_lower,
    case (profile : thresholds[0].duration_type)::smallint
      when 0 then 'Cumulative'
      else 'Continuous'
    end duration_type_lower,
    (profile : thresholds[0].polarity)::boolean polarity_lower,
    (profile : thresholds[0].trigger)::boolean trigger_lower,
    profile : thresholds[0].type type_lower,
    (profile : thresholds[0].value)::float value_lower,

    profile : thresholds[1].id id_middle,
    (profile : thresholds[1].duration)::bigint duration_middle,
    case (profile : thresholds[1].duration_type)::smallint
      when 0 then 'Cumulative'
      else 'Continuous'
    end duration_type_middle,
    (profile : thresholds[1].polarity)::boolean polarity_middle,
    (profile : thresholds[1].trigger)::boolean trigger_middle,
    profile : thresholds[1].type type_middle,
    (profile : thresholds[1].value)::float value_middle,

    profile : thresholds[2].id id_upper,
    (profile : thresholds[2].duration)::bigint duration_upper,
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
    -- Known invalid record. The profile_id associated with this id is also associated
    -- with 32a01666-e851-11e8-8a92-1b6e4e6e2675, which appears to be the valid record.
    -- Other than these two records, profile_id appears to be unique.
    and id <> '70f3300e-143b-11e9-b084-9772eef6bc75'
)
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
  when name like '%15%25%' then 'ambient'
  when name like '%5%35%' then 'fresh'
  when name like '%-10%5 F' then 'frozen'
  when name like '%-10%C%2'then 'fresh'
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
  when
      name like '%Test%'
      or name like '%Demo%'
      or name like '%Parsyl%'
      or name like '%Log Tag%'
      or name like '%Training%'
      or name like '%Sydney%'
      or name like '%Puppy%'
      or name like '%Souley%'
      or name like '%Trek Pro Asset Video%'
      or name like '%user%'
      or name like '%Tab (5%'
      or name like '%Type%'
      or name like '%Office Shipments%'
      or name like '%Shipments Quick Start%'
      or name like '%Thermostat%'
      or name like '%Gumdrops%'
      or name like '%Profile tester%'
      or name like '%No start%'
      or name like '%No thresholds%'
      or name like '%Every 30%'
      or name like '%Data%'
      or name like '%30 Seconds%'
      or name like '%Acclimation%'
      or name like '%Delete%'
      or name like '%GPS%'
      or name like '%Impact%'
      or name like '%Fast%'
      or name like '%Real Time%'
      or name like '%Production%'
      or name like '%Temperature (10s)%'
      or name like '%Sensitive Machinery%'
      or name like '%Power Supply%'
      or name like '%White Tale%'
      or name like '%General One%'
      or name like '%christa%'
      or name like '%No Thresholds%'
      or name like '%Pro Calibration%'
      or name like '%Dock%'
      or name like '%Basic%'
      or name like '%Terrarium%'
      or name like '%Trade%'
      or name = 'V'
      or name like '%Status%'
      or name like '%Cream%'
      or name = 'Fruits or vegetables'
      then 'test'
else null
end profile_type
from
  profiles
where
  id_lower is not null


