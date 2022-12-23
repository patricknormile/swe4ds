select 
	`index`
    ,`Nombre_archivo` as `nombre_archivo`
    ,`Subido_por_` as `subido_por`
    ,`Fecha` as `fecha`
    ,`Hora` as `hora`
    ,`link`
    ,`section`
    ,`section_name`
    ,`client_name`
    ,`client`
    ,`claim`
    ,`save_path`
    ,`Monto` as `monto`
    ,`extension`
    ,`file_temp`
    ,`counter`
    ,`file_repeat`
    ,`file_final`
    ,`path_to_save`
	,concat('https://dbc-52ae8aa6-0ea9.cloud.databricks.com/files/', substr(path_to_save from 17 for length(path_to_save) - 16)) as  dbfs_link
from {{source('prod_bronze','arm_claims_document_links_raw')}} as a