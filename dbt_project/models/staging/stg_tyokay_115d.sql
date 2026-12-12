with unpivoted as (

    select *
    from {{ source('raw', 'raw_tyokay_115d') }}
    unpivot (
        arvo for vuosi_raw in (
            columns(* exclude ("Pääasiallinen toiminta", "Koulutusaste", source_file, loaded_at))
        )
    )

)

select
    "Pääasiallinen toiminta"                                          as toiminta,
    "Koulutusaste"                                                    as koulutusaste_raw,
    cast(regexp_extract(vuosi_raw, '((19|20)[0-9]{2})', 1) as integer) as vuosi,
    try_cast(arvo as bigint)                                          as henkiloita,
    source_file,
    loaded_at
from unpivoted
