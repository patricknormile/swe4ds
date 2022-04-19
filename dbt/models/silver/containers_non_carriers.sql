--this table pulls all info from the container table for containers NOT classified as carriers (vaccine carriers), so this will have fridges, freezers, etc.
select
    *
from
    {{ref('container')}}
where
    type_normalized != 'carrier'
    