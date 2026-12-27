# Check transcriptions, adjudicated files and context audits against their schema
# Usage: python -P method/check_schema.py [file.json ...]   (exit 1 when a file fails; with no file only the self-check runs:
# the schema is valid, a tiny transcription passes, a broken one fails). With -I: python -I -c "import site, sys, runpy; sys.path.append(site.getusersitepackages()); runpy.run_path(r'method/check_schema.py', run_name='__main__')"   (jsonschema lives in the user site)
import json, copy, pathlib, sys
from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parent.parent
schema = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)
context_schema = json.loads((ROOT / "context_schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(context_schema)
context_validator = Draft202012Validator(context_schema)


def errors_of(document):
	# A context audit has contexts[], a transcription has records[]. Two rules a JSON schema cannot say come after it
	if "contexts" in document:
		return [f"{list(error.path)}: {error.message[:200]}" for error in context_validator.iter_errors(document)]
	found = [f"{list(error.path)}: {error.message[:200]}" for error in validator.iter_errors(document)]
	for event in document.get("events", []):
		found += [f"{event.get('event_id')}: {field} is filled and also in not_inherited" for field in event.get("not_inherited") or [] if event.get(field) is not None]
	roles = {(table.get("table_id"), column.get("column_id")): column.get("role") for table in document.get("tables", []) for column in table.get("columns") or []}
	for record in document.get("records", []):
		role = roles.get((record.get("table_id"), record.get("column_id")))
		if role in ("total", "derived_metric"):
			found.append(f"{record.get('record_id')}: record in a {role} column")
	return found


# One point of the Taquari fish matrix (Anexo I, p19), cut down to one cell
EVENT_NULLS = {key: None for key in ["event_label_as_printed", "verbatimLocality", "municipality", "stateProvince", "country", "verbatimCoordinates", "verbatimCoordinateSystem", "decimalLatitude", "decimalLongitude", "geodeticDatum", "verbatimElevation", "verbatimEventDate", "habitat", "samplingProtocol", "samplingEffort", "sampleSize_as_printed", "recordedBy_as_printed", "material_fate", "material_fate_as_printed", "source_inconsistency", "notes"]}
study = dict(EVENT_NULLS, event_id="e1", parent_event_id=None, event_level="study", verbatimEventDate="entre março e junho de 2013", material_fate="released_or_observed", material_fate_as_printed="identificados no campo, fotografados e soltos", not_inherited=[], field_pages={"verbatimEventDate": 7, "material_fate_as_printed": 9})
point = dict(EVENT_NULLS, event_id="e2", parent_event_id="e1", event_level="point", event_label_as_printed="1", verbatimCoordinates="18°14'10\"S - 55°40'41\"O", habitat="Rio Taquari", not_inherited=["samplingProtocol"], field_pages={"verbatimCoordinates": 8, "habitat": 8})
labels = {"row_identity": "espécies com cabeçalhos de ordem e família", "column_axis": "events", "presence_shown_as": "count", "absence_shown_as": None, "symbols": [], "quantity_meaning": "abundâncias, caption p19", "heading_levels": ["ORDEM", "Família"], "threat_list_as_printed": None, "footnotes": [], "source_inconsistency": None}
columns = [
	{"column_id": "c1", "header_as_printed": "Táxon", "role": "taxon_name", "event_id": None, "organismQuantityType_as_printed": None, "notes": None},
	{"column_id": "c2", "header_as_printed": "Estação / A / Pontos / 1", "role": "event_count", "event_id": "e2", "organismQuantityType_as_printed": "abundâncias", "notes": None},
]
table = {"table_id": "k1", "page": 19, "label": "Anexo I", "kind": "occurrence_matrix", "caption_summary": None, "event_ids": ["e2"], "data_cells": 1, "transcribed": 1, "skipped_cells": 0, "skipped_reason": None, "table_level_labels": labels, "columns": columns}
record = {"record_id": "r1", "event_id": "e2", "table_id": "k1", "column_id": "c2", "row_index": 1, "position_in_cell": 1, "event_detail_as_printed": None, "page": 19, "table_or_figure": "Anexo I", "value_kind": "count", "kingdom": "Animalia", "verbatimScientificName": "Abramites hypselonotus (Günther1868)", "identificationQualifier": None, "name_in_full_as_printed": None, "name_in_full_page": None, "name_status": None, "family_as_printed": "Anostomidae", "family_source": "heading_row", "order_as_printed": "CHARACIFORMES", "order_source": "heading_row", "higher_group_as_printed": None, "vernacularName": None, "occurrenceStatus": "present", "individualCount": None, "organismQuantity": 4, "organismQuantityType": "abundâncias", "value_as_printed": "4", "printed_code": None, "record_origin": "this_study", "cited_source_as_printed": None, "recording_method_as_printed": None, "voucher_as_printed": None, "threat_status_as_printed": None, "threat_status_source_as_printed": None, "line_attributes": [], "source_inconsistency": None, "notes": None}
checklist = {
	"events": [{"event_id": "e1", "field": "verbatimEventDate", "status": "filled", "page": 7}, {"event_id": "e2", "field": "verbatimEventDate", "status": "inherited", "page": 7}],
	"tables": [{"table_id": "k1", "symbols_in_cells": [], "symbols_with_meaning": [], "heading_rows_carried": True, "event_columns": 1, "event_columns_with_event_id": 1, "derived_or_total_cells_skipped": 0, "attribute_columns_in_line_attributes": None}],
	"rows": [{"table_id": "k1", "taxon_lines_printed": 1, "distinct_row_index_in_records": 1, "lines_without_records": [], "rows_match": True}],
	"codes": [],
	"other_methods": [{"event_id": "e2", "as_printed": "fora das parcelas", "page": 8}],
	"totals": {"tables": 1, "data_cells": 1, "transcribed": 1, "skipped_cells": 0, "records": 1, "events": 2, "every_table_closes": True},
}
good = {"doc_id": "freydargas2014-peixes-taquari-pantanal-ms", "transcriber": "A", "schema_version": schema["version"], "events": [study, point], "tables": [table], "records": [record], "end_checklist": checklist}
assert not errors_of(good), errors_of(good)

# A computed decimal latitude is allowed by type, but a wrong occurrenceStatus or a missing page must fail
bad = copy.deepcopy(good)
bad["records"][0]["occurrenceStatus"] = "probably present"
del bad["records"][0]["page"]
assert len(list(validator.iter_errors(bad))) >= 2

# 2.0: code_meaning left the record, 'mixed' left record_origin, and the material fate is a closed class
old_style = copy.deepcopy(good)
old_style["records"][0]["code_meaning"] = "presente"
old_style["records"][0]["record_origin"] = "mixed"
old_style["events"][0]["material_fate"] = "probably kept"
assert len(list(validator.iter_errors(old_style))) >= 3

# 2.1: each of these alone must fail
def broken(change):
	document = copy.deepcopy(good)
	change(document)
	return errors_of(document)


assert broken(lambda each: each["records"][0].update(order_as_printed="CARNIVORA (12)"))
assert not broken(lambda each: each["records"][0].update(family_as_printed="Anatidae Leach, 1820", order_as_printed="Ord (1815)"))
assert broken(lambda each: each["events"][1].update(verbatimEventDate="Dia 14"))
assert broken(lambda each: each["events"][0].update(field_pages={"sampleSize": 7}))
assert broken(lambda each: each["events"][1].update(not_inherited=["habitat"]))
assert broken(lambda each: each["tables"][0]["columns"][1].update(role="total"))
assert broken(lambda each: each["records"][0].pop("kingdom"))
# The adjudicator's keys pass, and the adjudicated file must carry its summary
provenance = {"origin": "both", "decision_ids": ["D0001"]}
def adjudicate(each):
	each.update(transcriber="adjudicated", adjudicated_on="2026-12-26", origin_rule="Base is A")
	for item in (each["events"][0], each["tables"][0], each["records"][0]):
		item.update(provenance)
assert broken(adjudicate)
assert not broken(lambda each: (adjudicate(each), each.update(adjudication_summary={"pairs": 1, "a_only_records": 0, "b_only_records": 0})))
# Context audit: a printed value needs its page
nothing, printed = {"as_printed": None, "page": None}, {"as_printed": "rede entomológica", "page": 11}
context = {"doc_id": good["doc_id"], "contexts": [{"context_id": "x1", "what": "coleta de abelhas", "place": nothing, "date": nothing, "method": printed, "effort": nothing, "material_fate": nothing,
	"belongs": [{"label": "Tabela 1", "page": 17, "part": None}], "event_ids": [], "notes": None}], "findings": []}
assert not errors_of(context), errors_of(context)
context["contexts"][0]["method"] = {"as_printed": "rede entomológica", "page": None}
assert errors_of(context)
print("schema ok:", schema["version"], len(schema["rules"]), "rules")

failed = 0
for path in sys.argv[1:]:
	document_errors = errors_of(json.loads(pathlib.Path(path).read_text(encoding="utf-8")))
	failed += bool(document_errors)
	print(path, "ok" if not document_errors else f"{len(document_errors)} errors")
	for each in document_errors[:20]:
		print("  ", each)
sys.exit(1 if failed else 0)
