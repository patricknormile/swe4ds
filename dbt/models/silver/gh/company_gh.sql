select
  {{dbt_utils.star(from=ref('company'), except=["market"])}}
from
  {{ ref('company') }}
where
  market = 'Global Health'
