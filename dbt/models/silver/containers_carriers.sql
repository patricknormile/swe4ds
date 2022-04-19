--this table pulls all contaienr info for containers classified as 'carriers-aka vaccine carriers'
select
    *
from
    {{ref('container')}}
where
    type_normalized = 'carrier'
    
    