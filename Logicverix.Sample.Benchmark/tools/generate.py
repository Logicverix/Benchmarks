import json, os, sys
from decimal import Decimal as D
sys.path.insert(0, os.path.dirname(__file__))
from services import MODELS, SERVICES, HEADER

OUT = sys.argv[1]
D0 = D(0)

# ---------- python mirror of the C# services (the independent answer key) ----------
def tier_pct(t): return D(15) if t == 3 else D(10) if t == 2 else D(5) if t == 1 else D0
def vol_pct(q): return D(20) if q >= 100 else D(12) if q >= 50 else D(5) if q >= 10 else D0
def promo_pct(p): return D(80) if p == 777 else D(10) if p == 100 else D0
def tax_rate(r): return D(5) if r == 1 else D(8) if r == 2 else D(12) if r == 3 else D(-1)
def base_cost(w): return D(25) if w > 20 else D(12) if w > 5 else D(6)
def zone_sur(z): return D(15) if z == 3 else D(7) if z == 2 else D0

def price_order(cust, unit, qty, tier, promo, region, zone, weight, exp):
    sub = unit * qty
    pct = tier_pct(tier) + vol_pct(qty) + promo_pct(promo)
    disc = sub * pct / 100
    net = sub - disc
    tax = net * tax_rate(region) / 100
    ship = base_cost(weight) + zone_sur(zone)
    if exp == 1: ship = ship * 2
    if sub >= 200: ship = ship - 12
    return {"Subtotal": sub, "Discount": disc, "Net": net, "Tax": tax, "Shipping": ship, "Total": net + tax + ship}

def reserve(on_hand, reserved, qty):
    nr = reserved + qty
    return {"Reserved": nr, "Available": on_hand - nr}

def invoice(amount, paid): return {"Paid": paid, "Balance": amount - paid}

def refund(total, returned, ordered):
    share = total * returned / ordered
    return {"Amount": share - 15, "Fee": D(15)}

def redeem(balance, redeemed):
    rem = balance - redeemed
    tier = 3 if rem >= 5000 else 2 if rem >= 1000 else 1 if rem >= 100 else 0
    return {"Points": rem, "Tier": tier}

def assess(amount, country, orders):
    a = 50 if amount > 5000 else 25 if amount > 1000 else 5
    c = 40 if country == 99 else 20 if country == 50 else 0
    n = 30 if orders == 0 else 10 if orders < 3 else 0
    return {"Score": a + c + n}

RULES = [
    ("order.Total", ">", 0), ("order.Subtotal", ">", 0), ("order.Discount", ">=", 0), ("order.Net", ">=", 0),
    ("order.Tax", ">=", 0), ("order.Shipping", ">=", 0), ("stock.Available", ">=", 0), ("stock.Reserved", ">=", 0),
    ("invoice.Balance", ">=", 0), ("invoice.Paid", ">=", 0), ("refund.Amount", ">=", 0), ("refund.Fee", ">=", 0),
    ("account.Points", ">=", 0), ("account.Tier", ">=", 0), ("risk.Score", "<=", 100), ("risk.Score", ">=", 0),
    ("wallet.Balance", ">=", 0), ("discount.Percent", "<=", 100), ("schedule.Remaining", "<=", 0),
    ("shipment.Shipping", ">=", 0), ("cart.Total", ">=", 0), ("payout.Amount", ">=", 0), ("pick.Left", ">=", 0), ("tally.Points", "<=", 100),
    ("ledger.Balance", ">=", 0), ("subscription.MonthlyFee", ">", 0), ("subscription.Seats", ">", 0),
    ("statement.Lowest", ">=", 0), ("allocation.Remaining", ">=", 0), ("invoiced.Due", ">=", 0),
    ("fee.Amount", ">=", 0), ("split.Remainder", "<=", 0), ("limit.Granted", "<=", 1000),
]
OPS = {">": lambda a, b: a > b, ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b}

def fmt(v):
    if v is None: return "null"
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, D): return format(v, "f") + "m"
    return str(v)

# ---------- scenario definitions ----------
# each part: (var, service type, service var, method, args, mirror fn, kind)
PARTS = {
    "order":   ("PricingService",   "pricing",   "PriceOrder",  price_order),
    "stock":   ("InventoryService", "inventory", "Reserve",     reserve),
    "invoice": ("BillingService",   "billing",   "BuildInvoice", invoice),
    "refund":  ("RefundService",    "refunds",   "RefundFor",   refund),
    "account": ("LoyaltyService",   "loyalty",   "Redeem",      redeem),
    "risk":    ("FraudService",     "fraud",     "Assess",      assess),
    "fee":     ("FeeService",       "fees",      "Compute",     lambda basis, clock: {} if clock else {"Amount": basis}),
    "wallet":  ("WalletService",    "wallets",   "Settle",      lambda opening, amount: {"Balance": opening - amount}),
    "discount":("TierService",      "tiers",     "Rate",        lambda points, manual, vip: {"Percent": (manual if manual is not None else (30 if points >= 1000 else 20 if points >= 500 else 10 if points >= 100 else 0)) + (90 if vip else 0)}),
    "schedule":("ScheduleService",  "schedules", "Plan",        lambda total, count: {"Remaining": total - (total // count) * count}),
    "shipment":("ParcelService",    "parcels",   "Quote",       lambda weight: {} if weight <= 0 else {"Shipping": 0 if weight > 100 else weight * 2 - 10}),
    "cart":    ("CartService",      "carts",     "Checkout",    lambda p1, q1, p2, q2, v: {"Total": (p1 * q1 if q1 > 0 else 0) + (p2 * q2 if q2 > 0 else 0) - v, "Items": (q1 > 0) + (q2 > 0)}),
    "payout":  ("PayoutService",    "payouts",   "Settle",      lambda sales, bonus, penalty: {"Amount": sales + bonus - penalty}),
    "pick":    ("PickingService",   "picking",   "Take",        lambda shelf, backroom, requested: {"Left": max(shelf, backroom) - requested}),
    "tally":   ("TallyService",     "tallies",   "Count",       lambda a, b, c: {"Points": (lambda total: 100 if min(a, b, c) >= 50 and total > 100 else total)(sum(x for x in (a, b, c) if x > 0))}),
    "ledger":  ("LedgerService",    "ledgers",   "Record",      lambda deposit, withdrawal: {"Balance": deposit - withdrawal, "Postings": 2}),
    "subscription": ("SubscriptionService", "subscriptions", "Start", lambda plan, extra: {"MonthlyFee": D({1: 9, 2: 29}.get(plan, 0)), "Seats": 1 + extra}),
    "statement":  ("StatementService",  "statements",  "Summarise", lambda salary, rent, savings: {"Lowest": min(salary - rent, savings), "Accounts": 2}),
    "allocation": ("AllocationService", "allocations", "Allocate",  lambda on_hand, first, second: {"Remaining": on_hand - first - (second if on_hand - first >= 0 else 0)}),
    "invoiced":   ("OfferService",      "offers",      "Bill",      lambda price, rebate, loyal: {"Due": price - rebate - (20 if loyal else 0)}),
    "split":   ("SplitService",     "splitter",  "Split",       lambda total, people: {"Share": total // people, "Remainder": total - (total // people) * people}),
    "limit":   ("LimitService",     "limits",    "Grant",       lambda requested, available: {"Granted": max(requested, available)}),
}

scenarios = []   # dicts: cls, name, calls [(var, args)], post [(var, prop, value)], note

def add(cls, name, calls, post=(), note="clean"):
    scenarios.append({"cls": cls, "name": name, "calls": calls, "post": list(post), "note": note})

d = D
# ---- Checkout (pricing chain: scenario -> PriceOrder -> CombinedPercent -> TierPercent ...)
C = "CheckoutScenarios"
add(C, "Basic_Silver_Region1",        [("order", (1001, d(25), 4, 2, 0, 1, 1, d(3), 0))])
add(C, "Gold_Bulk_Promo100",          [("order", (1002, d(12), 60, 3, 100, 2, 2, d(8), 0))])
add(C, "Expedited_Heavy_Zone3",       [("order", (1003, d(40), 2, 1, 0, 3, 3, d(25), 1))])
add(C, "Single_Item_NoDiscount",      [("order", (1004, d(99), 1, 0, 0, 1, 1, d(1), 0))])
add(C, "Large_Basket_Heavy",          [("order", (1005, d(30), 20, 1, 0, 2, 2, d(12), 0))])
add(C, "Large_Basket_Expedited_Light",[("order", (1006, d(50), 5, 0, 0, 1, 1, d(2), 1))], note="boundary: credit exactly cancels the expedited cost")
add(C, "Bulk_Volume_Only",            [("order", (1007, d(8), 120, 0, 0, 3, 2, d(40), 0))])
add(C, "Promo100_Region3",            [("order", (1008, d(60), 3, 0, 100, 3, 1, d(6), 0))])
add(C, "Tier3_Volume50",              [("order", (1009, d(14), 55, 3, 0, 1, 2, d(9), 0))])
add(C, "Zone3_Light",                 [("order", (1010, d(19), 2, 2, 0, 2, 3, d(1), 0))])
add(C, "Expedited_Zone2",             [("order", (1011, d(75), 3, 1, 100, 1, 2, d(7), 1))])
add(C, "Cheap_Many_Region2",          [("order", (1012, d(2), 30, 0, 0, 2, 1, d(4), 0))])
add(C, "Premium_Single",              [("order", (1013, d(900), 1, 3, 0, 3, 3, d(30), 1))])
add(C, "Mid_Basket_NoPromo",          [("order", (1014, d(45), 6, 2, 0, 1, 3, d(15), 0))])
add(C, "Stacked_Discounts_Over100",   [("order", (1101, d(10), 120, 3, 777, 1, 1, d(30), 0))], note="BUG B1: tier+volume+promo = 115% so the order is paid back")
add(C, "Stacked_Discounts_Barely",    [("order", (1102, d(5), 60, 2, 777, 2, 1, d(2), 0))], note="BUG B1: 102% discount")
add(C, "Free_Shipping_Credit_Light", [("order", (1103, d(50), 5, 0, 0, 1, 1, d(2), 0))], note="BUG B5: 12 credit on a 6 parcel gives negative shipping")
add(C, "Free_Shipping_Credit_Zone2", [("order", (1104, d(80), 3, 1, 0, 2, 1, d(4), 0))], note="BUG B5")
add(C, "Unknown_Region",              [("order", (1105, d(40), 5, 1, 0, 4, 1, d(5), 0))], note="BUG B7: sentinel rate -1 gives negative tax")
add(C, "Unknown_Region_And_Credit",   [("order", (1106, d(60), 6, 0, 0, 9, 1, d(3), 0))], note="BUG B5 + B7")
add(C, "Unknown_Region_Tax_Overridden",[("order", (1107, d(40), 5, 1, 0, 4, 1, d(5), 0))], post=[("order", "Tax", d(0))], note="DECOY: bad tax is overwritten by the caller")
add(C, "Credit_Shipping_Overridden",  [("order", (1108, d(80), 3, 1, 0, 2, 1, d(4), 0))], post=[("order", "Shipping", d(0))], note="DECOY: bad shipping is overwritten by the caller")
add(C, "Clean_Then_Total_Broken",     [("order", (1109, d(25), 4, 2, 0, 1, 1, d(3), 0))], post=[("order", "Total", d(-5))], note="caller breaks a good value")
add(C, "Clean_Then_Discount_Broken",  [("order", (1110, d(12), 60, 3, 100, 2, 2, d(8), 0))], post=[("order", "Discount", d(-1))], note="caller breaks a good value")

# ---- Inventory
C = "InventoryScenarios"
add(C, "Plenty_Of_Stock",       [("stock", (100, 10, 20))])
add(C, "Exactly_Available",     [("stock", (50, 0, 50))])
add(C, "Small_Reservation",     [("stock", (30, 5, 10))])
add(C, "Nothing_Reserved",      [("stock", (500, 0, 0))])
add(C, "Oversell_Partial",      [("stock", (10, 8, 5))],  note="BUG B3: reserves more than is available")
add(C, "Oversell_Empty_Shelf",  [("stock", (0, 0, 1))],   note="BUG B3")
add(C, "Oversell_Overridden",   [("stock", (10, 8, 5))],  post=[("stock", "Available", 0)], note="DECOY: negative stock is overwritten by the caller")
add(C, "Clean_Then_Reserved_Broken", [("stock", (100, 10, 20))], post=[("stock", "Reserved", -1)], note="caller breaks a good value")

# ---- Billing
C = "BillingScenarios"
add(C, "Paid_In_Full",      [("invoice", (d(100), d(100)))])
add(C, "Part_Paid",         [("invoice", (d(100), d(40)))])
add(C, "Unpaid",            [("invoice", (d("250.5"), d(0)))])
add(C, "Large_Invoice",     [("invoice", (d(12000), d(3000)))])
add(C, "Overpaid",          [("invoice", (d(100), d(130)))],  note="BUG B4: overpayment gives a negative balance")
add(C, "Zero_Invoice_Paid", [("invoice", (d(0), d(10)))],     note="BUG B4")
add(C, "Overpaid_Overridden",[("invoice", (d(100), d(130)))], post=[("invoice", "Balance", d(0))], note="DECOY: negative balance is overwritten by the caller")
add(C, "Clean_Then_Paid_Broken",[("invoice", (d(100), d(40)))], post=[("invoice", "Paid", d(-1))], note="caller breaks a good value")

# ---- Refunds
C = "RefundScenarios"
add(C, "Full_Return",          [("refund", (d(200), 4, 4))])
add(C, "Two_Of_Three",         [("refund", (d(120), 2, 3))])
add(C, "Large_Partial",        [("refund", (d(900), 5, 10))])
add(C, "Just_Above_Fee",       [("refund", (d(80), 2, 4))])
add(C, "Tiny_Partial_Return",  [("refund", (d(20), 1, 4))],   note="BUG B2: flat 15 fee exceeds the refund share")
add(C, "Cheap_Item_Of_Many",   [("refund", (d(40), 1, 10))],  note="BUG B2")
add(C, "Tiny_Return_Overridden",[("refund", (d(20), 1, 4))],  post=[("refund", "Amount", d(0))], note="DECOY: negative refund is overwritten by the caller")
add(C, "Clean_Then_Fee_Broken",[("refund", (d(200), 4, 4))],  post=[("refund", "Fee", d(-3))], note="caller breaks a good value")

# ---- Loyalty
C = "LoyaltyScenarios"
add(C, "Redeem_Some",          [("account", (2000, 500))])
add(C, "Redeem_To_Top_Tier",   [("account", (6000, 500))])
add(C, "Redeem_Exactly_All",   [("account", (150, 150))])
add(C, "Redeem_Nothing",       [("account", (80, 0))])
add(C, "Redeem_More_Than_Balance",[("account", (100, 250))], note="BUG B6: redeems more points than the balance")
add(C, "Redeem_From_Empty",    [("account", (0, 1))],         note="BUG B6")
add(C, "Overdrawn_Overridden", [("account", (100, 250))],     post=[("account", "Points", 0)], note="DECOY: negative points are overwritten by the caller")
add(C, "Clean_Then_Tier_Broken",[("account", (2000, 500))],   post=[("account", "Tier", -1)], note="caller breaks a good value")

# ---- Fraud
C = "FraudScenarios"
add(C, "Small_Known_Customer", [("risk", (d(200), 1, 10))])
add(C, "Medium_Foreign",       [("risk", (d(1500), 50, 2))])
add(C, "Large_Domestic",       [("risk", (d(6000), 1, 5))])
add(C, "Boundary_Exactly_100", [("risk", (d(5200), 99, 1))])
add(C, "Large_Risky_New",      [("risk", (d(6000), 99, 0))],  note="BUG B8: 50+40+30 = 120 on a 0-100 scale")
add(C, "Huge_Risky_New",       [("risk", (d(9000), 99, 0))],  note="BUG B8")
add(C, "Score_Overridden",     [("risk", (d(6000), 99, 0))],  post=[("risk", "Score", 100)], note="DECOY: score is capped by the caller")
add(C, "Clean_Then_Score_Broken",[("risk", (d(200), 1, 10))], post=[("risk", "Score", -2)], note="caller breaks a good value")

# ---- Flows: several services chained in one method
C = "CheckoutFlowScenarios"
flows = [
    ("Standard_Order",         (2001, d(25), 4, 2, 0, 1, 1, d(3), 0),   (d(200), 1, 10),  (100, 10, 20),  (d(100), d(100))),
    ("Bulk_Order_Foreign",     (2002, d(12), 60, 3, 100, 2, 2, d(8), 0), (d(1500), 50, 2), (200, 20, 60),  (d(720), d(0))),
    ("Stacked_Promo_Flow",     (2003, d(10), 120, 3, 777, 1, 1, d(30), 0), (d(1200), 1, 4), (500, 100, 120), (d(1200), d(0))),
    ("Unknown_Region_Flow",    (2004, d(40), 5, 1, 0, 4, 1, d(5), 0),   (d(300), 1, 5),   (50, 0, 5),     (d(200), d(200))),
    ("Risky_Customer_Flow",    (2005, d(900), 1, 3, 0, 3, 3, d(30), 1), (d(9000), 99, 0), (10, 2, 1),     (d(900), d(900))),
    ("Oversold_Flow",          (2006, d(30), 20, 1, 0, 2, 2, d(12), 0), (d(600), 1, 8),   (10, 8, 5),     (d(570), d(570))),
    ("Overpaid_Flow",          (2007, d(45), 6, 2, 0, 1, 3, d(15), 0),  (d(270), 50, 2),  (80, 5, 6),     (d(250), d(300))),
    ("Everything_Wrong",       (2008, d(5), 60, 2, 777, 9, 1, d(2), 0), (d(7000), 99, 0), (4, 4, 3),      (d(10), d(40))),
    ("Everything_Fine",        (2009, d(19), 2, 2, 0, 2, 3, d(1), 0),   (d(100), 1, 20),  (1000, 0, 50),  (d(38), d(38))),
    ("Bulk_Then_Total_Broken", (2010, d(8), 120, 0, 0, 3, 2, d(40), 0), (d(960), 1, 9),   (300, 0, 120),  (d(500), d(500))),
    ("Light_Basket_Credit",    (2011, d(50), 5, 0, 0, 1, 1, d(2), 0),   (d(250), 1, 3),   (60, 10, 20),   (d(250), d(250))),
    ("Tax_Overridden_Flow",    (2012, d(40), 5, 1, 0, 4, 1, d(5), 0),   (d(200), 1, 10),  (50, 0, 5),     (d(200), d(150))),
]
for name, o, r, s, i in flows:
    post = []
    note = "clean"
    if name == "Bulk_Then_Total_Broken": post = [("order", "Total", d(-9))]; note = "caller breaks a good value"
    if name == "Tax_Overridden_Flow": post = [("order", "Tax", d(0))]; note = "DECOY in a longer flow"
    add(C, name, [("order", o), ("risk", r), ("stock", s), ("invoice", i)], post, note)

# ---- Arithmetic (integer division and Math.Max)
C = "ArithmeticScenarios"
add(C, "Even_Split",            [("split", (100, 4))])
add(C, "Split_Between_One",     [("split", (10, 1))])
add(C, "Split_Three_Ways_Even", [("split", (90, 3))])
add(C, "Split_Loses_Remainder", [("split", (100, 3))],  note="BUG B9: integer division drops the remainder")
add(C, "Split_Small_Amount",    [("split", (10, 4))],   note="BUG B9")
add(C, "Split_Remainder_Overridden", [("split", (7, 2))], post=[("split", "Remainder", 0)], note="DECOY: remainder is overwritten by the caller")
add(C, "Limit_Within_Available",[("limit", (d(200), d(500)))])
add(C, "Limit_Equal",           [("limit", (d(800), d(800)))])
add(C, "Limit_Above_Available", [("limit", (d(5000), d(800)))], note="BUG B10: Math.Max grants more than is available")
add(C, "Limit_Far_Above",       [("limit", (d(1500), d(100)))], note="BUG B10")

# ---- Unknown values (an unknown assignment must replace the old value, not leave it)
C = "UnknownScenarios"
add(C, "Fee_Plain",            [("fee", (d(10), False))])
add(C, "Fee_Negative_Basis",   [("fee", (d(-5), False))],  note="BUG B11: negative fee")
add(C, "Fee_Clock_Overrides_Negative", [("fee", (d(-5), True))], note="DECOY: value replaced by an unknown, so nothing may be reported")
add(C, "Fee_Clock_Positive",   [("fee", (d(10), True))],   note="DECOY")

# ---- Objects with behaviour: a constructor and a method that changes the object
C = "WalletScenarios"
add(C, "Covered",       [("wallet", (d(100), d(40)))])
add(C, "Emptied",       [("wallet", (d(75), d(75)))])
add(C, "Overdrawn",     [("wallet", (d(50), d(80)))],  note="BUG B12: withdrawal larger than the balance")
add(C, "From_Nothing",  [("wallet", (d(0), d(1)))],    note="BUG B12")

# ---- Branching: switch expression, ?? and ternary
C = "TierScenarios"
add(C, "None",            [("discount", (10, None, False))])
add(C, "Gold",            [("discount", (600, None, False))])
add(C, "Manual_Wins",     [("discount", (600, 5, False))])
add(C, "Vip_Small",       [("discount", (10, None, True))])
add(C, "Vip_Stacked",     [("discount", (1000, None, True))], note="BUG B13: more than 100 percent")
add(C, "Vip_Manual",      [("discount", (10, 50, True))],     note="BUG B13")

# ---- Loops
C = "ScheduleScenarios"
add(C, "Even",        [("schedule", (100, 4))])
add(C, "Single",      [("schedule", (99, 1))])
add(C, "Uneven",      [("schedule", (100, 3))], note="BUG B14: the remainder is never collected")
add(C, "Many",        [("schedule", (500, 7))], note="BUG B14")

# ---- Interface dispatch, guard clause, call inside a condition
C = "ParcelScenarios"
add(C, "Normal",      [("shipment", (20,))])
add(C, "Free_Heavy",  [("shipment", (150,))])
add(C, "Light",       [("shipment", (2,))],  note="BUG B15: negative shipping for light parcels")
add(C, "Rejected",    [("shipment", (-3,))], note="DECOY: rejected by the guard clause, nothing to report")

# ---- LINQ over a list of objects
C = "CartScenarios"
add(C, "Plain",              [("cart", (d(10), 2, d(5), 1, d(0)))])
add(C, "Voucher_Covers",     [("cart", (d(10), 2, d(5), 1, d(25)))])
add(C, "Empty_Line_Ignored", [("cart", (d(10), 0, d(5), 1, d(5)))])
add(C, "Voucher_Too_Big",    [("cart", (d(10), 1, d(5), 1, d(40)))], note="BUG B16: voucher exceeds the basket")
add(C, "Voucher_On_Nothing", [("cart", (d(10), 0, d(5), 0, d(1)))],  note="BUG B16")

# ---- Where and Sum over an array
C = "PayoutScenarios"
add(C, "Earned",             [("payout", (d(100), d(10), d(0)))])
add(C, "Small_Penalty",      [("payout", (d(100), d(0), d(30)))])
add(C, "Heavy_Penalty",      [("payout", (d(20), d(5), d(80)))], note="BUG B17: negative payout")

# ---- OrderByDescending and First
C = "PickingScenarios"
add(C, "From_Shelf",         [("pick", (8, 2, 5))])
add(C, "From_Backroom",      [("pick", (1, 9, 9))])
add(C, "Split_Stock",        [("pick", (4, 4, 6))], note="BUG B18: one bin is not enough")
add(C, "Too_Much",           [("pick", (2, 3, 10))], note="BUG B18")

# ---- Add, foreach and All
C = "TallyScenarios"
add(C, "Low",                [("tally", (10, 20, 30))])
add(C, "Capped",             [("tally", (60, 70, 80))])
add(C, "Negative_Ignored",   [("tally", (-5, 40, 40))])
add(C, "Cap_Missed",         [("tally", (90, 40, 30))], note="BUG B19: cap skipped when one score is low")

# ---- A list declared on the class, filled by a method
C = "LedgerScenarios"
add(C, "Covered",            [("ledger", (d(100), d(40)))])
add(C, "Emptied",            [("ledger", (d(50), d(50)))])
add(C, "Overdrawn",          [("ledger", (d(20), d(30)))], note="BUG B20: withdrawal larger than the funds")

# ---- Members nothing assigns keep C#'s default
C = "SubscriptionScenarios"
add(C, "Basic",              [("subscription", (1, 0))])
add(C, "Team",               [("subscription", (2, 4))])
add(C, "Unknown_Plan",       [("subscription", (3, 0))], note="BUG B21: the fee is never set, so it stays 0")
add(C, "Seats_Removed",      [("subscription", (1, -1))], note="BUG B22: the declared starting seat can be taken away")

# ---- GroupBy and ToDictionary
C = "StatementScenarios"
add(C, "In_Credit",          [("statement", (d(1000), d(400), d(50)))])
add(C, "Exactly_Spent",      [("statement", (d(500), d(500), d(0)))])
add(C, "Overdrawn",          [("statement", (d(300), d(450), d(1000)))], note="BUG B23: current account goes negative")

# ---- Dictionary indexer and TryGetValue
C = "AllocationScenarios"
add(C, "Both_Fit",           [("allocation", (10, 4, 6))])
add(C, "First_Too_Big",      [("allocation", (3, 5, 1))],  note="BUG B24: the first order is never refused")
add(C, "Second_Too_Big",     [("allocation", (10, 4, 9))], note="BUG B24: the second order is not checked")

# ---- Record, with-expression and computed property
C = "OfferScenarios"
add(C, "Standard",           [("invoiced", (d(100), d(10), False))])
add(C, "Loyal",              [("invoiced", (d(100), d(10), True))])
add(C, "Loyal_Cheap",        [("invoiced", (d(25), d(10), True))],  note="BUG B25: the loyalty rebate exceeds the price")
add(C, "Rebate_Too_Big",     [("invoiced", (d(5), d(8), False))],   note="BUG B25")

# ---------- evaluate the answer key ----------
expected = []
for s in scenarios:
    state = {}
    for var, args in s["calls"]:
        state[var] = dict(PARTS[var][3](*args))
    for var, prop, value in s["post"]:
        state.setdefault(var, {})[prop] = value
    s["violations"] = []
    for var_prop, op, limit in RULES:
        var, prop = var_prop.split(".")
        if var in state and prop in state[var]:
            if not OPS[op](state[var][prop], limit):
                s["violations"].append(f"{var_prop} {op} {limit}")
                expected.append({"scenario": s["name"] if False else f'{s["cls"]}.{s["name"]}'.split(".")[1], "class": s["cls"], "rule": f"{var_prop} {op} {limit}", "actual": str(state[var][prop])})

# ---------- write C# ----------
def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8", newline="\n").write(text)

proj = OUT
write(f"{proj}/Logicverix.Sample.Benchmark.csproj", '''<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <OutputType>Library</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
  </PropertyGroup>

</Project>
''')
for name, body in MODELS.items():
    write(f"{proj}/Models/{name}.cs", HEADER.format(ns="Models", body=body))
for name, body in SERVICES.items():
    src = "using Logicverix.Sample.Benchmark.Models;\n\n" + HEADER.format(ns="Services", body=body)
    write(f"{proj}/Services/{name}.cs", src)

def csharp_call(var, args):
    typ, svc, method, _ = PARTS[var]
    return typ, svc, f"var {var} = {svc}.{method}({', '.join(fmt(a) for a in args)});"

by_cls = {}
for s in scenarios: by_cls.setdefault(s["cls"], []).append(s)
counter = 0
for cls, items in by_cls.items():
    methods = []
    for s in items:
        counter += 1
        s["method"] = f'{cls.replace("Scenarios","")}_{s["name"]}'
        lines = []
        made = set()
        for var, args in s["calls"]:
            typ, svc, call = csharp_call(var, args)
            if svc not in made:
                lines.append(f"            var {svc} = new {typ}();"); made.add(svc)
            lines.append(f"            {call}")
        for var, prop, value in s["post"]:
            lines.append(f"            {var}.{prop} = {fmt(value)};")
        doc = "" if s["note"] == "clean" else f"        // {s['note']}\n"
        methods.append(f"{doc}        public void {s['method']}()\n        {{\n" + "\n".join(lines) + "\n        }\n")
    body = f"    public class {cls}\n    {{\n" + "\n".join(methods) + "    }\n"
    write(f"{proj}/Scenarios/{cls}.cs", "using Logicverix.Sample.Benchmark.Services;\n\n" + HEADER.format(ns="Scenarios", body=body))

for e in expected:
    s = next(x for x in scenarios if x["name"] == e["scenario"] and x["cls"] == e["class"])
    e["scenario"] = s["method"]
    del e["class"]

write(f"{proj}/rules.txt", "\n".join(f"{v} {o} {l}" for v, o, l in RULES) + "\n")
write(f"{proj}/expected.json", json.dumps({"entrypoints": [s["method"] for s in scenarios], "violations": expected}, indent=1) + "\n")

# human readable key
md = ["# Benchmark answer key", "",
      f"{len(scenarios)} scenario entrypoints, {len(RULES)} rules (`rules.txt`), {len(expected)} expected violations in {len({e['scenario'] for e in expected})} scenarios.",
      "", "Generated by mirroring every service in an independent implementation. `expected.json` is the machine readable form.", "",
      "| Scenario | Note | Expected violations |", "|---|---|---|"]
for s in scenarios:
    md.append(f"| {s['method']} | {s['note']} | {', '.join(s['violations']) or '-'} |")
md += ["", "## Planted bugs", "",
       "| Id | Where | Fault |", "|---|---|---|",
       "| B1 | DiscountService.CombinedPercent | tier + volume + promo percentages are never capped, so a discount can exceed 100% |",
       "| B2 | RefundService.FeeFor | flat restocking fee larger than small refund shares |",
       "| B3 | InventoryService.Reserve | reserves without checking availability |",
       "| B4 | BillingService.BuildInvoice | overpayment leaves a negative balance |",
       "| B5 | ShippingService.ShippingFor | the 12 free-shipping credit is larger than the cheapest parcel (6) |",
       "| B6 | LoyaltyService.Redeem | redeeming more than the balance is accepted |",
       "| B7 | TaxService.RateForRegion | unknown regions return the sentinel -1, which is then used as a tax rate |",
       "| B8 | FraudService.Assess | score is a plain sum and can exceed the documented 0-100 range |",
       "| B9 | SplitService.Split | integer division drops the remainder (needs C# int division, not floating point) |",
       "| B12 | Wallet.Withdraw via WalletService | withdraws more than the balance |",
       "| B13 | TierService.Rate | VIP bonus stacks past 100 percent |",
       "| B14 | ScheduleService.Plan | loop leaves the integer-division remainder uncollected |",
       "| B15 | ParcelService.Quote | negative shipping for light parcels (rates come through an interface) |",
       "| B16 | CartService.Checkout | voucher larger than the basket (LINQ Where/Sum) |",
       "| B17 | PayoutService.Settle | penalties push the payout below zero |",
       "| B18 | PickingService.Take | picks more than the fullest bin holds (OrderByDescending/First) |",
       "| B19 | TallyService.Count | cap only applied when All scores are high (foreach) |",
       "| B20 | Ledger.Post via LedgerService | balance goes negative (list declared on the class) |",
       "| B21 | SubscriptionService.Start | unknown plan leaves the fee at its default 0 |",
       "| B22 | SubscriptionService.Start | seats can be reduced to 0 from the declared 1 |",
       "| B23 | StatementService.Summarise | current account overdrawn (GroupBy/ToDictionary) |",
       "| B24 | AllocationService.Allocate | stock allocated below zero (dictionary) |",
       "| B25 | OfferService.Bill | rebate exceeds the price (record, with, computed property) |",
       "| B11 | FeeService.Compute | negative fee when basis is negative (a path that overwrites it with an unknown value is not a bug) |",
       "| B10 | LimitService.Grant | Math.Max where Math.Min was meant |",
       "", "DECOY scenarios contain a bad value that the caller overwrites afterwards: they must NOT be reported (this is the final-state rule).",
       "\"caller breaks a good value\" scenarios must be reported at the caller's overwrite.",
       "", "## Running it", "",
       "```",
       "dotnet run --project Logicverix.Entrypoint -- --workspace-file Logicverix.Sample.Benchmark/Logicverix.Sample.Benchmark.csproj --rule-file Logicverix.Sample.Benchmark/rules.txt",
       "dotnet run --project Logicverix.Entrypoint -- mcp      # then call analyze with the same workspace and ruleFile",
       "```", "",
       "Compare the reported violations with `expected.json` (scenario + rule). Rules are constants only (`var op value`), so every rule here bounds one value.",
       "",
       "The key mirrors the C# sources. After editing a service or scenario, edit `tools/services.py` / `tools/generate.py` to match and regenerate:",
       "", "```", "python Logicverix.Sample.Benchmark/tools/generate.py Logicverix.Sample.Benchmark", "```"]
write(f"{proj}/EXPECTED.md", "\n".join(md) + "\n")
print(len(scenarios), "scenarios,", len(expected), "expected violations")
