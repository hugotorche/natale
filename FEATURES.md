# natale — feature log

The journal starts with the sample page. There is no earlier release to reconstruct.

## Checked, not shipped

### South America and East Asia, 23 December 2026

Nothing was added to the page that day. No official file was a full national newborn series, or a top of at least 50, over more than one year. China, Taiwan, Mongolia, North Korea, Argentina, Uruguay, Colombia, Ecuador, Peru, Paraguay, and Bolivia stayed off. Venezuela, Guyana, Suriname, and French Guiana were not found as that file. The reasons are in `BACKLOG.md`. On 24 December the South America and Asia bar became a top 10 or a top 20 over more than five years. Chile and South Korea are recorded under Shipped.

## Shipped

### Names close to favourites

- **Date:** 2027-01-01
- **Status:** shipped
- **Commit:** `011374f`
- **Shipped:** Under Favourites on Names, Close shows a short row of first names from the selected country that sit near the saved favourites. A suggestion opens on Names and can be starred with one tap. Each chip says why, in a few words, such as same style as Emma or similar spelling. There is no Close row when nothing is saved. The work stays in the browser.
- **Limits:** Close keeps the sex of the favourite, even in All. A spelling that matches a favourite once accents and case are folded is left out. The list ranks mainly names of the same stock or listed origin, with a similar share and trend, and still in use. One or two similar spellings may appear when they are reasonably common. C and K count as a close spelling. Japan and South Korea also compare a reading already kept for that spelling. A top or a floor is not every birth. A name left out of that list is absent.

### Favourites saved in the browser

- **Date:** 2026-12-31
- **Status:** shipped
- **Commit:** `582975a`
- **Shipped:** On Names, a star saves a first name as a favourite from the top of the year, from a chosen name, and from Compare. Across countries has the same star on a result and on a lookup. The compact Favourites list opens a saved name on the Names tab. When a name is already open, Compare on another favourite from that same register draws the pair. The list is kept in the browser. A reload keeps it. There is no account.
- **Limits:** Favourites stay on that browser. If the browser blocks storage, the list lasts for the open page only. Compare stays within one register. A name left out of the latest published list is absent.

### Floating back to top on a phone

- **Date:** 2026-12-29
- **Status:** shipped
- **Commit:** `27753a0`
- **Shipped:** On a phone, the Back to ranking links are gone. A floating up-arrow sits at the bottom of the viewport after the visitor has scrolled down, and it returns to the top of the page. Choosing a register from the map or the ranking on Origins or Names still scrolls to that country’s section. Desktop is unchanged.
- **Limits:** The arrow stays hidden at the top of the page. A reduced-motion preference skips the smooth scroll.

### Mobile jump to the chosen country

- **Date:** 2026-12-29
- **Status:** shipped
- **Commit:** `b80b31a`
- **Shipped:** On a phone, choosing a register from the map or the ranking on Origins or Names scrolls to that country’s section. The first load stays at the top. Desktop is unchanged.
- **Limits:** Sources keeps the stacked page. A reduced-motion preference skips the smooth scroll. A later change replaced Back to ranking with a floating back-to-top arrow.

### Across countries shows one score per country

- **Date:** 2026-12-29
- **Status:** shipped
- **Commit:** `ad7d89e`
- **Shipped:** Each Across countries row shows the compatibility score and one score per chosen country, each with a % sign. Lookup shows the same scores. A country that does not print the name is marked absent. The sex label stays in All. The ranking is unchanged.
- **Limits:** A country’s score uses that name’s share of the published list in its last printed year, and how close that year is to the register’s latest year. A top or a floor is not every birth.

### Across countries keeps full matches first

- **Date:** 2026-12-29
- **Status:** shipped
- **Commit:** `6be43ce`
- **Shipped:** Across countries lists every name present in all chosen countries before a name missing from one. In All, a match stays within girls or within boys. The label is the spelling or reading printed for the most chosen countries, so Ren stays Ren. The list shows the first 40 names.
- **Limits:** A name missing from one chosen country can still appear, after the full matches. A top or a floor is not every birth.

### Across countries score and Japanese readings

- **Date:** 2026-12-29
- **Status:** shipped
- **Commit:** `2b74c6c`
- **Shipped:** Across countries ranks shared names by a score from presence, the share of each published list, and the last printed year. A name missing from one chosen country can still appear, with a lower score. Japan uses a sourced reading for Across countries only. L and R meet between a Japanese reading and a Latin spelling. The Names tab still shows the first reading printed beside the kanji.
- **Limits:** 523 of the 877 Japanese history rows have a reading used for that sex. A reading comes from the Meiji Yasuda survey or from JMnedict, and only when that source gives one or two readings. A longer dictionary list stays unread. South Korea already has a reading for all 94 history rows. A top or a floor is not every birth.

### Names across the covered years

- **Date:** 2026-12-29
- **Status:** shipped
- **Commit:** `e7c95c8`
- **Shipped:** Across countries keeps every first name printed at least once in a register’s covered years. A name counts for a country if that register printed it in any of those years. A share is shown only when the name is still in the latest year. The ranking, This country, Compare, and Origins stay on the latest roster and the tracks of names still printed in that latest year. A later change shows the compatibility scores on each closed row, as percentages. The years sit beside the name in lookup and in an opened row.
- **Limits:** A top or a floor is not every birth. A missing year is not zero. A Japanese name with no printed reading stays in kanji. Denmark, Finland, Poland, Brazil, and the United States now have a covered-year history. The Netherlands still uses the latest roster: the official 2021 boys’ and girls’ files are empty, and the 2021 archive pages do not publish the list. Brazil’s 2025 top still matches the roster. The portal’s 2020 total is 660,259, three above the pinned 660,256, and the 2024 total is 608,436, two above the pinned 608,434. The history uses that current portal reading. The ranking, roster, and tracks stay on the earlier snapshot.

### Compare two names

- **Date:** 2026-12-29
- **Status:** shipped
- **Commit:** `341ec61`
- **Shipped:** On Names, after a name is chosen, Compare draws a second name on the same chart. The first line stays gold. The second is holly and dashed. Both names are labelled. A year that leaves a name out is a gap, not zero. The tooltip shows a dash for that year.
- **Limits:** Both names come from the latest published list of that register. A top or a floor is not every birth. The hash does not carry the pair.

### Names across countries

- **Date:** 2026-12-27
- **Status:** shipped
- **Commit:** `d7387a4`
- **Shipped:** On Names, Across countries lets a visitor choose two or more listed registers and see names that meet in every chosen latest list. Capitals and accents are folded. C and K count as a close spelling. Japan and South Korea also use the reading already kept for that spelling. France and Japan, 2025, share 14 names on that reading, including Yuna: France prints Yuna 365 and Yüna 90, and Japan prints 結菜, reading Yuna, 19. Ema meets えま and 咲茉. Luca is 330 children in France in 2025. Japan’s kanji best 100 does not print Luca in 2025, and the 2011–2025 tracks do not print it either. The page says the name is absent from that top 100, not zero. The country picker stays compact. The matching note stays collapsed.
- **Limits:** Each register keeps its own latest year. A top or a floor is not every birth. A Japanese name with no printed reading stays in kanji. The search does not invent a reading. Unlisted registers stay off. The newsletter stays pending.

### Name text beside the chart

- **Date:** 2026-12-26
- **Status:** shipped
- **Commit:** `610316b`
- **Shipped:** On Names, the name, its share, and the change sit in a narrow column. The chart sits to the right and keeps the whole line. On a narrow screen the text sits above the chart. A year label is left off when it would sit on the year before the last.
- **Limits:** The ranking stays on the left. Stock, how common, Suggest, and Look up stay above the name.

### Names year, and the whole line

- **Date:** 2026-12-26
- **Status:** shipped
- **Commit:** `ab9f012`
- **Shipped:** The Names year slider sits on its own row under the country and the switches. The page does not print the romaji gloss. A name with no printed reading stays in kanji. The name chart keeps the whole line, the baseline, and the year labels in the space left under the controls. The list label is the number of rows on the page, and those rows stay visible.
- **Limits:** The empty-roster sentence stays. Kanji, Hangul, and Romaji stay as switches. The count stays the original spelling.

### Fit, and a quieter year card

- **Date:** 2026-12-26
- **Status:** shipped
- **Commit:** `040207c`
- **Shipped:** Order by uses the same quiet words as All, Girls, and Boys. The legend stays on one row and scrolls sideways. Other foreign stays one figure, and the year card does not list the small origins inside it. On a desktop, Origins and Names fill the window and the page does not scroll. Sources may scroll. On a phone the page stacks and scrolls down, and it does not scroll sideways. The Names year slider sits to the right of the country name. Canada, Mexico, Australia, and the Philippines stay off. North America and South America stay two maps. The page still lists twenty-nine registers.
- **Limits:** Statistics Canada table 17-10-0147 returned a security check. The Alberta workbook is a province. Mexico’s birth file has no given-name column. Australia has no national office file, and a state top is not summed. The Philippines file in hand is a top 10. A combined America map would shrink every country in the short card.

### Map click and the United States

- **Date:** 2026-12-26
- **Status:** shipped
- **Commit:** `109819f`
- **Shipped:** A click on a lit country selects that register. The painted shape does not take the click. The hit area under it does. The map kicker stays the continent name. The United States is on North America, the Social Security national file of names given at least five times, 1880–2025, grade B, marked `≥5`. In 2025 traditional is 23.7, modern 76.2, foreign is 0.1, and local is 99.9. Mary, John, Emma, Noah, and Olivia are traditional. Liam, Mateo, and Sofia are modern. In 2024 Liam is 22,252 boys and 36 girls. Canada and Mexico stay dim. The page lists twenty-nine registers.
- **Limits:** The office zip returned 403. The counts are the national year files of the May 2026 release. The builder does not fetch them again. A state is not added. A territory is not added. These are card applications, not every birth. Names under five are absent. Canada’s national table was a security check. Mexico has no national counted name file in hand. Africa still stays off until five registers are listed.

### Map label

- **Date:** 2026-12-26
- **Status:** shipped
- **Commit:** `fa5f347`
- **Shipped:** The map kicker is the continent name again. The country stays the title under the map. The ranking name is monospace again, and the selected row has no gold bar. Turkey stays on Europe.
- **Limits:** The look shipped in `e3c636b` is undone. The Turkey file is unchanged.

### Turkey

- **Date:** 2026-12-26
- **Status:** shipped
- **Commit:** `e3c636b`
- **Shipped:** Turkey is the Turkish Statistical Institute’s national top 30 of each sex, 2018–2025, grade B, on Europe. In 2025 traditional is 59.5, modern 40.5, foreign is 0, and local is 100. Alparslan is 7,509 and Alya is 8,739. Europe lists a top 30 over more than five years. A top 20 stays off Europe. The ranking shows the country name in the text face, and the selected row has a gold bar. The map names the selected country.
- **Limits:** 2026 is not in the file. A province is not added. The living-name table is not used. The birth bulletin is not mixed in. Yusuf, Zeynep, Alparslan, Alya, and Defne are traditional. Göktuğ, Metehan, Miran, Gökçe, Umay, and Atlas are modern. Portugal, Germany, Luxembourg, Iceland, Bulgaria, Romania, the Czech Republic, and South Africa stay off. The page lists twenty-eight registers.

### Spelling sex, Korean romaji, and a top 20

- **Date:** 2026-12-26
- **Status:** shipped
- **Commit:** `4f10a58`
- **Shipped:** South America and Asia now list a top 20 over more than five years. A top 10 stays off those maps. Europe stays at a top 50. No listed country changed. South Korea can show Hangul or Romaji. Romaji is the Revised Romanization of the hangul spelling, and the count stays that spelling. Brazil and Argentina show Girls and Boys read from the spelling. All stays the published total. Helena is a girl and Miguel is a boy. Benjamin is a boy and Isabella is a girl. Bautista is a boy, Rosario is a girl, Cruz is a girl, and Noah, Denis, Jael, and Michel are boys. The once-only row stays on All.
- **Limits:** No older office year was added. Croatia’s annual top 50 starts in 2017, and the 2016 issue is a top 10. Finland’s workbooks are 2021–2025, and the decade pages are a living stock. Latvia’s comparable series starts in 2012, and the hundred-year tool is five-year ranks. Hungary’s newborn workbook starts with 2010 births. The Dutch file starts in 2017, and a 2017 press list is one quarter. Chile’s top 100 starts in 2018. Argentina’s frequency file is 2012–2024, and the decade app is a different stock. Brazil before 2015 is not this list, and 2026 is not closed. Japan’s 2010 PDF still cannot be read, so 2006–2009 stay off. South Korea’s family-registration statistics begin on 1 January 2008, and the earlier press figures do not match this file. Portugal, Germany, Luxembourg, Iceland, Bulgaria, Romania, the Czech Republic, and South Africa stay off. Africa still uses a top 10 and stays off until five registers are listed.

### Africa waits for five registers

- **Date:** 2026-12-25
- **Status:** shipped
- **Commit:** `64369ca`
- **Shipped:** The page lists twenty-seven registers. Africa stays off the header until five African registers are listed. South Africa’s file remains on disk and is no longer listed. A direct link says it is not in this sample and does not open the Africa map.
- **Limits:** Rwanda’s 2024 and 2025 vital-statistics tables print a top 20 with counts, and the table header says surname. Two years is not enough, and a surname is not the series. Tunisia’s 2021 and 2022 communiqué is ranks without an office headcount. Egypt’s published name figure is a stock of residents. Mauritius, Namibia, and Seychelles publish birth counts, not given names. Commercial lists were not used. Europe, South America, and Asia are unchanged.

### South Africa

- **Date:** 2026-12-25
- **Status:** shipped
- **Commit:** `8c9c9cd`
- **Shipped:** South Africa is Statistics South Africa’s national top 10 of first forenames, 2017–2024, grade B. Girls and boys are in the file. In 2024 traditional is 41.7, modern 58.3, foreign is 0, and local is 100. Africa is a fourth map. The other countries on it stay dim.
- **Limits:** 2025 was not opened. 2014–2016 counted a forename without saying first or middle, so those years stay out. A second forename, a surname, and a province are not added. The denominator is this top 10, not every birth. Philippines, Singapore, Hong Kong, Malaysia, Israel, and Morocco stay off. Europe stays at a top 50.

### Ecuador

- **Date:** 2026-12-25
- **Status:** shipped
- **Commit:** `a003fc2`
- **Shipped:** Ecuador is INEC’s file of first given names on birth inscriptions, 1900–2025, grade B. The dead stay in. The year is the inscription. In 2025 traditional is 2.2, modern 97.4, foreign 0.4, and local 99.6. The year card wraps each small foreign origin, and the chart redraws when the year changes.
- **Limits:** 2026 is not in the file. This is not every birth. From 1900 to 2024 the spelling is the legal name at the close of 2024. From 2025 it is the name as inscribed. Pedro had 38 inscriptions in 1900, so Pedro is modern. A canton is not added. China, Taiwan, Mongolia, and Uruguay stay off.

### Belgium

- **Date:** 2026-12-25
- **Status:** shipped
- **Commit:** `ff48c2c`
- **Shipped:** Belgium is Statbel’s national file of first names given to newborns, 1995–2025, grade A, marked `≥5`. The Belgique column is the series. Flanders, Wallonia, and Brussels are not added. In 2025 traditional is 33.1, modern 64.8, foreign 2.1, and local 97.9. Selecting a country scrolls that row into the ranking.
- **Limits:** 2026 is not in the file. A name given fewer than five times is absent. Mohamed stays traditional because he clears the 1995 bar. Noah and Liam are modern. The sheet for the whole span is not a year. China and Uruguay stay off.

### Argentina

- **Date:** 2026-12-24
- **Status:** shipped
- **Commit:** `300270e`
- **Shipped:** Argentina is the civil-registry frequency of given names, 2012–2024, grade B, marked `≥2`. The 24 provinces and Sin determinar are added once. In 2024 traditional is 83.8, modern 10.6, foreign 0.4, unclassified 5.2, and local 94.4. The page calls the counts given names. The once-only row stays unclassified and is labelled once-only spellings.
- **Limits:** China stays dim. The 2020 and 2021 national reports are a top 10 of ranks. In 2021 only 沐宸 (23,000) and 若汐 (18,000) have a headcount. No national counted file was found for 2022–2025. Uruguay stays off. The 2023 civil-registry news is one short list. The INE table is a stock of residents. Montevideo is one department. 2025 and 2026 are not in the Argentine file. A province is not added. The living-name stock is not used.

### Chile and South Korea

- **Date:** 2026-12-24
- **Status:** shipped
- **Commit:** `850c548`
- **Shipped:** Chile is the civil-registry top 100 of inscriptions by sex, 2018–2025, grade B. In 2025 traditional is 91.2, modern 8.8, foreign 0, and local 100. South Korea is the court’s top 20 of each sex, 2008–2025, grade B. In 2025 traditional is 16.0, modern 84.0, foreign 0, and local 100. South America and Asia list a top 10 or a top 20 when the file covers more than five years. Europe stays at a top 50.
- **Limits:** Argentina, China, and Uruguay stay off. The Argentine newborn file did not open, and the open CSVs are a living stock by province. China’s public reports are ranks, not a counted series of more than five years. Uruguay’s civil-registry list is not a multi-year top 20. 2026 stays off. The Korea row 기타 is not a name. A province is not added. Germany, Portugal, Iceland, Bulgaria, and Romania stay off.

### Quiet sex and script words

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `e5a93d6`
- **Shipped:** All, Girls, Boys, Kanji, and Romaji sit on the title line as quiet words. The chosen word is gold and underlined. On Names they sit beside the country name. Brazil shows Girls and Boys and leaves them quiet: the portal file has no sex split.
- **Limits:** the words do not invent a girls’ file or a boys’ file. Kanji and Romaji still appear only for Japan and China. The choice stays out of the hash.

### Name chart and Brazil's origins

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `f7a5e11`
- **Shipped:** The chart of a chosen name is a line on a grid, with a dashed cursor and a tooltip that follows the pointer and hides when it leaves. The plot is the ranking height, `min(306px, 34vh)`. Other foreign stays one line, and the tooltip and the year card name each origin under 0.2 with its leading spelling. Brazil reads a short foreign list before the 2020 bar. In 2025 traditional is 60.0, modern 10.8, foreign 29.2, local 70.8, shift −29.2.
- **Limits:** Helena, Miguel, Arthur, Alice, Theo, and Maria Cecilia stay in the local stock. Aurora stays modern. Switzerland stays 2000–2025. Brazil before 2015 stays out. Japan stays 2011–2025: the 2010 survey cannot be read, and the kanji best 100 has no foreign spelling. The Netherlands stay 2017–2025. Latvia stays 2012–2026. Poland stays 2000–2025. Croatia stays 2017–2025. Finland stays 2021–2025.

### Earlier years for Austria, Brazil, and Japan

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `f8aaacd`
- **Shipped:** Austria’s chart runs 1984–2025. 1984–2009 count Austrian citizens, and from 2010 the file counts every baby. The vintage bar stays on 2010, so Liam stays traditional. Brazil’s top 50 runs 2015–2025. The vintage bar stays on 2020. Japan’s kanji best 100 runs 2011–2025. The vintage bar stays on 2020, so 紬 and 翠 stay modern and 湊 stays traditional.
- **Limits:** nothing before 1984 in Austria. Brazil before 2015 is not a usable top and stays out. Japan’s 2010 PDF cannot be read, so 2006–2009 stay off. 2026 stays off for Brazil and Japan. Switzerland stays 2000–2025. In 2025 Austria is traditional 79.0 and Japan is traditional 75.0. Brazil’s 2025 shares are unchanged.

### Year on the name list

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `c6e028b`
- **Shipped:** On Names, Stock, how common, Suggest, and Look up sit to the right of the top 10. The year slider changes that top 10. An earlier year uses names still printed in the latest year.
- **Limits:** a name that has since disappeared is left out. France 1900 can miss one. The chart of a chosen name stays under those controls. A year that leaves the name out is not drawn as zero.

### Kanji or Romaji

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `30218cd`
- **Shipped:** Japan and China have a Kanji or Romaji control. Romaji is the first reading printed beside the kanji. A kana spelling is romanized from itself. The choice is not in the hash.
- **Limits:** the count stays the kanji spelling. The reading best-50 tables stay out. A name with no printed reading stays in kanji. 184 of the 235 spellings in Japan’s 2025 list have none. China has the control and no reading file. The Europe card stays 460×306.

### Brazil and Japan

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `3bcbbfa`
- **Shipped:** Brazil is the civil-registry portal’s national top 50, 2020–2025, grade B. Japan is Meiji Yasuda’s kanji best 100 of boys and of girls, 2020–2025, grade B. Asia is a third map. China stays dim.
- **Limits:** the Brazil file is the 23 December 2026 reading of the portal, not the 22 December 2025 press top 10. The portal prints no accent and no sex. 2015–2019 and 2026 stay out. Japan is the insurer’s customers, not the koseki. Readings stay off. The 2026 website list stays off. A state and a prefecture are not added. The Europe card stays 460×306, and the Europe drawing stays 438×269.

### Name pool

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `badf804`
- **Shipped:** Europe and South America sit in the header, after the title. The page lists a register when the pool is at least a top 50 and the file covers more than one year. Twenty registers stay. Germany, the Czech Republic, Portugal, Luxembourg, Iceland, Bulgaria, Romania, and Brazil stay on disk and leave the map and the ranking. South America stays on the switch. Nothing on that map is lit.
- **Limits:** a top 10 with several years, such as Germany, stays off. A single year stays off, including the Czech top 100. Finland’s top 50 for 2021–2025 stays. A direct link to a country that left the list says it is not in this sample. The Europe card stays 460×306, and the Europe drawing stays 438×269.

### Name chart

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `8347150`
- **Shipped:** The name chart fills the height of the top 10. A year slider replaces the sentence about the list. It moves the share line and a mark on the chart. Suggest and Look up sit on one row, and either one writes into the same name.
- **Limits:** the top 10 stays the latest published year. Earlier years in the file are not a full ranking. A year that leaves the name out is not drawn as zero.

### Name capitals

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `3d729d1`
- **Shipped:** A given name printed in capitals is shown with a capital on each word. Spain’s Sofia and Italy’s Leonardo are no longer all capitals. A space, a hyphen, or a slash starts a new word.
- **Limits:** a name that is already mixed keeps its spelling. Maria Cecília, Léo, and Mat(h)eo stay as printed. The stored file is unchanged, so a lookup still matches the published spelling.

### South America

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `67f46be`
- **Shipped:** The map card switches between Europe and South America. Brazil is the Arpen-Brasil top 10 released on 22 December 2025, grade C, marked `top 10`. Helena is 28,271, Ravi is 21,982, and Miguel is 21,654. The published top is 332,393. Maria Cecília is one name.
- **Limits:** the office file was not downloaded. The counts are the ones CNN Brasil and Metrópoles printed for that release. A later reading of the live portal is higher and is not mixed in. A state is not added. French Guiana is drawn and is not part of the Brazilian series. Argentina’s 2025 list stops on 1 December and stays off. Colombia stays off. North America is still not a map. The Europe card stays 460×306, and the Europe drawing stays the full width of that card.

### Top names beside the suggestion

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `387c9da`
- **Shipped:** On Names, the top 10 sits beside the suggestion. The list is only as wide as the rank, the name, and the share. On a narrow screen it stacks above the suggestion.
- **Limits:** the share is still of that file. A year that leaves the name out is not counted as zero. The map, the ranking, and Sources are unchanged.

### Bulgaria and Romania

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `689a3f8`
- **Shipped:** Bulgaria is the NSI newborn top 10 for 2025, grade B, marked `top 10`. Romania is the population-register top 10 for 2025 as reprinted, grade C, marked `top 10`. The counts are the ones those pages printed.
- **Limits:** the 2015 column on the Bulgarian sheet is not a 2015 top, and the living-stock page is not used. A Romanian compound stays one name. A rank, a living stock, and two reprints that disagree stay off. A missing count is not estimated.

### Origins, and a name's change

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `06c49df`
- **Shipped:** The first tab is Origins. Names shows the top 10 of the latest published year. Choosing a name shows its share and the change from the first year that prints it to the last.
- **Limits:** the change is a share of that file, not of every birth when the file is a top or a floor. A year that leaves the name out is not counted as zero. Ukraine stays off. OpenHeritage is a living-stock map for one place, not a newborn series. The ministry lists are still half-years by region.

### Luxembourg and Iceland

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `9d0feb1`
- **Shipped:** Luxembourg is the STATEC national top 5, 2024–2025, grade B, marked `top 5`. Iceland is the Registers Iceland sexed top 10 for 2025, grade B, marked `top 10`. The counts are the ones the offices printed.
- **Limits:** the nationality split in the Luxembourg brochure is not added. Names on the Icelandic count list that have no sex stay off. A rank, a living stock, and two reprints that disagree stay off. A missing count is not estimated. Belgium’s workbook is still a challenge page.

### Names

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `9a877b1`
- **Shipped:** Names is a third tab. It suggests one name from the latest published list of the selected register, and it shows the share of a typed name. The country stays the one on the map.
- **Limits:** the share is of that file, not of every birth when the file is a top or a floor. The suggestion is weighted by the published count inside the chosen band. Local stock is traditional, modern, and regional. It is not called harmony. No new country was added. Iceland, Turkey, Lithuania, and Russia stay off because the reprints do not agree. Canada and the United States stay off because the office files did not download, and the US reprints do not agree. There is no continent switch.

### Continuity detail

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `23cce2b`
- **Shipped:** On the chart, the line "2025 · opened 100.0% in 1900 · -7.2" sits to the right of the word Continuity. The percentage stays underneath.
- **Limits:** the sentence is the latest year, the opening share, and the shift. It is not a second figure.

### Portugal and the collection grade

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `42f7966`
- **Shipped:** Portugal is the IRN national top 20, 2017–2023, grade C, marked `top 20`. The office file did not download. The counts are a reprint of that top. The ranking shows the grade on every row. A is a complete annual register. B is an official list that is not complete. C was collected outside the office file.
- **Limits:** 2024, 2025, and 2026 stop in November and are left out. The published top is not every birth. Eleven registers stay A. Norway and the official tops are B.

### A wider map

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `7474600`
- **Shipped:** The Europe drawing uses the full width of the card. The card height stays the short card. The ranking has no Unclassified column. Finland’s mark is `top 50`.
- **Limits:** the Finnish file is still only the Finnish-speaking first names. The sources text still says so. The chart can still draw the unclassified line when a year is above zero.

### Croatia

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `a7197b0`
- **Shipped:** Croatia is the ministry’s annual national top 50 of names given to newborns, 2017–2025, confidence A, marked `top 50`. The 2016 issue is a top 10 and is left out. A quarterly issue and the 2026 half-year are not used. A county is not added. The all-birth total above the name table is not the denominator.
- **Limits:** the file is not every birth. Sofia and Sofija stay separate spellings. Ema is in the top. Emma is not. This top has no foreign name, so the local share stays 100. Belgium’s national workbook is still a challenge page. Greece publishes birth counts and a census stock, not a newborn name series.

### The sources text

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `230c1eb`
- **Shipped:** On the Sources tab the method uses the full width of the shell. The source links sit on one wrapping row above the text, so the paragraphs are shorter.
- **Limits:** the every-year table still sits below the method, closed until it is opened.

### The short map, and the Czech Republic

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `a2cafc6`
- **Shipped:** The Czech Republic is the statistical office’s national top 100 of children born in 2025, confidence A, marked `top 100`. A tie at the last place is kept. The row Nezjištěno stays unclassified. The kraj file is not added. The 2022–2024 workbooks are ranks without a count and are not on the chart. The Europe card is `min(306px, 34vh)` tall again, and the drawing fills it. The ranking is the same height and shows about ten countries, then scrolls. The year slider stays 260px wide. The year detail still shows about six bands and scrolls. Legend chips stay wrapped.
- **Limits:** the Czech file is one year, and it is not every birth. Belgium’s national workbook is still a challenge page. Ukraine’s lists are by region and by half-year, and no national count file came back. Greece publishes birth counts and a census stock, not a newborn name series. Germany’s free page is still the top 10.

### The desktop, and Finland

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `0666508`
- **Shipped:** Finland is the agency top 50 of first given names of Finnish-speaking children, 2021–2025, confidence A, marked `Finnish top 50`. The Swedish-speaking list, the other-language list, and the second given name are not added. The Europe card is half the board, capped at 720px, and as tall as the drawing. The ranking matches that card and scrolls when the list is taller, with the scrollbar kept visible. The year slider is 260px wide. The year detail shows about six bands and scrolls the rest. Legend chips stay wrapped.
- **Limits:** the Finnish file is not every birth, and it is not the whole country. Portugal’s IRN top 20 is the right file, and neither the justice host nor the open-data proxy returned it. A reprint of those years does not match the IRN press, so Portugal stays off. Iceland still has no multi-year newborn count file. Germany’s free page is still the top 10. The paid top 200 is not used. Russia publishes birth counts, not names, and a western shape would shrink the rest of Europe, so it is not drawn. Belgium’s workbook is still a challenge page.

### Hungary, the year slider, and the ten-row ranking

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `14cf8cc`
- **Shipped:** Hungary is the Interior Ministry top 100 of first given names, 2010–2025, confidence A, marked `top 100`. The workbook year is the 1 January snapshot, and the births are the previous year. Only the first given name is counted. Years is a two-thumb slider. It limits the ranking, the chart, and the every-year table, and it is not in the address. The ranking keeps ten countries in view and scrolls the rest. The Europe card is a little wider and a little shorter, and the drawing is not stretched.
- **Limits:** the Hungarian file is not every birth. The living-name stock and the second given name are not used. There is no national series in this file before 2010. Germany’s paid top 200, Denmark’s name barometer, and Italy’s unreleased complete list are not reconstructed. A region is not summed into a country. Belgium’s workbook is still a challenge page.

### Netherlands and Slovakia

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `6e6c577`
- **Shipped:** The Netherlands is the SVB list of names given at least 10 times, 2017–2025, confidence A, marked `≥10`. Slovakia is the Interior Ministry top 50, 1980–2025, confidence A, marked `top 50`. The 2026 column stops on 9 December and is left out. Both use the published counts. A province or a region is not added.
- **Limits:** neither file is every birth. Slovakia’s published top has no foreign name, so its local share stays 100. The Dutch list starts in 2017. Belgium’s workbook is still a challenge page. Portugal’s file host did not answer.

### Year span, Spain, and Italy

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `8d22276`
- **Shipped:** Years limits the ranking, the chart, and the every-year table. Spain is the INE national top 100, 1996–2025, confidence A, marked `top 100`. Italy is the ISTAT top 50, 1999–2025, confidence A, marked `top 50`. Both use the published counts. The all-births total is not the denominator. A region is not added.
- **Limits:** neither top is every birth. Italy’s published top has no foreign name, so its local share stays 100. Belgium’s workbook is still a challenge page. Portugal’s file host did not answer. The year span is not in the address.

### The question’s type

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `79fb004`
- **Shipped:** "What is your name?" uses the wordmark’s serif, at the same size and letter-spacing.
- **Limits:** the question stays in sentence case. The country title keeps its own size.

### Order by Foreign

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `d35bdf2`
- **Shipped:** The ranking says Order by, and the buttons are Local, Shift, Traditional, and Foreign. Foreign puts the largest foreign share first.
- **Limits:** the default order stays Local. The registers and the shares are unchanged.

### Country column

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `b8f22c7`
- **Shipped:** The ranking table header says Country.
- **Limits:** the registers and the shares are unchanged.

### Germany and Denmark

- **Date:** 2026-12-23
- **Status:** shipped
- **Commit:** `7860f36`
- **Shipped:** Germany and Denmark are on the chart. Denmark is the Statistics Denmark top list, 1985–2025, confidence A, marked `top 50`. 1985–1992 are the top 25, and the counts are children, not every birth. Germany is the GfdS first-name top 10, 2019–2025, confidence B, marked `top 10`. Those figures are published percentages, not a headcount, and the year card says so. A Land is not added. Earlier German pages are ranks or the combined list, so they are not on the chart.
- **Limits:** the German continuity number is the mix of that top 10, and the Danish one is the mix of the published top. Neither is every birth. Spain, Portugal, Italy, Luxembourg, and Czechia stay off. Belgium’s workbook is still a challenge page. Quarters stay off the page.

### The guard

- **Date:** 2026-12-22
- **Status:** shipped
- **Commit:** `45afc3c`
- **Shipped:** A register download must be https, and an HTML page is refused instead of saved. Source links open with `noopener`. The year table says Foreign, and it leaves out Unclassified when that share is zero. The INSEE source label, the Swiss note on Hans and Peter, and the Slovenian note on Noah are in English and match the reading.
- **Limits:** the categories and the shares are unchanged. England and Wales still has its own traditional test, the historical top 100, so that loop is not the shared one.

### The reading

- **Date:** 2026-12-22
- **Status:** shipped
- **Commit:** `07d71c6`
- **Shipped:** The question sits beside the wordmark: "What is your name?" The tooltip and the year card list the largest share first and leave out the zeros. The Europe card is wider. Sources use the width of the page. A name under the commonness bar is read: a language of the country stays local, and another language is foreign. Unclassified is off the chart and off the ranking. Norway (Statistics Norway table 10467, 1990–2025) is the twelfth register, marked `≥200` because the file is not every birth.
- **Limits:** not every country drawn on the map. Spain, Portugal, Italy, Germany, Denmark, Luxembourg, and Czechia still do not publish a national count series that can sit next to France. Belgium’s national workbook is the right file, and the download from this machine was a challenge page. Quarters stay off the page. Continuity rose because the old grey tail was mostly local. The figure is still a name stock, not a verdict. Norway hides counts under 4 and changes definition in 2021.

### The desk

- **Date:** 2026-12-22
- **Status:** shipped
- **Commit:** `f357c38`
- **Shipped:** The map fills a square card. The ranking is the same height and is numbered from 1. The chart fills the width underneath and shows the whole curve. On a desktop the chart view fits the window. The header no longer has a copy button. The address bar is the link.
- **Limits:** still eleven registers. Spain, Portugal, Italy, Germany, Denmark, Norway, Czechia, and Luxembourg do not publish a full national birth series, so they are not in the ranking. No quarter was published. Belgium’s reachable files are municipal. Do not sum them.

### One page

- **Date:** 2026-12-22
- **Status:** shipped
- **Commit:** `4b70449`
- **Shipped:** Slovenia (SURS live births, 1992–2025) and Latvia (CSP resident infants on 1 January, 2012–2026) beside the nine annual registers. The lead stays on one line on a wide screen. The map and the ranking are the same size, and a country is chosen there. The finder under the chart is gone. On a desktop the chart view fills the window. The continuity number stays in view, and the year list scrolls beside the chart. Scotland, Northern Ireland, and England and Wales are separate shapes. Wales is drawn with England.
- **Limits:** not fifty countries. No quarter was published. The commonness floor stays at 40. The continuity figure is the ruleset’s name stock. It is not ancestry and not a verdict. Latvia’s year is the 1 January snapshot, and the historical lands are not added to the national row. Belgium’s workbook was still an HTML wall. The SSA file stayed at 403. Denmark, Czechia, Spain, the Netherlands, Estonia, Italy, Iceland, Finland, Germany, Hungary, Lithuania, Croatia, and Portugal did not yield a clean national birth series.

### The long line

- **Date:** 2026-12-22
- **Status:** shipped
- **Commit:** `93a93a7`
- **Shipped:** The lead is "You are alive, what is your name?" Sources and the method sit on a header tab. The chart draws each band, and each foreign origin that reaches 0.2, as its own line. Unclassified is a thin dashed line. France runs 1900–2025. Scotland (NRS, 1974–2024) and Northern Ireland (NISRA, 1997–2025) are their own registers. England and Wales is not renamed: Wales is not published apart from England, and the United Kingdom shape still opens that one file. Common is the share of 100 children in France in 1950, scaled to the register, and never under 40.
- **Limits:** not fifty countries. No quarter was published. The continuity figure is the ruleset’s name stock. It is not ancestry and not a verdict. The tail that remains is every name that never reached the bar. Aiden is not on the Irish, Scottish, or Northern Irish coinage lists. Norway, Belgium, the SSA file, and New Zealand stay off. Italy, Spain, Denmark, the Netherlands, Finland, Germany, and Portugal did not yield a clean national birth series.

### Seven registers

- **Date:** 2026-12-22
- **Status:** shipped
- **Commit:** `70d0ac0`
- **Shipped:** Ireland (CSO, 1964–2025) and Poland (Ministry of Digital Affairs, 2000–2025) beside the five annual registers. The foreign band splits by the origin written on each listed name. Continuity is the local stock, traditional plus modern plus regional, with the shift from the first year to the last. The ranking shows that figure next to traditional, foreign, and unclassified. A Europe drawing selects a register. The year detail sits beside the chart on a wide screen, and a tooltip follows the pointer. The page has its own dark briefing-room design.
- **Limits:** not fifty countries. No quarter was published. The continuity figure is the ruleset’s name stock. It is not ancestry and not a verdict. Aiden is not on Ireland’s coinage list. Norway, Belgium, the SSA file, and New Zealand stay off for the same reasons as the previous cut. Spain, Italy, the Netherlands, and Denmark did not yield a clean national birth file in this pass.

### Five registers

- **Date:** 2026-12-22
- **Status:** shipped
- **Commit:** `cc0f1cd`
- **Shipped:** Austria (2010–2025), Sweden (1998–2022), and Switzerland (2000–2025) beside France and England and Wales. All five are annual official registers, confidence A. The page says the grain is the year. Girls and boys use the same categories, and the shared link stays the country. Each country states its own traditional test. An empty regional list stays at zero and is described as an empty list.
- **Limits:** not fifty countries. No quarter was published, because none of these files has months. Quarters are drawn only when all three months exist. Belgium’s workbook, the SSA file, and the New Zealand file did not download. Norway’s table is not every birth, so it is not on the page. Categories remain ruleset v1.

### Sample page

- **Date:** 2026-12-22
- **Status:** shipped
- **Commit:** `84b7f61`
- **Shipped:** a static country page for France and for England and Wales. The home opens on France. The chart is the share of published births by ruleset v1. The badge is A. The grain is the year. Copy link copies the country hash. Sources sit under the chart.
- **Limits:** two countries, not fifty. Categories are ruleset v1, not the register’s own labels. Unclassified stays visible. England and Wales uses the code EW, which is not ISO. Quarters are not in these files, so none were added. The SSA file for the United States was not reachable.
