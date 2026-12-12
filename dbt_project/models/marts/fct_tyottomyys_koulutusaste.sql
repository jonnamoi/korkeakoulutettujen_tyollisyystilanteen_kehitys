with base as (

    select
        s.vuosi,
        e.koulutus,
        e.taso,
        e.jarjestys,
        sum(case when s.toiminta = 'Työlliset' then s.henkiloita end) as tyolliset,
        sum(case when s.toiminta = 'Työttömät' then s.henkiloita end) as tyottomat,
        sum(case when s.toiminta = 'Työvoima'  then s.henkiloita end) as tyovoima
    from {{ ref('stg_tyokay_115d') }} s
    join {{ ref('dim_education') }} e
        on s.koulutusaste_raw = e.koulutusaste_raw
    group by 1, 2, 3, 4

)

select
    *,
    round(tyottomat * 100.0 / tyovoima, 2) as tyottomyysaste
from base
