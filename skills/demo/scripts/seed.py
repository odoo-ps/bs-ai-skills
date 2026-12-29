# ruff: noqa: F821  (`env` is given by `odoo-bin shell`)
"""Helpers to configure a test database and fill it with fictitious data, run inside `odoo-bin shell`.

`run.py` puts this file in front of the phase script, so the script only calls these helpers with `env` in scope.
Each helper is written against the pitfalls met on saas-19.x (references/build.md):
- units set explicitly on BoMs and MOs;
- manufacturing orders closed in the order of the official tests;
- component lots taken from what is in stock, earliest expiry first, split over lots when one is not enough;
- every validation checked: a wizard instead of "done" (consumption, expiry, backorder) stops the script with
  its reason instead of passing silently.
Lookups by name make a helper safe to call twice in the same database.
"""

from datetime import timedelta

from odoo import fields

NOW = fields.Datetime.now()
# Close documents the way a user who confirms every warning would: no consumption, expiry or backorder wizard.
DONE_CONTEXT = {'skip_backorder': True, 'mo_ids_to_backorder': [], 'skip_consumption': True, 'skip_expired': True,
                'skip_sms': True}


def days(n):
    return NOW + timedelta(days=n)


def ref(xmlid):
    return env.ref(xmlid)


def _get_or_create(model, domain, vals):
    return env[model].search(domain, limit=1) or env[model].create(vals)


def _ensure_done(record, result, what):
    """Stop with the reason when Odoo answered with a wizard instead of closing the document."""
    if record.state != 'done':
        wizard = result.get('res_model') if isinstance(result, dict) else result
        raise RuntimeError(f"{what} {record.display_name} not done (state {record.state}, Odoo asked: {wizard})")


def settings(**vals):
    """Tick settings by their field name, e.g. settings(group_stock_production_lot=True)."""
    env['res.config.settings'].create(vals).execute()


def company(name, country_code, chart=None, **vals):
    """Name, country and currency of the company; load the country's chart before any accounting entry."""
    c = env.company
    country = env['res.country'].search([('code', '=', country_code)], limit=1)
    c.write({'name': name, 'country_id': country.id, **vals})
    if chart and c.chart_template != chart:
        env['account.chart.template'].try_loading(chart, c, install_demo=False)
    return c


def user(name, login, groups, lang='fr_BE', tz='Europe/Brussels'):
    field = 'group_ids' if 'group_ids' in env['res.users']._fields else 'groups_id'
    ids = [ref(g).id for g in ['base.group_user', *groups]]
    return _get_or_create('res.users', [('login', '=', login)], {
        'name': name, 'login': login, 'password': login, 'lang': lang, 'tz': tz, field: [(6, 0, ids)]})


def category(name, cost_method='average'):
    """Product category; stock valued periodically unless the accountant asked otherwise."""
    fields_ = env['product.category']._fields
    vals = {'name': name}
    if 'property_valuation' in fields_:  # only with Inventory valuation (stock_account)
        periodic = next(v for v, _ in fields_['property_valuation'].selection if v != 'real_time')
        vals.update(property_cost_method=cost_method, property_valuation=periodic)
    return _get_or_create('product.category', [('name', '=', name)], vals)


def partner(name, city='', country_code='BE', email='', company=True, **vals):
    country = env['res.country'].search([('code', '=', country_code)], limit=1)
    return _get_or_create('res.partner', [('name', '=', name)], {
        'name': name, 'is_company': company, 'city': city, 'country_id': country.id, 'email': email, **vals})


def product(name, categ, uom='uom.product_uom_unit', tracking='none', vendor=None, cost=0.0, lead=7,
            price=0.0, expiry_days=0, sale=False, purchase=True, storable=True):
    """A product with its unit, tracking, expiry, sale price and, when bought, its vendor line."""
    found = env['product.product'].search([('name', '=', name)], limit=1)
    if found:
        return found
    unit = ref(uom)
    vals = {'name': name, 'type': 'consu', 'is_storable': storable, 'categ_id': categ.id, 'uom_id': unit.id,
            'tracking': tracking, 'sale_ok': sale, 'purchase_ok': purchase, 'standard_price': cost,
            'list_price': price}
    if 'uom_po_id' in env['product.template']._fields:
        vals['uom_po_id'] = unit.id
    if expiry_days:
        vals.update(use_expiration_date=True, expiration_time=expiry_days)
    # Keep only the fields this database has (e.g. no tracking or is_storable without Inventory).
    known = env['product.product']._fields
    if 'tracking' in known and 'none' not in dict(known['tracking'].selection):
        vals['tracking'] = tracking if tracking in ('lot', 'serial') else False   # 20.0+: False = not tracked
    p = env['product.product'].create({k: v for k, v in vals.items() if k in known})
    if vendor:
        env['product.supplierinfo'].create({
            'partner_id': vendor.id, 'product_tmpl_id': p.product_tmpl_id.id, 'price': cost, 'delay': lead})
    return p


def bom(prod, qty, code, lines, kind='normal'):
    """Bill of materials; the unit is set on the BoM and on every line (not inherited on saas-19.x)."""
    return _get_or_create('mrp.bom', [('product_tmpl_id', '=', prod.product_tmpl_id.id), ('code', '=', code)], {
        'product_tmpl_id': prod.product_tmpl_id.id, 'product_qty': qty, 'code': code, 'type': kind,
        'uom_id': prod.uom_id.id,
        'bom_line_ids': [(0, 0, {'product_id': p.id, 'product_qty': q, 'uom_id': p.uom_id.id}) for p, q in lines]})


def lot(prod, name, expiry=None):
    vals = {'name': name, 'product_id': prod.id, 'company_id': env.company.id}
    if expiry and 'expiration_date' in env['stock.lot']._fields:
        vals['expiration_date'] = expiry
    return _get_or_create('stock.lot', [('name', '=', name), ('product_id', '=', prod.id)], vals)


def warehouse():
    return env['stock.warehouse'].search([('company_id', '=', env.company.id)], limit=1)


def location(name, parent=None):
    parent = parent or warehouse().lot_stock_id
    return _get_or_create('stock.location', [('name', '=', name), ('location_id', '=', parent.id)],
                          {'name': name, 'location_id': parent.id, 'usage': 'internal'})


def putaway(categ, destination):
    return _get_or_create('stock.putaway.rule', [('category_id', '=', categ.id)], {
        'location_in_id': warehouse().lot_stock_id.id, 'location_out_id': destination.id, 'category_id': categ.id,
        'company_id': env.company.id})


def stock(prod, qty, lot_name=None, expiry=None, loc=None):
    """Stock set to `qty` through an inventory adjustment (on a lot when given); calling it again resets it."""
    lot_ = lot(prod, lot_name, expiry) if lot_name else None
    env['stock.quant'].with_context(inventory_mode=True).create({
        'product_id': prod.id, 'location_id': (loc or warehouse().lot_stock_id).id, 'inventory_quantity': qty,
        'lot_id': lot_.id if lot_ else False}).action_apply_inventory()
    return lot_


def _validate(picking, lots=None):
    """Validate a receipt or a delivery in full: incoming tracked lines get `lots`; a delivery needs the stock."""
    lots = list(lots or [])
    picking.action_assign()
    for move in picking.move_ids:
        if move.has_tracking in ('lot', 'serial') and picking.picking_type_code == 'incoming':
            if not lots:
                raise ValueError(f"{picking.name}: give one lot name per tracked line ({move.product_id.name})")
            move.move_line_ids.unlink()
            env['stock.move.line'].create({
                'move_id': move.id, 'picking_id': picking.id, 'product_id': move.product_id.id,
                'lot_name': lots.pop(0), 'quantity': move.product_uom_qty,
                'location_id': move.location_id.id, 'location_dest_id': move.location_dest_id.id})
        elif move.quantity < move.product_uom_qty:
            raise ValueError(f"{picking.name}: not enough stock of {move.product_id.name} "
                             f"({move.quantity:g} of {move.product_uom_qty:g}); sell only what is in stock")
        move.picked = True
    _ensure_done(picking, picking.with_context(**DONE_CONTEXT).button_validate(), 'Transfer')


def purchase(vendor, lines, in_days=7, confirm=True, receive_lots=None):
    """Purchase order; confirmed by default, received in full when `receive_lots` is given (one per tracked line)."""
    order = env['purchase.order'].create({'partner_id': vendor.id, 'order_line': [
        (0, 0, {'product_id': p.id, 'product_qty': q, 'date_planned': days(in_days)}) for p, q in lines]})
    if confirm:
        order.button_confirm()
    if receive_lots is not None:
        _validate(order.picking_ids, receive_lots)
    return order


def sale(customer, lines, confirm=True, deliver=False, commitment_days=None):
    """Sale order; confirmed by default, delivered in full (Odoo picks the lots) when `deliver` is set."""
    vals = {'partner_id': customer.id,
            'order_line': [(0, 0, {'product_id': p.id, 'product_uom_qty': q}) for p, q in lines]}
    if commitment_days is not None:
        vals['commitment_date'] = days(commitment_days)
    order = env['sale.order'].create(vals)
    if confirm:
        order.action_confirm()
    if deliver:
        for picking in order.picking_ids:
            _validate(picking)
    return order


def _assign_component_lots(mo):
    """Give every tracked component line a lot really in stock, earliest expiry first, split when one is short."""
    Quant = env['stock.quant']
    for move in mo.move_raw_ids.filtered(lambda m: m.has_tracking in ('lot', 'serial')):
        for line in move.move_line_ids.filtered(lambda ml: not ml.lot_id):
            needed = line.quantity
            quants = Quant.search([('product_id', '=', move.product_id.id), ('lot_id', '!=', False),
                                   ('location_id.usage', '=', 'internal'), ('quantity', '>', 0)])
            quants = quants.sorted(lambda q: (q.lot_id.expiration_date or NOW + timedelta(days=36500), q.in_date))
            first = True
            for quant in quants:
                free = quant.quantity - quant.reserved_quantity
                if free <= 0 or needed <= 0:
                    continue
                take = min(free, needed)
                vals = {'lot_id': quant.lot_id.id, 'location_id': quant.location_id.id, 'quantity': take}
                if first:
                    line.write(vals)
                else:
                    line.copy(vals)
                first, needed = False, needed - take
            if needed > 1e-6:
                raise ValueError(f"{mo.name}: not enough {move.product_id.name} in stock by lot ({needed:g} missing)")


def manufacture(prod, qty, code, start_days=0, produce=None, lot_name=None, expiry=None):
    """Manufacturing order from the BoM `code`; closed when `produce` is given, on lot `lot_name`.

    Same order as the official mrp tests: produced lot, produced quantity, set_qty_producing(), component lots,
    picked, then button_mark_done(). A quantity below the planned one is a loss, without backorder.
    """
    b = env['mrp.bom'].search([('product_tmpl_id', '=', prod.product_tmpl_id.id), ('code', '=', code)], limit=1)
    if not b:
        raise ValueError(f"no bill of materials '{code}' for {prod.name}")
    mo = env['mrp.production'].create({'product_id': prod.id, 'bom_id': b.id, 'product_qty': qty,
                                       'uom_id': prod.uom_id.id, 'date_start': days(start_days)})
    mo.action_confirm()
    if produce is None:
        return mo
    mo.action_assign()
    if lot_name:
        mo.lot_producing_ids = lot(prod, lot_name, expiry)
    mo.qty_producing = produce
    mo.set_qty_producing()
    _assign_component_lots(mo)
    mo.move_raw_ids.picked = True
    _ensure_done(mo, mo.with_context(**DONE_CONTEXT).button_mark_done(), 'Manufacturing order')
    return mo


def backdate(record, when):
    """Move a done order and its stock moves to a past date, so history reads like weeks of real activity.

    Plain SQL on date columns only (the ORM forbids editing done moves; no amount or quantity is touched). Pending
    ORM writes are flushed first, otherwise they would overwrite these dates afterwards.
    """
    env.flush_all()
    cr, when = env.cr, fields.Datetime.to_string(when)

    def update(table, columns, ids, done_only=False):
        model = env[table.replace('_', '.', 1)]
        # only stored columns that exist here (effective_date comes with sale_stock / purchase_stock)
        present = [column for column in columns if column in model._fields and model._fields[column].store]
        if ids and present:
            sets = ", ".join(f"{column} = %s" for column in present)
            where = " AND state = 'done'" if done_only else ""
            cr.execute(f"UPDATE {table} SET {sets} WHERE id IN %s{where}", (*[when] * len(present), tuple(ids)))

    pickings, moves = env['stock.picking'], env['stock.move']
    if record._name == 'sale.order':
        update('sale_order', ['date_order', 'effective_date'], record.ids)
        pickings = record.picking_ids
    elif record._name == 'purchase.order':
        update('purchase_order', ['date_order', 'date_approve', 'effective_date'], record.ids)
        pickings = record.picking_ids
    elif record._name == 'mrp.production':
        update('mrp_production', ['date_start', 'date_finished'], record.ids)
        moves = record.move_raw_ids | record.move_finished_ids
    update('stock_picking', ['date_done', 'scheduled_date'], pickings.ids, done_only=True)
    moves |= pickings.move_ids
    update('stock_move', ['date'], moves.ids, done_only=True)
    if moves:
        cr.execute("UPDATE stock_move_line SET date = %s WHERE move_id IN %s AND state = 'done'",
                   (when, tuple(moves.ids)))
    env.invalidate_all()


def studio_field(model, name, label, ttype, compute=None, depends=None, store=True, **vals):
    """A field as Studio creates it: `x_studio_<name>`, manual, optionally computed by a short formula.

    A computed one is a small development: build it only to show the client what it brings, and list it in the
    sheet's "Developments, to approve" section with its implications.
    """
    field = env['ir.model.fields'].search([('model', '=', model), ('name', '=', f'x_studio_{name}')], limit=1)
    if field:
        return field
    data = {'name': f'x_studio_{name}', 'field_description': label, 'ttype': ttype, 'state': 'manual',
            'model_id': env['ir.model']._get(model).id, **vals}
    if compute:
        data.update(compute=compute, depends=depends or '', store=store, readonly=True)
    field = env['ir.model.fields'].create(data)
    if compute and store:
        # A stored field added afterwards is not computed for the records already there: do it now.
        records = env[model].with_context(active_test=False).search([])
        env.add_to_compute(records._fields[field.name], records)
        records.flush_recordset()
    return field


def studio_view(base_view_xmlid, arch, label):
    """An inherited view as Studio makes it: the base view is never changed."""
    base = ref(base_view_xmlid)
    name = f'Odoo Studio: {base.name} customization ({label})'
    return _get_or_create('ir.ui.view', [('name', '=', name)], {
        'name': name, 'type': base.type, 'model': base.model, 'inherit_id': base.id, 'mode': 'extension',
        'arch': arch, 'priority': 99})
