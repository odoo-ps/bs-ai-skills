# File checks

## File checks

Run `scripts/check_import.py <file> [--key <column>] [--required <col,col>] [--allowed <col>=<file.txt>]`
first; it reports the mechanical issues and writes a corrected copy. Then check what the script cannot.

**Mechanical (the script):**
* encoding, separator, empty rows and columns, header duplicates;
* leading and trailing spaces, double spaces, non-breaking spaces;
* duplicate rows, duplicate values in the key column (`id`, internal reference, barcode);
* empty values in required columns;
* numbers written with thousands separators or a comma decimal, dates in mixed formats;
* values outside an allowed list (units, categories, countries, taxes) when the list is given.

**Against the database (MCP read, or the consultant):**
* column names exist on the model in this version;
* related records exist (category, tax, unit, supplier, account) under the exact name or External ID;
* External IDs that already exist: the import will update those records, say so;
* selection values are valid technical values.

**Business (ask, never fix):**
* same reference with different names or prices; prices of zero; missing costs;
* products sold but not purchasable when they should be; tracking (lot, serial) inconsistent with the
  flows agreed;
* contacts without a country or VAT number when the localisation needs them.

## Report

* For the consultant: per file, the number of rows, what was fixed automatically, what blocks, what is
  a business question.
* For the client, in their language: a numbered list of corrections, each with the row and column,
  the problem and what is expected. No technical vocabulary.
