# Merge the adjudicated documents into event.csv, occurrence.csv (Darwin Core names) and qa/decisions.csv, and print the
# pilot numbers for RODADA.md
# Usage: python -X utf8 method/merge.py [--out DIR]   (paths are relative to the round folder, the parent of method/; --out writes
# event.csv, occurrence.csv and decisions.csv to DIR instead of the folder itself and qa/)
#
# Schema 2.0 (RODADA.md, "O que mudar no schema"): basisOfRecord comes from the event's material_fate, inherited like the
# other event fields; code_meaning is no longer on the record, it is joined from table_level_labels.symbols by printed_code;
# eventDate is derived here from the printed period, ISO 8601, and left empty when the period is ambiguous. A document
# transcribed in 2.0 still merges, its missing 2.1 fields read as null
#
# Schema 2.1 (biodiversidade/RODADA.md, "O que mudar antes da próxima rodada"): a field listed in not_inherited does not
# come down from the parent; a record in a total or derived_metric column stops the merge; decimal coordinates and
# coordinateUncertaintyInMeters are derived from the printed degrees and say so in coordinate_derivation; more printed
# date shapes, with the year taken from the parent when it can only be one; the pairs to check come from
# adjudication_summary of each adjudicated file; context/<doc_id>.json is required for every 2.1 document
#
# Copied from batata/method/merge.py for the biodiversity pilot (schema 1.0-pilot). Changed: trials became events (one
# row per event in event.csv, eventID = doc_id#e1, parent first) and records became occurrences (occurrenceID = doc_id#n).
# An event field left null inherits from the nearest ancestor that prints it, written in `inherited`, except coordinates,
# effort, sample size and the event's own label, which belong to the event that prints them. basisOfRecord comes from what
# each document says about its material. Accuracy counts events, tables and records, and names misread
# take the place of the "number misread" of the agriculture rounds. The self-checks and the long-copy check are the same
import ast
import csv
import datetime
import glob
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -P leaves the script folder out
import repeats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "method"))
import compare  # noqa: E402  only for the compared field lists
MAX_QUOTE_WORDS = 15
COMPARED_RECORD_FIELD_COUNT = len(compare.RECORD_FIELDS)
COMPARED_EVENT_FIELD_COUNT = len(compare.EVENT_FIELDS)
LICENSE_REPOSITORY = "CC BY-NC-ND 4.0 (aviso geral do repositório {repo}, não é licença do item)"
LICENSE_NO_CC = "sem licença Creative Commons: o item só diz '{shown}' ({repo})"
LICENSE_ITEM = "{cc} (licença indicada na página do item, {repo})"
LICENSE_NONE = "nenhuma licença nem aviso de acesso na página do item ({repo})"
# Record type -> how the citation names the work. The Embrapa type 'Teses' covers both degrees, so it stays with its own citation
THESIS_NAMES = {"Dissertação": "Dissertação (Mestrado)", "masterThesis": "Dissertação (Mestrado)", "Tese": "Tese (Doutorado)", "TCC": "Trabalho de Conclusão de Curso"}

# Schema 2.0: the class of material the study event prints -> basisOfRecord
BASIS_OF_RECORD_BY_MATERIAL_FATE = {"deposited_in_collection": "PreservedSpecimen", "released_or_observed": "HumanObservation",
	"vouchers_not_tied_to_records": "HumanObservation", "not_stated": "HumanObservation"}

# 1.0-pilot only, for documents transcribed before material_fate existed. What each document says about its material.
# Only camargo2009 keeps the specimens
BASIS_OF_RECORD = {
	"freydargas2014-peixes-taquari-pantanal-ms": "HumanObservation",  # p9: identified in the field, photographed and released
	"nunes2009-aves-nhumirim-pantanal-ms": "HumanObservation",  # field lists of four observers and literature, no specimen
	"bianconi2004-morcegos-fenix-pr": "HumanObservation",  # mist-net captures; p3 names only a small voucher series, tied to no row
	"camargo2009-saturniidae-fragmentos-cerrado-ro-go": "PreservedSpecimen",  # p13: light-trap material deposited in the CPAC collection
	"miranda1982-herpetofauna-ouricuri-pe": "HumanObservation",  # zooecological survey sheets, no collection named
	"calixto2014-fitossociologia-caatinga-petrolina-pe": "HumanObservation",  # plot tally; p3 exsiccatae only check the identification
	"sandel2000-floristica-tapajos-km69-pa": "HumanObservation",  # plot inventory, no voucher printed
	"silva2009-mamiferos-aves-pedro-peixoto-ac": "HumanObservation",  # transect sightings (p14)
}

# Event fields a child takes from its parent when it prints nothing of its own (rule 5)
INHERITED_EVENT_FIELDS = ["verbatimLocality", "municipality", "stateProvince", "country", "verbatimEventDate", "habitat",
	"samplingProtocol", "recordedBy_as_printed", "material_fate", "material_fate_as_printed"]
# schema event field -> event.csv column
EVENT_COLUMNS = {"event_level": "eventType", "event_label_as_printed": "event_label_as_printed",
	"verbatimLocality": "verbatimLocality", "municipality": "municipality", "stateProvince": "stateProvince", "country": "country",
	"verbatimCoordinates": "verbatimCoordinates", "verbatimCoordinateSystem": "verbatimCoordinateSystem",
	"decimalLatitude": "decimalLatitude", "decimalLongitude": "decimalLongitude", "geodeticDatum": "geodeticDatum",
	"verbatimElevation": "verbatimElevation", "verbatimEventDate": "verbatimEventDate", "habitat": "habitat",
	"samplingProtocol": "samplingProtocol", "samplingEffort": "samplingEffort", "sampleSize_as_printed": "sampleSize_as_printed",
	"recordedBy_as_printed": "recordedBy", "material_fate": "material_fate", "material_fate_as_printed": "material_fate_as_printed",
	"not_inherited": "not_inherited", "notes": "eventRemarks", "source_inconsistency": "source_inconsistency",
	"field_pages": "field_pages"}
# schema record field -> occurrence.csv column. Darwin Core names first, then ours for what Darwin Core has no term for
RECORD_COLUMNS = {"kingdom": "kingdom", "verbatimScientificName": "scientificName", "identificationQualifier": "identificationQualifier",
	"name_in_full_as_printed": "name_in_full_as_printed", "name_in_full_page": "name_in_full_page", "name_status": "name_status", "family_as_printed": "family", "order_as_printed": "order", "higher_group_as_printed": "higherClassification",
	"vernacularName": "vernacularName", "occurrenceStatus": "occurrenceStatus", "individualCount": "individualCount",
	"organismQuantity": "organismQuantity", "organismQuantityType": "organismQuantityType", "notes": "occurrenceRemarks",
	"line_attributes": "dynamicProperties", "value_kind": "value_kind", "value_as_printed": "value_as_printed",
	"printed_code": "printed_code", "event_detail_as_printed": "event_detail_as_printed",
	"record_origin": "record_origin", "cited_source_as_printed": "cited_source_as_printed",
	"threat_status_as_printed": "threat_status_as_printed", "threat_status_source_as_printed": "threat_status_source_as_printed",
	"recording_method_as_printed": "recording_method_as_printed", "voucher_as_printed": "voucher_as_printed",
	"source_inconsistency": "source_inconsistency"}
# Record fields that stay in the JSON on purpose: keys, positions, and the ones written to the CSV under another name
RECORD_FIELDS_NOT_EXPORTED = {"record_id", "event_id", "table_id", "column_id", "row_index", "position_in_cell", "page", "table_or_figure",
	"family_source", "order_source", "origin", "decision_ids", "code_meaning", "code_legend_page"}
DECISION_TEXT_COLUMNS = ["a_value", "b_value", "final_value", "evidence"]
NOT_SOURCE_TEXT = {"bibliographicCitation", "license", "occurrenceID", "eventID", "parentEventID", "doc_id", "source_file",
	"decision_ids", "inherited", "eventDate", "eventDate_derivation", "basisOfRecord_source", "coordinate_derivation", "coordinate_source_eventID"}

# Printed period -> ISO 8601 eventDate. Only the shapes below are read; anything else stays empty. WriteOutPeriod first
# turns the shorter ways to print a period into the ones these patterns read
MONTH_NUMBER = {"janeiro": 1, "fevereiro": 2, "março": 3, "marco": 3, "abril": 4, "maio": 5, "junho": 6, "julho": 7,
	"agosto": 8, "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12}
MONTH_PATTERN = "(janeiro|fevereiro|março|marco|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)"
MONTH_ABBREVIATIONS = {"jan": "janeiro", "fev": "fevereiro", "mar": "março", "abr": "abril", "mai": "maio", "jun": "junho", "jul": "julho",
	"ago": "agosto", "set": "setembro", "out": "outubro", "nov": "novembro", "dez": "dezembro"}
MONTH_NAMES = list(MONTH_ABBREVIATIONS.values())
ROMAN_MONTHS = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii"]
DATE_PATTERNS = [
	# '3 a 7 de outubro de 2021', '7 e 8 de abril de 2009'
	("day_range", re.compile(rf"(?<!\d)(\d{{1,2}}) (e|a|até) (\d{{1,2}}) de {MONTH_PATTERN} de (\d{{4}})")),
	# '3 de maio e 16 de junho de 2006', 'julho de 2002 e junho de 2003', 'dezembro a março de 1981'
	("month_range", re.compile(rf"(?:(\d{{1,2}}) de )?{MONTH_PATTERN}(?: de (\d{{4}}))? (?:e|a|até) (?:(\d{{1,2}}) de )?{MONTH_PATTERN} de (\d{{4}})")),
	# '2002 a 2003'
	("year_range", re.compile(r"(\d{4}) (?:a|e|até|-|–) (\d{4})")),
	# '16 de junho de 2006', 'março de 2013'
	("month", re.compile(rf"(?:(\d{{1,2}}) de )?{MONTH_PATTERN} de (\d{{4}})")),
	("year", re.compile(r"(\d{4})")),
]

NAME_FIELDS = {"verbatimScientificName", "identificationQualifier"}
HIGHER_TAXON_FIELDS = {"family_as_printed", "order_as_printed", "higher_group_as_printed", "family_source", "order_source"}
NUMBER_FIELDS = {"individualCount", "organismQuantity", "value_as_printed"}
CODE_FIELDS = {"printed_code", "code_meaning", "code_legend_page"}

# Quotes: 'x', "x", ‘x’, “x”. The single quote must not touch a letter, so "B's" is not a quote
QUOTE_PATTERN = re.compile(r"(?<![\w])'([^']{3,}?)'(?![\w])|\"([^\"]{3,}?)\"|‘([^’]+)’|“([^”]+)”")


def NormalizeWord(word):
	return re.sub(r"^[^\w]+|[^\w]+$", "", word.lower())


def LoadPdfWordShingles(pdf_path):
	# Text layer of the whole PDF, with line-break hyphens joined, as a set of 16-word sequences
	# The extracted text is kept in qa/pdftext, the PDFs never change
	text_path = os.path.join(ROOT, "qa", "pdftext", os.path.basename(pdf_path) + ".txt")
	if not os.path.exists(text_path):
		os.makedirs(os.path.dirname(text_path), exist_ok=True)
		subprocess.run(["pdftotext", "-enc", "UTF-8", pdf_path, text_path], check=True, capture_output=True)
	pdf_text = open(text_path, encoding="utf-8", errors="replace").read()
	pdf_text = re.sub(r"-\s*\n\s*", "", pdf_text)
	pdf_words = [NormalizeWord(word) for word in pdf_text.split()]
	pdf_words = [word for word in pdf_words if word]
	shingle_size = MAX_QUOTE_WORDS + 1
	return {tuple(pdf_words[index:index + shingle_size]) for index in range(len(pdf_words) - shingle_size + 1)}


def CopiedRuns(text, pdf_shingles):
	# Word runs of the text found in the PDF text layer with more than MAX_QUOTE_WORDS words in a row
	words = text.split()
	normalized = [NormalizeWord(word) for word in words]
	shingle_size = MAX_QUOTE_WORDS + 1
	runs = []
	index = 0
	while index + shingle_size <= len(words):
		if tuple(normalized[index:index + shingle_size]) in pdf_shingles and "" not in normalized[index:index + shingle_size]:
			run_end = index + shingle_size
			while run_end < len(words) and tuple(normalized[run_end - shingle_size + 1:run_end + 1]) in pdf_shingles:
				run_end += 1
			runs.append(" ".join(words[index:run_end]))
			index = run_end
		else:
			index += 1
	return runs


def LongQuotes(text):
	return [quoted for quoted in (next(group for group in match.groups() if group) for match in QUOTE_PATTERN.finditer(text))
		if len(quoted.split()) > MAX_QUOTE_WORDS]


def StringLeaves(value):
	# A cell that holds a dict or list (JSON, or the Python repr the adjudicators wrote in a_value and b_value) is
	# checked string by string: the quotes around each string are syntax, not a quotation of the source
	if isinstance(value, str):
		if value[:1] in "{[":
			for parser in (json.loads, ast.literal_eval):
				try:
					return StringLeaves(parser(value))
				except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
					continue
		return [value]
	if isinstance(value, dict):
		return [leaf for each_value in value.values() for leaf in StringLeaves(each_value)]
	if isinstance(value, list):
		return [leaf for each_value in value for leaf in StringLeaves(each_value)]
	return []


def FindLongCopies(text, pdf_shingles):
	if not isinstance(text, str) or not text:
		return []
	return [copy for leaf in StringLeaves(text) for copy in CopiedRuns(leaf, pdf_shingles) + LongQuotes(leaf)]


def AuthorKey(author):
	# Surname and initials: 'BARBOSA, M. P. S.' and 'BARBOSA, Marilda Perazzo de Souza.' are one person on the same record
	surname, _, given = author.partition(",")
	return surname.strip().lower(), "".join(word[0].lower() for word in re.findall(r"\w+", given) if word.lower() not in ("de", "da", "do", "dos", "das", "e"))


def AddRepeatColumns(occurrence_rows):
	# Which rows print again an observation that another row holds, from qa/repeats/final (method/REPEATS.md)
	rows_by_doc = defaultdict(dict)
	for row in occurrence_rows:
		rows_by_doc[row["doc_id"]][row["occurrenceID"]] = row
		row.update(count_role="primary", repeats_occurrenceID="", repeat_kind="", repeat_note="")
	for doc_id, rows in rows_by_doc.items():
		with open(os.path.join(ROOT, "qa", "repeats", "final", doc_id + ".json"), encoding="utf-8") as marks_file:
			marks = json.load(marks_file)
		problems = repeats.Problems(marks, rows)
		assert not problems, (doc_id, problems[:5])
		for item in marks["repeats"]:
			rows[item["occurrenceID"]].update(count_role="repeat", repeats_occurrenceID=" | ".join(item["repeats"]),
				repeat_kind=item["kind"], repeat_note=item.get("note") or "")
	print("count_role:", Counter(row["count_role"] for row in occurrence_rows), Counter(row["repeat_kind"] for row in occurrence_rows))


def BuildCitation(document):
	# The 28 documents of v2.0.0 keep the citation and the licence text they were published with
	if document.get("published_citation"):
		return document["published_citation"]
	authors_by_key = {}
	for author in document["authors"]:
		author = re.sub(r"\s*\[[^\]]*\]$", "", author)
		authors_by_key[AuthorKey(author)] = max(author, authors_by_key.get(AuthorKey(author), ""), key=len)
	authors = "; ".join(authors_by_key.values()).rstrip(".")
	title = document["title"].rstrip("/ .")
	# University theses: the item's own citation repeats author and title, comes in English, or is missing, so
	# the citation is built from the metadata, with the university from the repository name
	if document["type"] in THESIS_NAMES:
		university = document["repository"].split()[-1]
		return f"{authors}. {title}. {document['year']}. {THESIS_NAMES[document['type']]} - {university}. Disponível em: {document['record_url']}"
	return f"{authors}. {title}. {document['citation'].rstrip('.')}. Disponível em: {document['record_url']}"


def BuildLicense(document):
	if document.get("published_license"):
		return document["published_license"]
	shown = document["license_shown"]
	item_licence = re.search(r"CC0 [\d.]+|CC BY[-A-Z]* [\d.]+(?: BR)?", shown)
	if shown.startswith("Repository footer") and "Creative Commons" in shown:
		license_text = LICENSE_REPOSITORY.format(repo=document["repository"])
	elif item_licence:
		license_text = LICENSE_ITEM.format(cc=item_licence.group(0), repo=document["repository"])
	elif shown == "none shown":
		license_text = LICENSE_NONE.format(repo=document["repository"])
	else:
		# 'dc.rights: Acesso Aberto' names the metadata field, so the text names it too
		words = shown.removeprefix("dc.rights: ")
		license_text = LICENSE_NO_CC.format(shown=re.split(r"\s*[;(]", words)[0], repo=("dc.rights, " if words != shown else "") + document["repository"])
	copyright_found = document.get("publisher_copyright_in_pdf") or ""
	if "image scan" in copyright_found:
		license_text += "; PDF só imagem, aviso de direitos não pesquisável"
	elif "direitos reservados" in copyright_found:
		license_text += "; o PDF imprime 'Todos os direitos reservados'"
	elif copyright_found.startswith("©"):
		license_text += "; o PDF imprime '© Embrapa'"
	else:
		assert not copyright_found or copyright_found.startswith(("none found", "no copyright or licence line")), (document["id"], copyright_found)
	if document["type"] in ("Artigo de periódico", "Artigo"):
		license_text += "; artigo de periódico, valem os termos da revista (não conferidos)"
	return license_text


def DecisionIds(item):
	ids = item.get("decision_ids")
	if isinstance(ids, list):
		return "; ".join(str(each_id) for each_id in ids)
	return ids or ""


def SideOfError(decision):
	# Which side a decision counts against. corrected = both sides lost something on that item
	if decision == "B_right":
		return ("A",)
	if decision == "A_right":
		return ("B",)
	if decision in ("both_wrong", "corrected"):
		return ("A", "B")
	return ()


def CategoryOf(row):
	# event, column, label, record, table (one-sided entry), inventory or checklist
	field, index = row["field"], row["a_index"] or row["b_index"]
	if row["table_or_figure"] == "events":
		return "event"
	if row["table_or_figure"] == "end_checklist":
		return "checklist"
	if field.startswith("columns."):
		return "column"
	if field.startswith("table_level_labels."):
		return "label"
	# table_id is also a record field: a record row carries the record index (r12), a table row the table id (k5)
	if field == "record" or index.startswith("r"):
		return "record"
	return "inventory"


def CellText(value):
	if value is None:
		return ""
	if isinstance(value, (list, dict)):
		return json.dumps(value, ensure_ascii=False) if value else ""
	return value


def WriteOutPeriod(printed_date):
	# 'Mar.', 'mar/2008', '2018 / Outubro', 'julho/ 2006', '14/01', '13/x/2016', '2015-2016' and 'início em X e término em Y'
	# in the long form the patterns read. Day before month, as Brazil prints it
	text = re.sub(r"\s+", " ", printed_date.lower()).strip()
	text = re.sub(r"\b(" + "|".join(MONTH_ABBREVIATIONS) + r")(?:\.|(?=\s*/|\s+de\s+\d{4}|$))", lambda match: MONTH_ABBREVIATIONS[match.group(1)], text)
	text = re.sub(rf"\b(\d{{4}}) ?/ ?{MONTH_PATTERN}", r"\2 de \1", text)
	text = re.sub(rf"{MONTH_PATTERN} ?/ ?(\d{{4}})\b", r"\1 de \2", text)
	def DayAndMonth(match):
		month = ROMAN_MONTHS.index(match.group(2)) + 1 if match.group(2) in ROMAN_MONTHS else int(match.group(2))
		if not 1 <= month <= 12:
			return match.group(0)
		return f"{match.group(1)} de {MONTH_NAMES[month - 1]}" + (f" de {match.group(3)}" if match.group(3) else "")
	text = re.sub(r"(?<![\d/])(\d{1,2})/(\d{1,2}|[ivx]+)(?:/(\d{4}))?(?![\d/])", DayAndMonth, text)
	text = re.sub(r"(?<!\d)(\d{4}) ?[-–] ?(\d{4})(?!\d)", r"\1 a \2", text)
	text = re.sub(r"\bin[ií]cio em (.+?) e t[eé]rmino em ", r"\1 a ", text)
	return re.sub(rf" e de (?={MONTH_PATTERN})", " e ", text)


def AddYearFromParent(text, parent_date):
	# 'mar.' under 'março a agosto de 2008' can only be March 2008. When the parent period holds that month (or that run of
	# months) twice, or not at all, the year stays unknown
	months = re.findall(rf"(?:\d{{1,2}} de )?{MONTH_PATTERN}", text)
	if not parent_date or re.search(r"\d{4}", text) or len(months) not in (1, 2):
		return text
	if len(months) == 2 and not re.search(rf"{MONTH_PATTERN} (?:e|a|até) (?:\d{{1,2}} de )?{MONTH_PATTERN}", text):
		return text
	first, last = (parent_date.split("/") * 2)[:2]
	first_month = (int(first[:4]), int(first[5:7] or 1))
	last_month = (int(last[:4]), int(last[5:7] or 12))
	start, end = MONTH_NUMBER[months[0]], MONTH_NUMBER[months[-1]]
	fits = [year for year in range(first_month[0], last_month[0] + 1)
		if first_month <= (year, start) and (year + (1 if start > end else 0), end) <= last_month]
	if len(fits) != 1:
		return text
	end_year = fits[0] + (1 if start > end else 0)
	matches = list(re.finditer(MONTH_PATTERN, text))
	text = text[:matches[-1].end()] + f" de {end_year}" + text[matches[-1].end():]
	if len(matches) == 2:
		text = text[:matches[0].end()] + f" de {fits[0]}" + text[matches[0].end():]
	return text


def DeriveEventDate(printed_date, parent_date=""):
	# ISO 8601 date or interval from the printed period; "" when the print is ambiguous or has a shape we do not read.
	# parent_date is the ISO period of the parent event, used only for a month or day printed with no year
	if not printed_date:
		return ""
	# '26/04/05': the century is the one that falls inside the parent period, and with no parent it stays unknown
	short_year = re.fullmatch(r"(\d{1,2}/\d{1,2}/)(\d{2})", printed_date.strip())
	if short_year:
		first, last = (parent_date.split("/") * 2)[:2] if parent_date else ("", "")
		days = [DeriveEventDate(f"{short_year.group(1)}{century}{short_year.group(2)}") for century in ("19", "20")]
		fits = [day for day in days if day and parent_date and first <= day <= last + "~"]
		return fits[0] if len(fits) == 1 else ""
	text = AddYearFromParent(WriteOutPeriod(printed_date), parent_date)
	for shape, pattern in DATE_PATTERNS:
		match = pattern.search(text)
		if match is None:
			continue
		# Another year or month outside the match means two periods or a partial one: do not pick one
		rest = text[:match.start()] + " " + text[match.end():]
		if re.search(r"\d{4}", rest) or re.search(MONTH_PATTERN, rest):
			return ""
		# A day left before the match ('5, 6 e 7 de abril') is part of a list we do not read
		if re.search(r"\d\s*(?:,|e|a|até)\s*$", text[:match.start()]):
			return ""
		groups = match.groups()
		if shape == "day_range":
			start, end = [(int(groups[4]), MONTH_NUMBER[groups[3]], int(day)) for day in (groups[0], groups[2])]
			# '3 e 16 de junho' is two days, not a period
			if groups[1] == "e" and end[2] != start[2] + 1:
				return ""
		elif shape == "month_range":
			start_day, start_month, start_year, end_day, end_month, end_year = groups
			# 'dezembro a março de 1981' prints one year: the start takes it, and a start after the end is then ambiguous
			start = (int(start_year or end_year), MONTH_NUMBER[start_month], int(start_day) if start_day else None)
			end = (int(end_year), MONTH_NUMBER[end_month], int(end_day) if end_day else None)
		elif shape == "year_range":
			start, end = (int(groups[0]), None, None), (int(groups[1]), None, None)
		elif shape == "month":
			start = end = (int(groups[2]), MONTH_NUMBER[groups[1]], int(groups[0]) if groups[0] else None)
		else:
			start = end = (int(groups[0]), None, None)
		points = []
		for year, month, day in (start, end):
			if not 1800 <= year <= 2100:
				return ""
			try:
				datetime.date(year, month or 1, day or 1)
			except ValueError:
				return ""
			points.append(f"{year:04d}" + (f"-{month:02d}" if month else "") + (f"-{day:02d}" if day else ""))
		if (start[0], start[1] or 0, start[2] or 0) > (end[0], end[1] or 0, end[2] or 0):
			return ""
		return points[0] if points[0] == points[1] else f"{points[0]}/{points[1]}"
	return ""


def CodeMeaning(printed_code, table_symbols, document_symbols):
	# Meaning of the printed code from table_level_labels.symbols: the table's own list first, then any table of the
	# document (a continued table often lists its symbols on the first page only). A cell with several codes ('n t')
	# gets each one, split by ' | ' so two meanings are never read as one run of source text
	if not printed_code:
		return ""
	def MeaningOf(code):
		for symbols in (table_symbols, document_symbols):
			for symbol in symbols:
				if symbol["symbol"] == code and symbol["meaning_as_printed"]:
					return symbol["meaning_as_printed"]
		return None
	whole = MeaningOf(printed_code)
	if whole:
		return whole
	codes = [code for code in re.split(r"[\s,;]+", printed_code) if code]
	return " | ".join(f"{code}: {MeaningOf(code)}" for code in codes if MeaningOf(code))


def HeaderMeaning(header, table_symbols):
	# 'CAATINGA / F / G' -> what the table says F and G stand for. Only the table's own symbols: a letter means other things elsewhere
	# 'Caat.' is the symbol 'Caat', and 'C/A' is C and A when the table has no 'C/A' of its own
	meanings = {symbol["symbol"]: symbol["meaning_as_printed"] for symbol in table_symbols if symbol["meaning_as_printed"]}
	parts = []
	for part in (header or "").split(" / "):
		part = part.strip()
		pieces = [part] if part in meanings else part.split("/")
		parts += [piece if piece in meanings else piece.rstrip(".") for piece in pieces]
	return " | ".join(f"{part}: {meanings[part]}" for part in parts if part in meanings)


def LineAttributes(attributes, columns_by_id, table_symbols):
	# column_id means nothing outside the JSON, so each attribute takes its printed header and the meaning of its code
	labelled = []
	for attribute in attributes or []:
		header = (columns_by_id.get(attribute["column_id"]) or {}).get("header_as_printed")
		# A bare number may belong to another column's legend (martins2007: 1, 2, 3 mean forest dependence in one column and the
		# year in another), so numbers only match a symbol written as 'header = number'
		value = str(attribute["value_as_printed"] or "")
		meaning = CodeMeaning(f"{header} = {value}", [symbol for symbol in table_symbols if symbol["symbol"] == f"{header} = {value}"], [])
		if not meaning and not re.fullmatch(r"[\d.,\s]*", value):
			meaning = CodeMeaning(value, table_symbols, [])
		labelled.append({**attribute, **({"header_as_printed": header} if header else {}), **({"code_meaning": meaning} if meaning else {})})
	return labelled


def BasisOfRecord(record, material_fate):
	# An absence has no specimen behind it, and a camera trap is a machine
	if record["occurrenceStatus"] == "absent":
		return "HumanObservation", "absence record, no specimen"
	if "armadilhas fotográficas" in (record["recording_method_as_printed"] or ""):
		return "MachineObservation", "recording_method_as_printed is a camera trap"
	if material_fate:
		return BASIS_OF_RECORD_BY_MATERIAL_FATE[material_fate], f"material_fate {material_fate}"
	return BASIS_OF_RECORD_BY_MATERIAL_FATE["not_stated"], "material_fate not printed for this event (not_inherited)"


def HasPointBelow(event, events_by_id):
	return any(child["parent_event_id"] == event["event_id"] and (child["verbatimCoordinates"] or child["decimalLatitude"] is not None or HasPointBelow(child, events_by_id))
		for child in events_by_id.values())


DEGREES_PATTERN = re.compile(r"(\d{1,3}(?:[.,]\d+)?)\s*[°º˚⁰o]"
	r"(?:\s*(\d{1,3}(?:[.,]\d+)?)\s*[’'‘´`′]"
	r"(?:\s*(\d{1,3}(?:[.,]\d+)?)(?:\s*(?:[”“\"″]|[’'‘´`′]{2}))?)?)?")
METERS_PER_DEGREE = 111320


def ParseCoordinates(printed):
	# (latitude, longitude, size of the last printed unit in degrees for each, reason). The reason is filled, and the rest
	# None, when the print is not one latitude and one longitude in degrees. Nothing printed is fixed: 60" or 934" is refused
	if not printed:
		return None, None, None, None, "no printed coordinate"
	matches = list(DEGREES_PATTERN.finditer(printed))
	rest = re.sub(r"\b[sS]ul\b", "S", DEGREES_PATTERN.sub(" ", printed))
	for word, letter in (("[nN]orte", "N"), ("[oO]este", "W"), ("[lL]este", "E")):
		rest = re.sub(rf"\b{word}\b", letter, rest)
	hemispheres = re.findall(r"(?<![^\W_])([SNWOEL])(?![^\W_])", rest)
	if len(matches) != 2 or len(hemispheres) != 2 or re.search(r"\d", rest):
		return None, None, None, None, "not one latitude and one longitude in degrees with hemisphere letters"
	values = {}
	for match, hemisphere in zip(matches, hemispheres):
		parts = [part.replace(",", ".") for part in match.groups() if part]
		degrees, minutes, seconds = [float(part) for part in parts] + [0.0] * (3 - len(parts))
		if minutes >= 60 or seconds >= 60:
			return None, None, None, None, "printed minutes or seconds of 60 or more"
		decimals = len(parts[-1].split(".")[1]) if "." in parts[-1] else 0
		value = degrees + minutes / 60 + seconds / 3600
		axis = "lat" if hemisphere in "SN" else "lon"
		values[axis] = (-value if hemisphere in "SWO" else value, 10.0 ** -decimals / 60 ** (len(parts) - 1))
	if len(values) != 2 or abs(values["lat"][0]) > 90 or abs(values["lon"][0]) > 180:
		return None, None, None, None, "not one latitude and one longitude in degrees with hemisphere letters"
	return round(values["lat"][0], 6), round(values["lon"][0], 6), values["lat"][1], values["lon"][1], ""


def UncertaintyInMeters(latitude, latitude_unit, longitude_unit):
	# One whole printed unit on each axis, corner to corner. It is only what the print can tell: extent of the site, GPS
	# error and a datum the document does not name are not in it
	north_south = latitude_unit * METERS_PER_DEGREE
	east_west = longitude_unit * METERS_PER_DEGREE * math.cos(math.radians(latitude))
	return max(1, math.ceil(math.hypot(north_south, east_west)))


def SourceEvent(event, field, events_by_id):
	# The event itself when it prints the field, else the nearest ancestor that does. None when nobody prints it, or when an
	# event on the way lists the field in not_inherited
	while event[field] is None:
		if field in (event.get("not_inherited") or []) or not event["parent_event_id"]:
			return None
		event = events_by_id[event["parent_event_id"]]
	return event


def CoordinateColumns(doc_id, event, events_by_id):
	# decimalLatitude, decimalLongitude and coordinateUncertaintyInMeters, always with where they came from. An event with no
	# coordinate of its own shows the ancestor's, says whose it is and leaves the uncertainty empty: how far the plot is from
	# that point is not printed. verbatimCoordinates never comes down
	# Half a printed pair ('-5.907909,-47403158' has no decimal point in the longitude) is not a point: both stay empty
	empty = {"decimalLatitude": "", "decimalLongitude": "", "coordinateUncertaintyInMeters": "", "coordinate_derivation": "", "coordinate_source_eventID": ""}
	source = SourceEvent(event, "verbatimCoordinates", events_by_id)
	if event["decimalLatitude"] is not None and event["decimalLongitude"] is not None:
		source = event
	if source is None:
		return empty
	if source is not event:
		# The page places this event better than the ancestor's point does (viana2023: five points in each capão)
		step = event
		while step is not source and not HasPointBelow(step, events_by_id):
			step = events_by_id[step["parent_event_id"]]
		if step is not source:
			return {**empty, "coordinate_derivation": f"none: the points are printed on the child events of {step['event_id']}"}
		# An event in another municipality is not at the ancestor's point
		own_place = SourceEvent(event, "municipality", events_by_id)
		source_place = SourceEvent(source, "municipality", events_by_id)
		if own_place is not None and (source_place is None or compare.norm(own_place["municipality"]) != compare.norm(source_place["municipality"])):
			return {**empty, "coordinate_derivation": f"none: {source['event_id']} prints a coordinate, but this event is in another municipality"}
	if source["decimalLatitude"] is not None and source["decimalLongitude"] is not None:
		latitude, longitude = source["decimalLatitude"], source["decimalLongitude"]
		latitude_unit, longitude_unit = [10.0 ** -len(str(value).partition(".")[2]) for value in (latitude, longitude)]
		derivation = f"printed in decimal degrees on {source['event_id']}"
	else:
		latitude, longitude, latitude_unit, longitude_unit, reason = ParseCoordinates(source["verbatimCoordinates"])
		if reason:
			return {**empty, "coordinate_derivation": f"not derived from {source['event_id']}: {reason}"}
		derivation = f"derived by merge.py from verbatimCoordinates of {source['event_id']}"
	columns = {"decimalLatitude": latitude, "decimalLongitude": longitude, "geodeticDatum": source["geodeticDatum"] or "",
		"coordinate_source_eventID": f"{doc_id}#{source['event_id']}"}
	if source is event:
		columns["coordinateUncertaintyInMeters"] = UncertaintyInMeters(latitude, latitude_unit, longitude_unit)
		columns["coordinate_derivation"] = derivation + "; uncertainty is one printed unit on each axis" + ("" if source["geodeticDatum"] else ", datum not printed")
	else:
		columns["coordinateUncertaintyInMeters"] = ""
		columns["coordinate_derivation"] = derivation + "; point of the parent event, this event prints none, distance to it unknown"
	return columns


def EventDateOf(event, events_by_id):
	# (ISO date, event that prints it, event that gave the year when the print has none)
	source = SourceEvent(event, "verbatimEventDate", events_by_id)
	if source is None:
		return "", None, None
	own_date = DeriveEventDate(source["verbatimEventDate"])
	if own_date or not source["parent_event_id"]:
		return own_date, source, None
	parent_date, parent_source, year_source = EventDateOf(events_by_id[source["parent_event_id"]], events_by_id)
	return DeriveEventDate(source["verbatimEventDate"], parent_date), source, year_source or parent_source


def EventRows(doc_id, events, citation, license_text):
	events_by_id = {event["event_id"]: event for event in events}
	rows = []
	for event in events:
		row = {"eventID": f"{doc_id}#{event['event_id']}",
			"parentEventID": f"{doc_id}#{event['parent_event_id']}" if event["parent_event_id"] else ""}
		for field, column in EVENT_COLUMNS.items():
			row[column] = CellText(event[field])
		# Null field: walk up to the first ancestor that prints it, unless not_inherited stops it
		inherited = []
		for field in INHERITED_EVENT_FIELDS:
			source = SourceEvent(event, field, events_by_id)
			if source is not None and source is not event:
				row[EVENT_COLUMNS[field]] = CellText(source[field])
				inherited.append(f"{field}:{source['event_id']}")
		row.update(CoordinateColumns(doc_id, event, events_by_id))
		# eventDate is ours, derived from the printed period, and says so in eventDate_derivation
		row["eventDate"], date_source, year_source = EventDateOf(event, events_by_id)
		if row["eventDate"]:
			row["eventDate_derivation"] = f"derived by merge.py from verbatimEventDate of {date_source['event_id']}" + (f", year from {year_source['event_id']}" if year_source else "")
		elif row["verbatimEventDate"]:
			row["eventDate_derivation"] = "not derived: printed period ambiguous or in a shape merge.py does not read"
		else:
			row["eventDate_derivation"] = ""
		row["countryCode"] = "BR"
		row["inherited"] = "; ".join(inherited)
		row["doc_id"] = doc_id
		row["origin"] = event.get("origin") or ""
		row["decision_ids"] = DecisionIds(event)
		row["bibliographicCitation"] = citation
		row["license"] = license_text
		rows.append(row)
	return rows


def main():
	# --out DIR keeps the folder's own CSVs untouched (test runs)
	out_dir = os.path.abspath(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else None
	schema = json.load(open(os.path.join(ROOT, "schema.json"), encoding="utf-8"))
	record_fields = schema["$defs"]["record"]["required"]
	event_fields = schema["$defs"]["event"]["required"]
	legacy_fields_filled = Counter()
	sources = json.load(open(os.path.join(ROOT, "sources.json"), encoding="utf-8"))
	documents_by_id = {document["id"]: document for document in sources["documents"]}

	shingles_by_doc = {}
	occurrence_rows = []
	event_rows = []
	stats = defaultdict(dict)
	adjudication_summaries = {}
	context_errors = Counter()
	for adjudicated_path in sorted(glob.glob(os.path.join(ROOT, "adjudicated", "*.json"))):
		doc_id = os.path.basename(adjudicated_path)[:-5]
		document = documents_by_id[doc_id]
		shingles_by_doc[doc_id] = LoadPdfWordShingles(os.path.join(ROOT, document["pdf_path"]))
		adjudicated = json.load(open(adjudicated_path, encoding="utf-8"))
		assert adjudicated["doc_id"] == doc_id
		# A document transcribed in an older schema has no 2.0 fields: they read as null, and the count is printed
		is_legacy = adjudicated.get("schema_version") != schema["version"]
		if is_legacy:
			for items, fields in ((adjudicated["events"], event_fields), (adjudicated["records"], record_fields)):
				for item in items:
					for field in fields:
						if field not in item:
							item[field] = None
							legacy_fields_filled[(adjudicated.get("schema_version"), field)] += 1
		citation, license_text = BuildCitation(document), BuildLicense(document)
		events_by_id = {event["event_id"]: event for event in adjudicated["events"]}
		# Every event has every schema field, and its parent is an event of the same document
		for event in adjudicated["events"]:
			assert all(field in event for field in event_fields), (doc_id, event.get("event_id"))
			assert event["parent_event_id"] is None or event["parent_event_id"] in events_by_id, (doc_id, event["event_id"])
			assert all(event[field] is None for field in event["not_inherited"] or []), (doc_id, event["event_id"], "not_inherited lists a filled field")
		event_rows += EventRows(doc_id, adjudicated["events"], citation, license_text)
		event_row_by_id = {row["eventID"]: row for row in event_rows if row["doc_id"] == doc_id}
		tables_by_id = {table["table_id"]: table for table in adjudicated["tables"]}
		document_symbols = [symbol for table in adjudicated["tables"] for symbol in (table.get("table_level_labels") or {}).get("symbols") or []]
		for record_number, record in enumerate(adjudicated["records"], start=1):
			# Every schema field is there, and the record points to an event, a table and a column of this document
			assert all(field in record for field in record_fields), (doc_id, record_number)
			# No filled field is lost on the way to the CSV (the 24 specimen codes of this round were, before the full reread)
			lost_fields = [field for field, value in record.items() if value not in (None, "", []) and field not in RECORD_COLUMNS and field not in RECORD_FIELDS_NOT_EXPORTED]
			assert not lost_fields, (doc_id, record_number, lost_fields)
			assert record["event_id"] in events_by_id, (doc_id, record_number, record["event_id"])
			assert record["table_id"] in tables_by_id, (doc_id, record_number, record["table_id"])
			columns_by_id = {column["column_id"]: column for column in tables_by_id[record["table_id"]].get("columns") or []}
			# A species-list line has no event column (miranda1982 Anexo 1, sandel2000 Anexo 1)
			assert not columns_by_id or record["column_id"] in columns_by_id or (record["column_id"] is None and record["value_kind"] == "list_line"), (doc_id, record_number, record["table_id"], record["column_id"])
			# An empty name cell is kept when it is illegible (rule 27) or prints no name at all (rule 12, name_status)
			# Total columns and derived metrics never become records (rules 9 and 21)
			assert (columns_by_id.get(record["column_id"]) or {}).get("role") not in ("total", "derived_metric"), (doc_id, record_number, record["table_id"], record["column_id"])
			assert record["verbatimScientificName"] or record["value_kind"] == "illegible" or record["name_status"] == "incomplete_in_print", (doc_id, record_number)
			event_id = f"{doc_id}#{record['event_id']}"
			event_row = event_row_by_id[event_id]
			# basisOfRecord from the material fate the event prints (inherited from the study event)
			# Only not_inherited can leave the material fate empty: the study event always has a class
			assert event_row["material_fate"] or doc_id in BASIS_OF_RECORD or (SourceEvent(events_by_id[record["event_id"]], "material_fate", events_by_id) is None and any(
				"material_fate" in (event["not_inherited"] or []) for event in adjudicated["events"])), f"{doc_id}: no material_fate on {record['event_id']} or its parents"
			basis_of_record, basis_source = BasisOfRecord(record, event_row["material_fate"])
			if doc_id in BASIS_OF_RECORD and record["occurrenceStatus"] != "absent":
				basis_of_record = BASIS_OF_RECORD[doc_id]
				basis_source = f"merge.py BASIS_OF_RECORD, schema {adjudicated.get('schema_version')} has no material_fate"
			row = {"occurrenceID": f"{doc_id}#{record_number}", "eventID": event_id, "basisOfRecord": basis_of_record,
				"basisOfRecord_source": basis_source, "eventDate": event_row["eventDate"],
				"eventDate_derivation": event_row["eventDate_derivation"]}
			for field, column in RECORD_COLUMNS.items():
				row[column] = CellText(record[field])
				if column == "scientificName":
					row["recordedBy"] = event_row["recordedBy"]
			table_symbols = (tables_by_id[record["table_id"]].get("table_level_labels") or {}).get("symbols") or []
			row["code_meaning"] = CodeMeaning(record["printed_code"], table_symbols, document_symbols) or record.get("code_meaning") or ""
			row["dynamicProperties"] = CellText(LineAttributes(record["line_attributes"], columns_by_id, table_symbols))
			# The header holds what the event does not: sex, month, weight class ('CAATINGA / M')
			row["column_header_as_printed"] = CellText((columns_by_id.get(record["column_id"]) or {}).get("header_as_printed"))
			row["column_header_meaning"] = HeaderMeaning(row["column_header_as_printed"], table_symbols)
			row["doc_id"] = doc_id
			row["page"] = record["page"]
			row["table_or_figure"] = record["table_or_figure"]
			row["origin"] = record.get("origin") or ""
			row["decision_ids"] = DecisionIds(record)
			row["bibliographicCitation"] = citation
			row["license"] = license_text
			occurrence_rows.append(row)
		# Pairs from the adjudicator, and the context audit. Both came with 2.1
		context_path = os.path.join(ROOT, "context", doc_id + ".json")
		assert is_legacy or os.path.exists(context_path), f"{doc_id}: no context audit in context/"
		if os.path.exists(context_path):
			for finding in json.load(open(context_path, encoding="utf-8"))["findings"]:
				if finding["wrong_side"] == "both":
					context_errors[doc_id] += 1
					print(f"context error shared by A and B: {doc_id} {finding['context_id']} {finding['field']}, {finding['records_affected']} records: {finding['fix']}")
		if not is_legacy:
			adjudication_summaries[doc_id] = adjudicated["adjudication_summary"]
		stats[doc_id]["final"] = len(adjudicated["records"])
		stats[doc_id]["events"] = len(adjudicated["events"])
		stats[doc_id]["tables"] = len(adjudicated["tables"])
		stats[doc_id]["record_tables"] = sum(1 for table in adjudicated["tables"] if table.get("table_level_labels"))
		stats[doc_id]["columns"] = sum(len(table.get("columns") or []) for table in adjudicated["tables"])

	event_columns = ["eventID", "parentEventID"] + list(EVENT_COLUMNS.values()) + ["coordinateUncertaintyInMeters", "coordinate_derivation", "coordinate_source_eventID", "eventDate", "eventDate_derivation", "countryCode",
		"inherited", "doc_id", "origin", "decision_ids", "bibliographicCitation", "license"]
	csv_dir = out_dir or ROOT
	os.makedirs(csv_dir, exist_ok=True)
	with open(os.path.join(csv_dir, "event.csv"), "w", encoding="utf-8", newline="") as output_file:
		writer = csv.DictWriter(output_file, fieldnames=event_columns)
		writer.writeheader()
		writer.writerows(event_rows)
	AddRepeatColumns(occurrence_rows)
	occurrence_columns = list(occurrence_rows[0].keys())
	with open(os.path.join(csv_dir, "occurrence.csv"), "w", encoding="utf-8", newline="") as output_file:
		writer = csv.DictWriter(output_file, fieldnames=occurrence_columns)
		writer.writeheader()
		writer.writerows(occurrence_rows)

	# Concatenate the decision files as they are, union of columns (the adjudicators wrote name/event in three ways)
	decision_rows = []
	decision_columns = ["source_file"]
	for decisions_path in sorted(glob.glob(os.path.join(ROOT, "adjudicated", "*_decisions.csv"))):
		for row in csv.DictReader(open(decisions_path, encoding="utf-8-sig", newline="")):
			row = {"source_file": "adjudicated/" + os.path.basename(decisions_path), **row}
			for key in row:
				if key not in decision_columns:
					decision_columns.append(key)
			decision_rows.append(row)
	for row in decision_rows:
		for column in decision_columns:
			row.setdefault(column, "")
	decisions_dir = out_dir or os.path.join(ROOT, "qa")
	os.makedirs(decisions_dir, exist_ok=True)
	with open(os.path.join(decisions_dir, "decisions.csv"), "w", encoding="utf-8", newline="") as output_file:
		writer = csv.DictWriter(output_file, fieldnames=decision_columns)
		writer.writeheader()
		writer.writerows(decision_rows)

	# Source text copied past 15 words, or quoted past 15 words, anywhere in the three files
	long_copies = []
	copies_by_text = {}  # The same remark or licence repeats in hundreds of rows, each text is searched once per document
	for file_name, rows, key_of in (("event.csv", event_rows, lambda row: row["eventID"]),
			("occurrence.csv", occurrence_rows, lambda row: row["occurrenceID"]),
			("qa/decisions.csv", decision_rows, lambda row: f"{row['source_file']} {row['diff_id']}")):
		for row in rows:
			for column, text in row.items():
				if column in NOT_SOURCE_TEXT:
					continue
				text_key = (row["doc_id"], text)
				if text_key not in copies_by_text:
					copies_by_text[text_key] = FindLongCopies(text, shingles_by_doc[row["doc_id"]])
				for copy in copies_by_text[text_key]:
					long_copies.append((file_name, key_of(row), column, copy))
	unique_copies = sorted({(file_name, key.split("#")[0] if file_name == "occurrence.csv" else key, column, copy) for file_name, key, column, copy in long_copies})
	print(f"long copies: {len(long_copies)} cells, {len(unique_copies)} distinct")
	for copy in unique_copies:
		print("  COPY", copy)

	# Per side and per category: field errors, omissions, spurious entries, names and numbers misread
	field_errors_by_side = Counter()
	error_types = Counter()
	error_examples = {}
	for doc_id in stats:
		a_document = json.load(open(os.path.join(ROOT, "A", doc_id + ".json"), encoding="utf-8"))
		b_document = json.load(open(os.path.join(ROOT, "B", doc_id + ".json"), encoding="utf-8"))
		doc_stats = stats[doc_id]
		doc_stats.update(a_records=len(a_document["records"]), b_records=len(b_document["records"]),
			a_events=len(a_document["events"]), b_events=len(b_document["events"]),
			a_tables=len(a_document["tables"]), b_tables=len(b_document["tables"]))
		counts = Counter()
		wrong = {(side, category): set() for side in "AB" for category in ("record", "event", "label", "inventory", "column", "checklist")}
		for row in decision_rows:
			if row["doc_id"] != doc_id:
				continue
			counts["decision_" + row["decision"]] += 1
			kind, field = row["kind"], row["field"]
			if kind.startswith("only_in") or kind == "missing_in_both":
				unit = field if field in ("event", "table", "column") else "record"
				if kind == "missing_in_both":
					for side in ("both", "A", "B"):
						counts[f"{side}_{unit}_omitted"] += 1
					continue
				present_side = kind[-1]
				missing_side = "B" if present_side == "A" else "A"
				if row["decision"] in (present_side + "_right", "ambiguous_print"):
					counts[f"{missing_side}_{unit}_omitted"] += 1
					error_type = row[missing_side.lower() + "_error_type"] or row[present_side.lower() + "_error_type"] or f"{unit}_omitted"
					error_types[(missing_side, error_type)] += 1
				elif row["decision"] == missing_side + "_right":
					counts[f"{present_side}_{unit}_spurious"] += 1
					error_types[(present_side, row[present_side.lower() + "_error_type"] or f"{unit}_spurious")] += 1
				else:
					counts[f"{present_side}_{unit}_optional"] += 1
				if unit == "record" and present_side == "A":
					counts["a_only_records"] += 1
				continue
			category = CategoryOf(row)
			for side in SideOfError(row["decision"]):
				counts[f"{side}_{category}_field_errors"] += 1
				wrong[(side, category)].add(row[side.lower() + "_index"] or row["a_index"] or row["b_index"])
				field_errors_by_side[(side, category, re.sub(r"^columns\.[^.]+\.", "", field))] += 1
				error_type = row[side.lower() + "_error_type"] or "(sem tipo)"
				error_types[(side, error_type)] += 1
				error_examples.setdefault((side, error_type), f"{doc_id[:14]} {row['table_or_figure']} {field}: {row['evidence'][:110]}")
				if category == "record" and field in NAME_FIELDS:
					counts[f"{side}_name_errors"] += 1
				if category == "record" and field in NUMBER_FIELDS:
					counts[f"{side}_number_errors"] += 1
				if category == "record" and field in HIGHER_TAXON_FIELDS:
					counts[f"{side}_higher_taxon_errors"] += 1
		doc_stats.update(counts)
		for (side, category), units in wrong.items():
			doc_stats[f"{side}_wrong_{category}"] = len(units)
		for side in "AB":
			# A table with a label, inventory or column error counts once
			doc_stats[f"{side}_wrong_table"] = len(wrong[(side, "label")] | wrong[(side, "inventory")] | wrong[(side, "column")])
		doc_stats["pairs"] = doc_stats["a_records"] - counts["a_only_records"]
		if doc_id in adjudication_summaries:
			summary = adjudication_summaries[doc_id]
			assert doc_stats["pairs"] == summary["pairs"], (doc_id, doc_stats["pairs"], summary)
			assert doc_stats["a_records"] == summary["pairs"] + summary["a_only_records"], (doc_id, doc_stats["a_records"], summary)
			assert doc_stats["b_records"] == summary["pairs"] + summary["b_only_records"], (doc_id, doc_stats["b_records"], summary)
		else:
			print(f"no adjudication_summary, pairs not checked: {doc_id}")
		doc_stats["required"] = doc_stats["pairs"] + counts["A_record_omitted"] + counts["B_record_omitted"] - counts["both_record_omitted"]

	totals = Counter()
	print("doc_id;final;required;pairs;events;tables;A_rec;B_rec;A_wrong_rec;B_wrong_rec;A_omit;B_omit;A_spur;B_spur;"
		"A_wrong_event;B_wrong_event;A_wrong_table;B_wrong_table;A_tab_omit;B_tab_omit;A_errors;B_errors;A_names;B_names;A_numbers;B_numbers")
	for doc_id, doc_stats in sorted(stats.items()):
		for key, value in doc_stats.items():
			totals[key] += value
		a_errors = doc_stats.get("decision_B_right", 0) + doc_stats.get("decision_both_wrong", 0) + doc_stats.get("decision_corrected", 0)
		b_errors = doc_stats.get("decision_A_right", 0) + doc_stats.get("decision_both_wrong", 0) + doc_stats.get("decision_corrected", 0)
		print(f"{doc_id};{doc_stats['final']};{doc_stats['required']};{doc_stats['pairs']};{doc_stats['events']};{doc_stats['tables']};"
			f"{doc_stats['a_records']};{doc_stats['b_records']};{doc_stats['A_wrong_record']};{doc_stats['B_wrong_record']};"
			f"{doc_stats.get('A_record_omitted', 0)};{doc_stats.get('B_record_omitted', 0)};{doc_stats.get('A_record_spurious', 0)};"
			f"{doc_stats.get('B_record_spurious', 0)};{doc_stats['A_wrong_event']};{doc_stats['B_wrong_event']};"
			f"{doc_stats['A_wrong_table']};{doc_stats['B_wrong_table']};{doc_stats.get('A_table_omitted', 0)};{doc_stats.get('B_table_omitted', 0)};"
			f"{a_errors};{b_errors};{doc_stats.get('A_name_errors', 0)};{doc_stats.get('B_name_errors', 0)};"
			f"{doc_stats.get('A_number_errors', 0)};{doc_stats.get('B_number_errors', 0)}")
	print(dict(sorted(totals.items())))

	# Accuracy per record, event and table, counting omissions, with and without the largest document
	largest_doc = max(stats, key=lambda doc_id: stats[doc_id]["required"])
	for side in ("A", "B"):
		required = totals["required"]
		omitted = totals[side + "_record_omitted"]
		wrong_records = totals[side + "_wrong_record"]
		paired = totals["pairs"]
		record_field_errors = totals[side + "_record_field_errors"]
		print(f"{side} records: right {required - omitted - wrong_records}/{required} = {100 * (required - omitted - wrong_records) / required:.1f}%"
			f" | omitted {omitted} | with error {wrong_records} | spurious {totals[side + '_record_spurious']}"
			f" | fields {record_field_errors}/{paired * COMPARED_RECORD_FIELD_COUNT} = {100 * record_field_errors / (paired * COMPARED_RECORD_FIELD_COUNT):.2f}%"
			f" | names misread {totals[side + '_name_errors']} | numbers misread {totals[side + '_number_errors']}"
			f" | family/order fields {totals[side + '_higher_taxon_errors']}")
		largest = stats[largest_doc]
		required_rest = required - largest["required"]
		right_rest = required_rest - (omitted - largest.get(side + "_record_omitted", 0)) - (wrong_records - largest[side + "_wrong_record"])
		print(f"{side} records without {largest_doc}: {right_rest}/{required_rest} = {100 * right_rest / required_rest:.1f}%")
		event_total = totals["events"]
		event_omitted = totals[side + "_event_omitted"]
		wrong_events = totals[side + "_wrong_event"]
		event_fields_compared = (event_total - event_omitted) * COMPARED_EVENT_FIELD_COUNT
		print(f"{side} events: right {event_total - event_omitted - wrong_events}/{event_total} = {100 * (event_total - event_omitted - wrong_events) / event_total:.1f}%"
			f" | omitted {event_omitted} | with error {wrong_events}"
			f" | fields {totals[side + '_event_field_errors']}/{event_fields_compared} = {100 * totals[side + '_event_field_errors'] / event_fields_compared:.2f}%")
		table_total = totals["tables"]
		table_omitted = totals[side + "_table_omitted"]
		wrong_tables = totals[side + "_wrong_table"]
		print(f"{side} tables: right {table_total - table_omitted - wrong_tables}/{table_total} = {100 * (table_total - table_omitted - wrong_tables) / table_total:.1f}%"
			f" | omitted {table_omitted} | spurious {totals[side + '_table_spurious']} | with error {wrong_tables}"
			f" | label fields {totals[side + '_label_field_errors']} | inventory fields {totals[side + '_inventory_field_errors']}"
			f" | column fields {totals[side + '_column_field_errors']} | checklist fields {totals[side + '_checklist_field_errors']}")
	print("field errors by side:", sorted(field_errors_by_side.items(), key=lambda item: -item[1]))
	print("error types by side:", sorted(error_types.items(), key=lambda item: -item[1]))
	for key, example in sorted(error_examples.items()):
		print("  EXAMPLE", key, example)
	print("decision rows:", len(decision_rows), Counter(row["decision"] for row in decision_rows))
	print("decision rows by category:", sorted(Counter((CategoryOf(row), row["decision"]) for row in decision_rows).items()))
	print("both_acceptable fields:", Counter(row["field"] for row in decision_rows if row["decision"] == "both_acceptable").most_common(12))
	print("origin:", Counter(row["origin"] for row in occurrence_rows))
	print("basisOfRecord:", Counter((row["basisOfRecord"], row["basisOfRecord_source"]) for row in occurrence_rows))
	print("eventDate:", sum(1 for row in event_rows if row["eventDate"]), "of", len(event_rows), "events,",
		sum(1 for row in occurrence_rows if row["eventDate"]), "of", len(occurrence_rows), "occurrences;",
		Counter((row["verbatimEventDate"], row["eventDate"]) for row in event_rows if row["verbatimEventDate"] and not row["inherited"].count("verbatimEventDate")).most_common(8))
	print("code_meaning joined from symbols:", sum(1 for row in occurrence_rows if row["code_meaning"]), "of",
		sum(1 for row in occurrence_rows if row["printed_code"]), "with printed_code")
	print("fields missing in older-schema documents, read as null:", dict(legacy_fields_filled))
	print("occurrenceStatus:", Counter(row["occurrenceStatus"] for row in occurrence_rows))
	print("value_kind:", Counter(row["value_kind"] for row in occurrence_rows))
	print("record_origin:", Counter(row["record_origin"] for row in occurrence_rows))
	print("individualCount filled:", sum(1 for row in occurrence_rows if row["individualCount"] != ""),
		"organismQuantity filled:", sum(1 for row in occurrence_rows if row["organismQuantity"] != ""))
	print("identificationQualifier filled:", sum(1 for row in occurrence_rows if row["identificationQualifier"]),
		"family:", sum(1 for row in occurrence_rows if row["family"]), "order:", sum(1 for row in occurrence_rows if row["order"]),
		"vernacularName:", sum(1 for row in occurrence_rows if row["vernacularName"]),
		"threat status:", sum(1 for row in occurrence_rows if row["threat_status_as_printed"]))
	print("source_inconsistency filled, occurrence:", sum(1 for row in occurrence_rows if row["source_inconsistency"]),
		"event:", sum(1 for row in event_rows if row["source_inconsistency"]))
	print("from text:", sum(1 for row in occurrence_rows if row["table_or_figure"] == "text"),
		"from figure:", sum(1 for row in occurrence_rows if row["table_or_figure"].lower().startswith("fig")))
	print("distinct names:", len({row["scientificName"] for row in occurrence_rows}),
		"per doc:", {doc_id[:14]: len({row["scientificName"] for row in occurrence_rows if row["doc_id"] == doc_id}) for doc_id in stats})
	print("eventType:", Counter(row["eventType"] for row in event_rows))
	# What GBIF asks for, per event and per occurrence (through its event)
	event_of = {row["eventID"]: row for row in event_rows}
	for column in ("verbatimCoordinates", "decimalLatitude", "verbatimEventDate", "habitat", "samplingProtocol", "samplingEffort",
			"recordedBy", "stateProvince", "municipality", "verbatimLocality"):
		filled_events = sum(1 for row in event_rows if row[column])
		filled_occurrences = sum(1 for row in occurrence_rows if event_of[row["eventID"]][column])
		print(f"event {column}: {filled_events}/{len(event_rows)} events, {filled_occurrences}/{len(occurrence_rows)} occurrences")
	print("coordinateUncertaintyInMeters:", sum(1 for row in event_rows if row["coordinateUncertaintyInMeters"] != ""), "events with a point of their own;",
		Counter(re.sub(r"\be\d+\b", "eN", row["coordinate_derivation"]) for row in event_rows if row["coordinate_derivation"]))
	print("context errors shared by A and B:", dict(context_errors))
	print("kingdom:", Counter(row["kingdom"] for row in occurrence_rows))
	print("not_inherited:", Counter(field for row in event_rows for field in json.loads(row["not_inherited"] or "[]")))
	print("inherited:", Counter(entry.split(":")[0] for row in event_rows for entry in row["inherited"].split("; ") if entry))
	print("empty decision_ids:", sum(1 for row in occurrence_rows if not row["decision_ids"]))

	# Self-check: every adjudicated record once, every occurrence points to an event, and no long copy is left
	assert len(occurrence_rows) == sum(doc_stats["final"] for doc_stats in stats.values())
	assert len({row["occurrenceID"] for row in occurrence_rows}) == len(occurrence_rows)
	assert len(event_of) == len(event_rows)
	assert all(row["eventID"] in event_of for row in occurrence_rows)
	assert all(not row["parentEventID"] or row["parentEventID"] in event_of for row in event_rows)
	assert all(row["basisOfRecord"] in ("HumanObservation", "PreservedSpecimen", "MachineObservation") for row in occurrence_rows)
	assert all(row["occurrenceStatus"] in ("present", "absent") for row in occurrence_rows)
	assert len(decision_rows) == sum(sum(1 for _ in csv.DictReader(open(path, encoding="utf-8-sig"))) for path in glob.glob(os.path.join(ROOT, "adjudicated", "*_decisions.csv")))
	# A 16-word copy is caught, a 15-word copy is not, and a 16-word quote is caught even when it is not in the PDF
	test_words = [f"w{index}" for index in range(30)]
	test_shingles = {tuple(test_words[index:index + MAX_QUOTE_WORDS + 1]) for index in range(len(test_words) - MAX_QUOTE_WORDS)}
	assert CopiedRuns(" ".join(test_words[:16]) + " x", test_shingles) == [" ".join(test_words[:16])]
	assert CopiedRuns(" ".join(test_words[:15]) + " x", test_shingles) == []
	assert LongQuotes("as in '" + " ".join(["z"] * 16) + "' here") and not LongQuotes("B's and '" + " ".join(["z"] * 15) + "'")
	# A dict repr with a long string of our own words is not a quote, but a long quote inside one of its strings still is
	assert not FindLongCopies(repr({"notes": " ".join(["z"] * 16)}), set())
	assert FindLongCopies(repr({"notes": "p3 says '" + " ".join(["z"] * 16) + "'"}), set())
	# table_id on a record row (r51) is a record error, on a table row (k5) an inventory error
	table_id_row = {"field": "table_id", "table_or_figure": "Anexo I", "kind": "wording", "a_index": "r51", "b_index": "r51"}
	assert CategoryOf(table_id_row) == "record"
	assert CategoryOf({**table_id_row, "a_index": "k5", "b_index": "k5"}) == "inventory"
	self_check()
	assert not long_copies, f"{len(long_copies)} cells copy more than {MAX_QUOTE_WORDS} words of the source: rewrite them in adjudicated/"


def self_check():
	# A child event with no date takes its parent's and says so; the printed coordinate never passes down, the decimal one
	# does with its source and no uncertainty
	test_events = [{"event_id": "e1", "parent_event_id": None, **{field: None for field in EVENT_COLUMNS}},
		{"event_id": "e2", "parent_event_id": "e1", **{field: None for field in EVENT_COLUMNS}}]
	test_events[0].update(verbatimEventDate="março de 2013", verbatimCoordinates="18°30'S, 57°15'W", samplingProtocol="rede", municipality="Corumbá")
	study, child = EventRows("t", test_events, "", "")
	assert (study["decimalLatitude"], study["decimalLongitude"], study["coordinate_source_eventID"]) == (-18.5, -57.25, "t#e1")
	assert 2400 < study["coordinateUncertaintyInMeters"] < 2625
	assert child["decimalLatitude"] == -18.5 and child["coordinate_source_eventID"] == "t#e1" and child["coordinateUncertaintyInMeters"] == ""
	assert "point of the parent event" in child["coordinate_derivation"] and child["samplingProtocol"] == "rede"
	# not_inherited stops the field here and for the events below; another municipality stops the point
	test_events[1]["not_inherited"] = ["samplingProtocol", "verbatimCoordinates"]
	test_events.append({**test_events[1], "event_id": "e3", "parent_event_id": "e2", "not_inherited": []})
	for blocked in EventRows("t", test_events, "", "")[1:]:
		assert blocked["samplingProtocol"] == "" and blocked["decimalLatitude"] == "" and blocked["verbatimEventDate"] == "março de 2013"
	test_events[1].update(not_inherited=[], municipality="Miranda")
	assert EventRows("t", test_events, "", "")[1]["decimalLatitude"] == ""
	test_events[1].update(municipality=None)
	child = EventRows("t", test_events, "", "")[1]
	assert child["verbatimEventDate"] == "março de 2013" and "verbatimEventDate:e1" in child["inherited"] and child["verbatimCoordinates"] == ""
	assert child["eventDate"] == "2013-03" and child["eventDate_derivation"].endswith("of e1")
	half_pair = [{**test_events[0], "verbatimCoordinates": "-5.907909,-47403158", "decimalLatitude": -5.907909}]
	assert EventRows("t", half_pair, "", "")[0]["decimalLatitude"] == "" and EventRows("t", half_pair, "", "")[0]["verbatimCoordinates"]
	# eventDate: the pilot's printed periods, and the ambiguous ones stay empty
	assert DeriveEventDate("entre março e junho de 2013") == "2013-03/2013-06"
	assert DeriveEventDate("entre julho de 2002 e junho de 2003") == "2002-07/2003-06"
	assert DeriveEventDate("31 dias, compreendido entre 3 de maio e 16 de junho de 2006") == "2006-05-03/2006-06-16"
	assert DeriveEventDate("2004") == "2004" and DeriveEventDate("2002 a 2003") == "2002/2003"
	assert DeriveEventDate("dezembro a março de 1981") == ""  # which December?
	assert DeriveEventDate("iniciados em 1999 ... concluídos em 2001 ... sempre no período entre julho e dezembro") == ""
	assert DeriveEventDate("iniciados em 1999 ... sempre no período entre julho e dezembro") == ""
	# The shapes added in 2.1
	assert DeriveEventDate("início em julho de 2012 e término em junho de 2013") == "2012-07/2013-06"
	assert DeriveEventDate("2015-2016") == "2015/2016" and DeriveEventDate("2018 / Outubro") == "2018-10"
	assert DeriveEventDate("julho/ 2006 a novembro/ 2007") == "2006-07/2007-11"
	assert DeriveEventDate("novembro de 1993 e de janeiro de 1994") == "1993-11/1994-01"
	assert DeriveEventDate("13/x/2016") == "2016-10-13" and DeriveEventDate("14/01/10") == "" and DeriveEventDate("31/02/2010") == ""
	assert DeriveEventDate("Mar.") == "" and DeriveEventDate("Mar.", "2008-03/2008-08") == "2008-03"
	assert DeriveEventDate("14/01", "2010-01/2010-03") == "2010-01-14" and DeriveEventDate("Dez.", "2010-01/2010-03") == ""
	assert DeriveEventDate("de outubro a março", "2012-07/2013-06") == "2012-10/2013-03"
	assert DeriveEventDate("de abril a setembro", "2012-07/2013-06") == ""  # half in each year
	assert DeriveEventDate("julho", "2012-07/2013-07") == "" and DeriveEventDate("janeiro, fevereiro e março", "2017") == ""
	# Coordinates as the first two rounds printed them, and the ones that must be refused
	assert ParseCoordinates("7o 2’ 20” S e Longitude 37º 26’ 43” W")[:2] == (-7.038889, -37.445278)
	assert ParseCoordinates("48° 11’ 19”W e 18° 38’ 35”S")[:2] == (-18.643056, -48.188611)
	assert ParseCoordinates("S 9º 41’ 39.61”, W 66º 40’ 30.12")[:2] == (-9.694336, -66.675033)
	assert ParseCoordinates("10°20’19.3’’S; 67°29’06.2’’W")[:2] == (-10.338694, -67.485056)
	assert ParseCoordinates("1° 3’17” de Latitude S e 46º 45’54” de Longitude O de Greenwich")[:2] == (-1.054722, -46.765)
	assert ParseCoordinates("5º05`S e 42°49`W")[:2] == (-5.083333, -42.816667)
	for refused in ("42°40’ e 40°20’W e 20°33’ e 21°00’S", "9⁰ 23’ 934”S e 62⁰ 01’ 090” W", "20°08'49\"S/45°40'60\"O", "22K 0456789 E 7890123 N", "18°14' e 55°40'"):
		assert ParseCoordinates(refused)[0] is None and ParseCoordinates(refused)[4], refused
	# Day ranges inside one month, and two-digit years read against the parent period
	assert DeriveEventDate("3 a 7 de outubro de 2021") == "2021-10-03/2021-10-07" and DeriveEventDate("7 e 8 de abril de 2009") == "2009-04-07/2009-04-08"
	assert DeriveEventDate("3 e 16 de junho de 2006") == "" and DeriveEventDate("5, 6 e 7 de abril de 2009") == "" and DeriveEventDate("7 a 3 de abril de 2009") == ""
	assert DeriveEventDate("26/04/05", "2005-04/2005-09") == "2005-04-26" and DeriveEventDate("08/03/05", "2005-04/2005-09") == ""
	assert DeriveEventDate("07/03/04", "2003/2004") == "2004-03-07" and DeriveEventDate("26/04/05") == ""
	# Licence and citation: what the page shows, never more
	test_document = {"id": "t", "repository": "Repositório da UFX", "type": "TCC", "year": "2024", "title": "Aves /", "record_url": "u", "citation": None,
		"authors": ["SILVA, M. P.", "SILVA, Maria Pereira de."], "publisher_copyright_in_pdf": "no copyright or licence line found", "license_shown": "Acesso Aberto; CC0 1.0 Universal"}
	assert BuildCitation(test_document) == "SILVA, Maria Pereira de. Aves. 2024. Trabalho de Conclusão de Curso - UFX. Disponível em: u"
	assert BuildLicense(test_document).startswith("CC0 1.0 (") and "imprime" not in BuildLicense(test_document)
	assert BuildLicense({**test_document, "license_shown": "openAccess; CC BY-NC-ND 3.0 BR"}).startswith("CC BY-NC-ND 3.0 BR (")
	assert "o item só diz 'Acesso Aberto'" in BuildLicense({**test_document, "license_shown": "Acesso Aberto (no other licence shown)"})
	assert BuildLicense({**test_document, "license_shown": "none shown"}).startswith("nenhuma licença")
	assert DeriveEventDate("Dia 1") == "" and DeriveEventDate("31 de fevereiro de 2006") == ""
	# code_meaning: the table's symbol first, the document's next, several codes split
	symbols = [{"symbol": "n", "meaning_as_printed": "campo de A.P. Nunes"}, {"symbol": "t", "meaning_as_printed": "campo de F. Tizianel"}]
	assert CodeMeaning("n", symbols, []) == "campo de A.P. Nunes" and CodeMeaning("n", [], symbols) == "campo de A.P. Nunes"
	assert HeaderMeaning("n/t", symbols) == "n: campo de A.P. Nunes | t: campo de F. Tizianel" and HeaderMeaning("Caat. / t.", symbols) == "t: campo de F. Tizianel"
	numbered = [{"symbol": "1", "meaning_as_printed": "2004"}, {"symbol": "Dep = 1", "meaning_as_printed": "independente"}]
	assert [LineAttributes([{"column_id": "c1", "value_as_printed": "1"}], {"c1": {"header_as_printed": header}}, numbered)[0].get("code_meaning") for header in ("Dep", "Ano")] == ["independente", None]
	assert HeaderMeaning("CAATINGA / n", symbols) == "n: campo de A.P. Nunes" and HeaderMeaning("", symbols) == ""
	assert LineAttributes([{"column_id": "c1", "value_as_printed": "t"}], {"c1": {"header_as_printed": "Fonte"}}, symbols) == [
		{"column_id": "c1", "value_as_printed": "t", "header_as_printed": "Fonte", "code_meaning": "campo de F. Tizianel"}]
	assert BasisOfRecord({"occurrenceStatus": "absent", "recording_method_as_printed": None}, "deposited_in_collection")[0] == "HumanObservation"
	assert BasisOfRecord({"occurrenceStatus": "present", "recording_method_as_printed": "armadilhas fotográficas"}, None)[0] == "MachineObservation"
	assert CodeMeaning("n t", symbols, []) == "n: campo de A.P. Nunes | t: campo de F. Tizianel" and CodeMeaning("SCS", symbols, []) == ""


if __name__ == "__main__":
	if "--check" in sys.argv:
		self_check()
	else:
		main()
