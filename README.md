# Biodiversity inventories in Brazil

Versão em português: [README.pt-BR.md](README.pt-BR.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23680348.svg)](https://doi.org/10.5281/zenodo.23680348)

8,983 species occurrences from 839 sampling events, taken from the species tables of 48 open-access Brazilian publications, 1982 to 2025: fish, birds, mammals, bats, frogs and reptiles, insects, ticks, trees, herbs, aquatic and mangrove plants and seaweeds, from the Amazon, Cerrado, Caatinga, Pantanal, Atlantic Forest, Pampa and the coast, in 21 states and the Federal District. Each row is one taxon at one event exactly as printed, in Darwin Core terms, with the page and table it came from.

**Adding up counts? Use only the rows with `count_role` = `primary`.** The same survey is often printed in more than one table, and 2,301 rows repeat an observation that another row already holds.

These lists were printed as Embrapa leaflets, journal articles and dissertations and theses, and their records are not in GBIF. Each document was checked against GBIF before it was transcribed, and none of the 48 had the records of its survey there. This dataset makes them searchable and joinable with other occurrence data.

Part of [Paper Rerun](https://paper-rerun.github.io), in its Open Tables line. The work was done by AI agents on a home computer and reviewed by a human before publication.

## Versions

- **v3.0.0** (December 2026): 48 documents. Adds a third round of 20 documents (6,133 occurrences) and marks the repeats in all 48 (`count_role`, `repeats_occurrenceID`, `repeat_kind`, `repeat_note`). Adds decimal coordinates derived from the printed ones, reads more date formats, and carries the header of the column each value came from. The `occurrenceID` values of v2.0.0 did not change. In the old rows, 595 changed `eventDate`, 5 absences went from PreservedSpecimen to HumanObservation, 3 gained `code_meaning`, and 197 events gained decimal coordinates.
- **v2.0.0** (November 2026): 28 documents. Adds a round of 20 documents to the 8 of the pilot, all merged with schema 2.0. The new schema adds an ISO `eventDate` derived from the printed date, takes `basisOfRecord` from what each document prints about the fate of the material, and marks names left incomplete in print in `name_status`.
- **v1.0.0** (October 2026): pilot of 8 Embrapa publications, 1,152 occurrences.

## What is in it

| | |
|---|---|
| Publications | 48: 28 from Embrapa's open repositories (Alice and Infoteca-e) and 20 from the repositories of 15 universities, almost all dissertations and theses; 1982 to 2025 |
| Events | 839 (48 studies, 145 sites, 99 site campaigns, 142 campaigns, 235 points, 23 plots, 42 habitat units, 47 strata and 58 methods), in AC, AM, AP, BA, DF, GO, MA, MG, MS, MT, PA, PB, PE, PI, PR, RJ, RN, RO, RS, SC, SP and TO |
| Occurrences | 8,983 (7,661 present and 1,322 absent as printed; 7,584 HumanObservation, 1,398 PreservedSpecimen and 1 MachineObservation), 2,621 distinct names as printed |
| Repeats | 6,682 primary rows and 2,301 repeats, in 30 documents |

| Document | Group | Biome, state | Year | Events | Occurrences | Repeats |
|---|---|---|---:|---:|---:|---:|
| freydargas2014 | fish | Pantanal, MS | 2014 | 21 | 138 | 0 |
| nunes2009 (birds) | birds | Pantanal, MS | 2009 | 5 | 189 | 0 |
| bianconi2004 | bats | Atlantic Forest, PR | 2004 | 8 | 56 | 0 |
| camargo2009 | saturniid moths | Cerrado, RO and GO | 2009 | 13 | 95 | 0 |
| miranda1982 | amphibians and reptiles | Caatinga, PE | 1982 | 13 | 161 | 26 |
| calixto2014 | trees and shrubs | Caatinga, PE | 2014 | 3 | 106 | 52 |
| silva2009 | mammals and game birds | Amazon, AC | 2009 | 32 | 231 | 22 |
| sandel2000 | trees, palms and understory | Amazon, PA | 2000 | 10 | 176 | 0 |
| mai2010 | fish caught in coastal weirs | coast, PI | 2010 | 1 | 118 | 1 |
| queiroga2018 | fish of a vereda | Cerrado, MG | 2018 | 14 | 36 | 4 |
| winckler2011 | fish in rice fields | Pampa, RS | 2011 | 7 | 12 | 0 |
| mauricio2018 | birds | Pampa, RS | 2018 | 4 | 193 | 2 |
| carvalho2013 | waterbirds | Cerrado, MG | 2013 | 58 | 192 | 51 |
| silva2009b | mammals and birds | Amazon, AM | 2009 | 32 | 254 | 24 |
| dias2006 | mammals | Atlantic Forest, PR | 2006 | 3 | 50 | 1 |
| nunes2009 (mammals) | mammals | Atlantic Forest, MG | 2009 | 29 | 86 | 51 |
| silveira2010 | bats | Pantanal, MS | 2010 | 3 | 36 | 0 |
| gordo2003 | frogs | Pantanal, MS | 2003 | 1 | 19 | 0 |
| carosini2013 | leaf-litter frogs | Atlantic Forest, MG | 2013 | 17 | 84 | 0 |
| santos2019 | dung beetles | Amazon, AC | 2019 | 1 | 15 | 0 |
| rodrigues2010 | dung beetles | Pantanal, MS | 2010 | 5 | 35 | 2 |
| pereira2011 | butterflies | Cerrado, MG | 2011 | 1 | 27 | 0 |
| viana2020 | hawkmoths and saturniid moths | Cerrado, MG | 2020 | 16 | 130 | 0 |
| lopes2010 | bees and the plants they visit | Cerrado-Caatinga, PI | 2010 | 15 | 172 | 42 |
| vieira2002 | trees | Amazon, RO | 2002 | 1 | 70 | 0 |
| tourinho1998 | mangrove and associated plants | Amazon coast, PA | 1998 | 7 | 87 | 19 |
| pereira2012 | woody plants | Caatinga, PB | 2012 | 1 | 63 | 29 |
| rego2008 | stingless bees and their nest trees | Cerrado, MA | 2008 | 1 | 19 | 0 |
| torresan2011 | birds of a eucalyptus plantation | Cerrado, SP | 2011 | 2 | 54 | 0 |
| rosas2006 | medium and large mammals | Amazon, AC | 2006 | 16 | 240 | 94 |
| silva2009 (bark beetles) | bark beetles | Atlantic Forest, RJ | 2009 | 10 | 111 | 3 |
| cancado2008 | ticks and their hosts | Pantanal, MS | 2008 | 49 | 250 | 35 |
| queiroz2008 | trees and palms of the várzea | Amazon, AP | 2008 | 28 | 992 | 498 |
| silva2007 | bats | Caatinga, PE | 2007 | 58 | 1,202 | 592 |
| martins2007 | birds | Cerrado, GO and TO | 2007 | 73 | 924 | 85 |
| guerra2011 | grasshoppers | Cerrado, MT | 2011 | 5 | 135 | 2 |
| santos2009 | social wasps | Cerrado, BA | 2009 | 8 | 60 | 0 |
| reis2011 | stream fish | Amazon-Cerrado, MA | 2011 | 21 | 202 | 17 |
| paula2012 | frogs and toads | Cerrado, DF | 2012 | 39 | 456 | 228 |
| almeida2024 | fish and benthic invertebrates | Amazon, AM | 2024 | 13 | 154 | 25 |
| lirafilho2003 | lizards | Atlantic Forest, PE | 2003 | 49 | 134 | 18 |
| nascimento2025 | dragonflies and damselflies | Amazon-Cerrado, MA and TO | 2025 | 33 | 138 | 44 |
| viana2023 | orchid bees | Cerrado, MG | 2023 | 72 | 217 | 120 |
| barbosa2023 | herbs and subshrubs | Caatinga, PB | 2023 | 3 | 125 | 45 |
| araujo2024 | butterflies | Amazon, PA | 2024 | 1 | 35 | 0 |
| silva2006 | marine macroalgae | coast, RN | 2006 | 16 | 337 | 53 |
| kafer2013 | aquatic macrophytes | Pampa, RS | 2013 | 8 | 126 | 0 |
| braga2008 | reef fish | coast, SC | 2008 | 13 | 241 | 116 |

The two nunes2009 and the three silva2009 are different documents, told apart by `doc_id`.

Files:
- `data/event.csv`: one row per sampling event. Events nest through `parentEventID`, from the study down to sites, campaigns, points, plots, habitat units, strata or methods. A field the child event does not print is taken from the nearest parent that does, and `inherited` says from which; printed coordinates, effort and sample size are never passed down.
- `data/occurrence.csv`: one row per occurrence, with `doc_id`, `page` and `table_or_figure`. Its `eventID` points to the event row it belongs to.
- `data/sources.csv`: the 48 publications, with authors, record link, licence notice and the GBIF check that was run before transcription.
- `qa/decisions.csv`: every disagreement between the two independent transcriptions and every finding of the context check, and how it was settled against the PDF (9,967 decisions, with page).
- `qa/name_match.csv`: the distinct names, as printed, matched against the GBIF backbone: 2,629 name and kingdom pairs, 1,897 exact, 204 fuzzy, 520 only above species (280 of them printed with "sp.", "aff.", "cf." or "gr.") and 8 with no match. It is a check, not data; the dataset does not change with it.
- `qa/repeats_unsure.csv`: 46 groups of rows (149 in all) that may be the same observation, but the document does not settle it. None was linked within its group because of that doubt; 7 of them already repeat another row. The reason is given.
- `method/`: the schema (`schema.json`, built by `build_schema.py`), the comparison, merge and name-match scripts, the rule for repeats (`REPEATS.md`), and the checks of the schema and of the adjudicated files.

### Columns

Join the two data files on `eventID`. The event file uses the Darwin Core terms `eventID`, `parentEventID`, `eventType`, `verbatimLocality`, `municipality`, `stateProvince`, `verbatimCoordinates`, `verbatimEventDate`, `eventDate`, `habitat`, `samplingProtocol`, `samplingEffort` and `recordedBy`. The occurrence file uses `occurrenceID`, `eventID`, `basisOfRecord`, `eventDate`, `scientificName`, `identificationQualifier`, `family`, `order`, `vernacularName`, `occurrenceStatus`, `individualCount`, `organismQuantity` and `organismQuantityType`. Columns that Darwin Core has no term for keep our names (`value_as_printed`, `printed_code`, `code_meaning`, `record_origin`, `name_status`, `material_fate`, `source_inconsistency` and others) and are described in `method/schema.json`, except the ones the merge creates: `code_meaning` is the meaning of the code in the legend, `column_header_as_printed` is the header of the column the value came from, `column_header_meaning` is the meaning of that header, and those ending in `_source`, `_derivation` and `_eventID` say where a derived value came from.

### Repeated rows

One survey is often printed in several tables: a species list, counts per month, the same captures split by sex. All of them were transcribed, so adding everything up counts the same animal more than once. The counts in `individualCount` add up to 114,160 with the repeats and 86,764 without them.

- `count_role`: `primary` or `repeat`. The primary rows hold each observation once, as far as the document lets us know.
- `repeats_occurrenceID`: for a repeat, the primary rows that hold the same observation, separated by " | ".
- `repeat_kind`: `pooled` adds up or summarizes several primary rows (876 rows), `split` breaks a primary row into parts (814), `other_measure` gives the same observation in another measure or only as presence (450), and `same` is the same thing printed again (161).
- `repeat_note`: when the two prints disagree or do not cover exactly the same scope.

Same species at the same place is not enough: a row is a repeat only when the methods, captions or sums of the document support that it is the same field work. The same trees measured again in another year are a new observation. Diet items and parasites do not repeat the row of the animal. A primary row can also hold a percentage, a density or an absence, so check `value_kind` before adding.

Names and coordinates are kept exactly as printed. `scientificName` carries the authorship, the qualifier and any misspelling of the source; GBIF interprets it. `stateProvince` is also as printed, so it is "MG" in some documents and "Minas Gerais" in others. `verbatimEventDate` keeps the printed date. `eventDate` is an ISO date or interval derived from it, filled in 6,239 occurrences, and `eventDate_derivation` says how. An ambiguous printed date leaves `eventDate` empty. The printed coordinates stay in `verbatimCoordinates`. `decimalLatitude` and `decimalLongitude` are derived from them and cover 4,189 occurrences: in 1,500 the point belongs to the event itself, and in 2,689 to an event above it, at an unknown distance. `coordinate_derivation` says which.

`basisOfRecord` comes from `material_fate`, what the document prints about the material. Only `deposited_in_collection` becomes PreservedSpecimen; `released_or_observed`, `vouchers_not_tied_to_records` and `not_stated` become HumanObservation, and so does an event that does not print the fate. The 8 pilot documents lack that field, and their value comes from a per-document list in `merge.py`. An absence is always HumanObservation, and a camera trap is MachineObservation. `basisOfRecord_source` says which rule was used.

## How it was made

1. **Collection.** Agents harvested Embrapa's open repositories through OAI-PMH and searched the DSpace repositories of universities, read the record page and the PDF of each candidate and recorded each one not taken, with the reason. Only documents whose records are not in GBIF were taken: each candidate went through a dataset search by title, an occurrence search for 3 species of its own table in a box around the site (and in the printed years, where there are any) and a search for each author's surname in the same box, with every hit read by hand. The result of that check for each document is in `data/sources.csv`. The pilot read 40 candidates and took 8; the second round read 49 and took 20; the third took 20 more. The ICMBio and INPA repositories could not be reached in the first two.
2. **Two independent transcriptions.** Two agents per publication transcribed the events (place, date, coordinates, habitat, protocol, effort, collectors, fate of the material), an inventory of the tables and figures, and every species cell into a fixed schema, without seeing each other's work, copying names, dates and numbers exactly as printed.
3. **Comparison and adjudication.** A script paired the two transcriptions event by event and record by record and listed every disagreement and every entry present in only one of them. Each one was settled by checking the PDF, with the page as evidence. From the second round on, each document also got a separate pass that checked the place, date and method of each table on its own, to catch context errors that both transcriptions make together.
4. **Name check.** The distinct names were sent as printed to the GBIF species match, with the kingdom of each table. Morphospecies ("Ataenius sp.1") are sent as the genus alone, since a fuzzy match would otherwise pick a real species by its letters. Nothing in the dataset was changed by it.
5. **Full reread (third round).** Other agents, blind to the earlier steps, read all 6,133 records of the round again from the PDF. This gave 508 corrections in 16 documents, most of them information on the page that the table had lost.
6. **Repeats.** Two agents per document marked the repeats without seeing each other's work. They agreed on 7,878 of the 8,983 rows (87.7%), and 753 of the 1,105 differences came from one unclear rule in a single document (queiroz2008). A third agent settled the differences on the page. Then other agents reviewed the 30 documents with repeats and a few without, and found 2 wrong rows, now fixed.

## How accurate it is

- **Blind reread (November 2026):** a third reader, blind to the published data, read 100 random records of v2.0.0 again from the PDF: none of them had an error. Across the 13 Open Tables datasets (1,297 records) the rate was 1.5 value errors and 10 context errors per 1,000 records, and no number was misread ([details](https://github.com/paper-rerun/paper-rerun/blob/main/measurements/blind-reread-2026-11.md)).
- **Third round:** before adjudication, one transcription alone was fully correct on 91.6% of the records and the other on 93.4%. No letter or digit was misread, as far as the comparison, the adjudication and the reread show. In 46 cases, in 15 documents, both agreed on the same context error, and these were fixed. All agents are the same model, so an error it tends to repeat may have passed.
- **Names and numbers (v2.0.0):** across the 2,839 paired records, no letter of a name was misread in either transcription. One digit was misread once, in the pilot (miranda1982 Fig. 13, "0,18" read as "0,16"), and corrected. The fuzzy matches against GBIF are spellings of the source (*Anisostremus* for *Anisotremus*, *Goupia glaba*), which both transcriptions read the same way.
- **Whole records (v2.0.0):** counting the records each one left out, one transcription alone was fully correct on 81.2% of the round's records and the other on 92.0% (98.5% and 77.8% in the pilot). Almost all errors come from one rule missed across a whole document, such as a cut column header, a code legend copied into the record or a derived metric taken for a count. Without those, both are near 94% in the round. All disagreements were settled against the PDF, so the dataset does not depend on either transcription alone.
- **Context errors (v2.0.0):** in the round, 12 cases in 9 documents had both transcriptions agree on the wrong event, method or habitat for a block of records (459 occurrences). The context pass caught them and 11 were fixed. The one left: the 12 trees of the lopes2010 site descriptions inherit the bee sampling protocol of their study event, because the schema used for them could not block that inheritance.
- **Known limits:**
  - 4,794 occurrences have no decimal coordinates: the document prints none, prints a range instead of a point (sandel2000 and silva2006, for example) or an impossible value, or gives points only for the events below that of the row.
  - `eventDate` is empty in 2,744 occurrences, because the document prints no date (960), or prints an ambiguous one or a form the merge does not read, such as a list of separate dates (1,784).
  - 106 occurrences have `name_status` `incomplete_in_print`: the line prints no species name, or the name is abbreviated or illegible.
  - 41 records of nunes2009 (birds) mix the authors' field observations with cited literature: `record_origin` is `mixed`, and the source of each is in `printed_code` and `code_meaning`. From the round on, a cell that joins sources gives one record per source.
  - nunes2009 (birds) is a cut: only pages 11 to 13 of its species list are used.
  - miranda1982 is a scan without a usable text layer. It was read from the rendered page, and the checks for copied text and for a rights notice could not run on it.

The dataset is not published in GBIF for now.

## Licence and citation

- The dataset (the CSV files, schema and scripts) is released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please cite the original publications listed in `data/sources.csv` as well as this dataset. Each row also carries its source in `bibliographicCitation` and the licence notice of that source in `license`.
- The publications are not redistributed. Embrapa's repositories show a CC BY-NC-ND 4.0 notice on every record page, not an item licence, and several Embrapa leaflets print "Todos os direitos reservados" (all rights reserved). Journal articles keep their own terms. Of the 20 university documents, 15 carry only "Acesso Aberto" (open access), with no Creative Commons licence, braga2008 shows no notice at all, and the other 4 show a Creative Commons licence. Only occurrences, which are facts, and short citations are used here.

Errors or missing records: please [open an issue](https://github.com/paper-rerun/biodiversity-inventories-br/issues).

## How this dataset was made

This dataset was built by AI agents (Claude, by Anthropic) on a home computer and reviewed by a human before publication. No value was estimated or typed by hand: each one was transcribed from the source PDF twice, independently, and every disagreement was checked against the page. The method and scripts are in `method/`. How the wider project works: https://github.com/paper-rerun/paper-rerun/blob/main/METHOD.md

Contact: Filipe Tessaro, via issues on this repository.
