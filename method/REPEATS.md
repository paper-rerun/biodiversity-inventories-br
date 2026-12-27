# Marking repeated records

One survey is often printed twice: a species list, then counts per month, then the same captures split by sex. Every printed
cell is a row of occurrence.csv, so adding the rows up counts the same animal more than once. Two columns settle it.

- `count_role`: `primary` or `repeat`. The primary rows of a document hold each observation once.
- `repeats_occurrenceID`: for a repeat, the primary rows that hold the same observations, separated by " | ".
- `repeat_kind`: `same`, `pooled`, `split` or `other_measure`.
- `repeat_note`: only when the two prints disagree or do not cover exactly the same scope.

## Rules

1. SAME OBSERVATION, NOT SAME SPECIES. A repeat restates observations that another row already holds: the same animals, plants,
   colonies or plot tally, from the same field work. Same species at the same place is not enough. The document has to support it:
   the methods, the captions, the sums, or two tables drawn from the same campaign. A new visit, a remeasurement of the same trees
   in another year, another method with its own effort, or another site is a new observation, and both rows are primary.
2. CHOOSE THE PRIMARY BY TABLE, NOT ROW BY ROW. For each group of tables (or column blocks) that print the same survey, the primary
   is the one whose rows sit on the most specific events (place and date); on a tie, the one that prints counts of individuals; then
   another quantity; then presence only; then the earliest page. A split by something that is not place, date or method (sex, life
   stage, weight class, reproductive state, height stratum of the trees of one plot) never wins over the table that does not split,
   even when the dataset holds the parts as events. An event is more specific only when it is not wider in place or method: a list by
   year that pools nets, sightings and sound loses to the net counts of the whole period.
3. NOTHING IS LOST. A row of the other table whose observation is in no primary row stays primary (a species that only the list has).
   A row that covers primary rows and something more is still a repeat, and repeat_note says what it adds.
4. KIND, from the repeat's side. same: same taxon and measure, one single primary row holds all of it (also a total where only one month or
   place had captures). pooled: it adds up or summarizes several primary
   rows (months into a year, species into a family, sites into the study). split: it breaks a primary row into parts. other_measure:
   the same observation in another measure, or as presence only, or in a list. If pooled and other_measure both fit, use pooled. A repeat with one single primary row is never pooled,
   unless that row covers only part of what the repeat adds up.
5. LINKS GO TO PRIMARY ROWS, never to another repeat, always in the same document. List every primary row it restates, and no other.
6. ABSENCE. An absent row repeats only absent rows (no captures in the year = no captures in each month). A present row repeats only
   present rows.
7. OTHER SUBJECTS ARE NOT REPEATS. A plant eaten, a parasite, a prey item or a host does not repeat the row of the animal, even in
   the same table. A cited or collection record repeats only the same cited or collection record.
8. TWO ROWS OF ONE TABLE can repeat each other too, when the table prints an "all sites" or "n" column next to the parts.
   A name printed abbreviated, misspelled or with a different author is the same taxon when the document shows it.
9. IN DOUBT, PRIMARY. If the document does not settle whether two rows are the same observation, both stay primary and the pair goes to
   `unsure`, with the reason.
10. VALUES THAT DISAGREE do not undo a repeat: same survey, different number, repeat_note says both numbers.
