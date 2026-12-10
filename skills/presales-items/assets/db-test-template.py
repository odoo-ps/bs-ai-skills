# Ref <ref> - <short title>, Odoo <version> <edition> (odoo shell, fictitious data only).
# Claim: <the statement of the Functional answer this script checks>.
# Scenario: <steps and expected figures>.
#
# Copy this file to tests/ref-<ref>.py next to the output workbook and replace the
# example below. Rules: references/db-tests.md. Run with scripts/dbtest.py run,
# which rolls back everything the script wrote.
results = []


def check(label, ok, detail=""):
    """One expectation of the claim. Print NOTE lines for facts worth reporting."""
    results.append(ok)
    print(("PASS" if ok else "FAIL"), "-", label, detail)


# --- Example: FIFO valuation per product category (modules: purchase, stock_account) ---
categ = env["product.category"].create({"name": "Test FIFO", "property_cost_method": "fifo", "property_valuation": "real_time"})
product = env["product.product"].create({"name": "Test product", "is_storable": True, "categ_id": categ.id})
vendor = env["res.partner"].create({"name": "Test vendor"})


def receive(qty, price):
    po = env["purchase.order"].create({"partner_id": vendor.id, "order_line": [(0, 0, {"product_id": product.id, "product_qty": qty, "price_unit": price})]})
    po.button_confirm()
    po.picking_ids.move_ids.quantity = qty
    po.picking_ids.button_validate()


receive(10, 10.0)
receive(10, 12.0)
product.invalidate_recordset()
check("two receipts valued 10x10 + 10x12 = 220", round(product.total_value, 2) == 220.0, product.total_value)

out_type = env.ref("stock.picking_type_out")
customers = env.ref("stock.stock_location_customers")
# Field names change between versions: stock.move unit is product_uom up to 19.0, uom_id from 20.0.
move_uom = "uom_id" if "uom_id" in env["stock.move"]._fields else "product_uom"
out = env["stock.picking"].create({
    "picking_type_id": out_type.id, "location_id": out_type.default_location_src_id.id, "location_dest_id": customers.id,
    "move_ids": [(0, 0, {"product_id": product.id, "product_uom_qty": 15, move_uom: product.uom_id.id,
                         "location_id": out_type.default_location_src_id.id, "location_dest_id": customers.id})],
})
out.action_confirm()
out.move_ids.quantity = 15
out.button_validate()
product.invalidate_recordset()
check("after delivering 15, the 5 left are valued at the newest price: 60", round(product.total_value, 2) == 60.0, product.total_value)
# --- End of example ---

print("RESULT:", "PASS" if results and all(results) else "FAIL")
