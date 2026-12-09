# Opening data

## Opening data

Agree a **cut-off date** with the client and the accountant; every opening figure is "as of" that date.

**Opening balances**
* One opening journal entry from the trial balance of the old system at cut-off, validated by the
  client's accountant before posting.
* Receivable and payable accounts are **not** opened as a total: open customer invoices and open vendor
  bills are imported individually (partner, number, date, due date, amount remaining), so they can be
  paid and reconciled in Odoo. Their counterpart is a temporary opening account that the opening entry
  balances.
* Bank balances must match the first bank statement imported in Odoo.

**Opening stock**
* Quantities per product and location, with lot or serial number and expiry date where tracked, imported
  as an inventory count and applied at cut-off.
* The valuation must match the accounting stock balance; agree with the accountant which side carries
  the value so it is not counted twice.

**Checks before go-live**
* Trial balance in Odoo = trial balance of the old system at cut-off.
* Aged receivables and payables in Odoo = the old system's.
* Stock quantity and value per product match the count.
* The client signs the reconciliation; it is part of the go/no-go (`odoo-impl-go-live`).
