# korkeakoulutettujen_tyollisyystilanteen_kehitys

## Projektin tutkimuskysymys
- Miten korkeakoulutettujen työttömyys on kehittynyt 1987–2024 verrattuna muihin koulutusasteisiin?
- Eroavatko alempi ja ylempi korkeakouluaste toisistaan?
- Taustaa: Olen koulutukseltani valtiotietelijä, pääaineena yhteiskuntapolitiikka. Valitsin melko yksinkertaisen, koulutustani vastaavan aineiston tehtävään, jossa pääosassa on data engineer ja analytics engieer -osaaminen. 

## Lähdeaineisto
- Tilastokeskus, StatFin-tietokanta, aihealue `tyokay` (työssäkäynti)
- Taulu 115d: väestö alueen, pääasiallisen toiminnan, koulutusasteen, sukupuolen, iän ja vuoden mukaan, 1987–2024
- Haku PxWeb-rajapinnasta (`pxdata.stat.fi/PXWeb/api/v1/fi/StatFin/tyokay/115d.px`), ei API-avainta
- Mitattava arvo: väestö 31.12. (rekisteripohjainen tilanne vuoden viimeisenä päivänä)
- Haun rajaukset:
  - alue: koko maa (alue eliminoitu)
  - sukupuoli: yhteensä (eliminoitu)
  - ikä: 18–64-vuotiaat
  - kaikki vuodet, kaikki koulutusasteet ja kaikki pääasiallisen toiminnan luokat
- Lisenssi: --

### Aineistoon tutustuminen
- Tutkittu StatFin-taulut ja valittu taulu 115d, koska siinä on koulutusaste ristiin työllisyysaseman kanssa pitkällä aikasarjalla
- Rajapinnan toimintaan tutustuttu (metadata, koodit, kyselyn rakenne)
- Huomattu, että muuttujakoodit sisältävät luokituksen versiopäiväyksen (esim. `alue_28_20250101`), joten koodeja ei voi kovakoodata
- Huomattu, että kyselyn ikärajaus muuttaa CSV:n sarakkeiden nimet (ikäteksti tulee vuoden eteen)

### Eksploraatio notebookissa
- Haku, muunnos leveästä pitkään muotoon ja työttömyysasteen laskenta (työttömät / työvoima)
- Tarkistuslaskelmat: työvoima = työlliset + työttömät, koulutusasteiden summa = yhteensä [TARKISTA: tulokset]
- Kuvaajat: viivakuvaaja koulutusasteittain, hajontakuvio (ylempi korkeakoulu vs. toinen aste), boxplot [TARKISTA: mitkä ajettu]

### Datahaku skriptiksi
- Haku siirretty notebookista omaksi skriptiksi
- Kyselyn rakennus tehdään muuttujien tekstien perusteella, ei kovakoodatuilla koodeilla
- Uudelleenyritys kutsurajoituksen (429) ja palvelinvirheiden (500) varalta
- Virheiden tarkistus (`raise_for_status`) ja tyhjän vastauksen tarkistus
- Tallennus tiedostoon `data/raw/tyokay_115d_YYYYMMDD.csv`, jolloin saman päivän ajo korvaa saman tiedoston
- Raakadata ei mene versionhallintaan, koska sen voi hakea uudelleen

### Raw-kerros DuckDB:hen
- Uusin CSV ladataan tauluun `raw_tyokay_115d`
- Kaikki arvot ladataan tekstinä (`all_varchar`), koska raw-kerrosta ei muokata
- Lisätty jäljitettävyyssarakkeet: `source_file` ja `loaded_at`
- Idempotentti (`CREATE OR REPLACE`)
- Tulos: 50 riviä (10 toimintaluokkaa × 5 koulutusastetta, vuodet sarakkeina)

### dbt-projekti
- Projektirakenne `dbt_project/` (`dbt_project.yml`, `profiles.yml`, `models/`, `seeds/`, `tests/`)
- `dbt debug` läpi (yhteys DuckDB-tietokantaan toimii)
- Ratkaistu ongelma: konfiguraatiotiedostot olivat tyhjiä, koska ne jäivät tallentamatta
- Lähdemäärittely `models/staging/sources.yml`
- Staging-malli `stg_tyokay_115d`:
  - muuttaa vuosisarakkeet riveiksi (`unpivot`)
  - poimii vuoden sarakkeen nimestä
  - muuntaa arvot luvuiksi (`try_cast`)
  - säilyttää `source_file` ja `loaded_at`
  - tarkistettu: 1 900 riviä (10 × 5 × 38), vuodet 1987–2024, luvut täsmäävät notebookiin

### Versionhallinta
- `.gitignore`: `.venv/`, `*.duckdb`, `data/raw/*.csv`, dbt:n `logs/` ja `target/`, `.DS_Store`
- Periaate: repoon vain koodi ja asetukset, ei tuloksia eikä koneeseen sidottuja tiedostoja

## Tekemättä
- dbt-testit (`not_null`, arvoalueet, summatarkistus `Yhteensä` vs. osat, join ei pudota rivejä)
- Lähteen tuoreustarkistus (`source freshness`)
- dbt docs: kenttäkuvaukset ja lineage-kaavio
- GitHub Actions -automaatio (ajastettu ajo: haku → lataus → `dbt build`)
- Dashboard (Streamlit tai Looker Studio)
- Mahdollinen toinen lähde (Työvoimatutkimus) ja lähteiden vertailu

## Tunnetut rajoitteet
- Rekisteripohjainen vuosiluku (31.12.), ei kuvaa vuoden aikaista vaihtelua eikä ole vertailukelpoinen otantapohjaisen työvoimatutkimuksen kanssa
- Koulutusrakenne on muuttunut paljon 1987–2024: vuonna 1987 yli kolmasosalla (1,38 milj. / 3,16 milj.) ei ollut perusasteen jälkeistä tutkintoa tai tieto puuttui, joten ryhmien vertailu eri vuosina ei ole täysin yhteismitallista
- Luokka `0-14 -vuotiaat` on tyhjä (NULL), koska ikärajaus on 18–64
- Muuttujakoodien versiot vaihtuvat (päiväyksiä koodeissa), minkä vuoksi koodit haetaan tekstin perusteella
