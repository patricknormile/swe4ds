select
    * except(profile,__as_of, __until),
  profile : thresholds[0].id id_lower,
  profile : thresholds[0].duration duration_lower,
  profile : thresholds[0].polarity polarity_lower,
  profile : thresholds[0].trigger trigger_lower,
  profile : thresholds[0].type type_lower,
  profile : thresholds[0].value value_lower,
  profile : thresholds[1].id id_middle,
  profile : thresholds[1].duration duration_middle,
  profile : thresholds[1].polarity polarity_middle,
  profile : thresholds[1].trigger trigger_middle,
  profile : thresholds[1].type type_middle,
  profile : thresholds[1].value value_middle,
  profile : thresholds[2].id id_upper,
  profile : thresholds[2].duration duration_upper,
  profile : thresholds[2].polarity polarity_upper,
  profile : thresholds[2].trigger trigger_upper,
  profile : thresholds[2].type type_upper,
  profile : thresholds[2].value value_upper
from
    {{ source(env_schema('bronze'), 'product_profile__history') }}
where
    __until is null

