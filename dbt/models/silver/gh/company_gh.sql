select
  *
from
  {{ ref('company') }}
where
  industry = 'Global Health'
