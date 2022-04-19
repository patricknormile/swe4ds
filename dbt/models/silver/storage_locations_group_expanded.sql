/* Discuss with the boys and whoever else--is there a way we can rename the bronze table? 
I really don't like the name group--it's not descriptive and not helpful as to what is in this table. 
I've renamed it 'storage_locations_group_expanded', because that at least refers to the storage hierarchy information it
contains, and the state hierarchy info it contains.*/
select
    * except(properties, __as_of, __until),
    properties:type::string type
from
    {{ source(env_schema('bronze'), 'group__history') }}
where
    __until is null
