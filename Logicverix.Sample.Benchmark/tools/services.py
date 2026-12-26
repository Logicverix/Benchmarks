# C# service sources (hand written, realistic back-office logic with a few latent, path dependent bugs)
HEADER = "namespace Logicverix.Sample.Benchmark.{ns}\n{{\n{body}}}\n"

MODELS = {
"Order": '''    public class Order
    {
        public int OrderID { get; set; }
        public int CustomerID { get; set; }
        public decimal Subtotal { get; set; }
        public decimal Discount { get; set; }
        public decimal Net { get; set; }
        public decimal Tax { get; set; }
        public decimal Shipping { get; set; }
        public decimal Total { get; set; }
    }
''',
"Invoice": '''    public class Invoice
    {
        public int InvoiceID { get; set; }
        public decimal Amount { get; set; }
        public decimal Paid { get; set; }
        public decimal Balance { get; set; }
    }
''',
"Refund": '''    public class Refund
    {
        public decimal OriginalTotal { get; set; }
        public decimal Amount { get; set; }
        public decimal Fee { get; set; }
    }
''',
"StockLevel": '''    public class StockLevel
    {
        public int OnHand { get; set; }
        public int Reserved { get; set; }
        public int Available { get; set; }
    }
''',
"LoyaltyAccount": '''    public class LoyaltyAccount
    {
        public int Points { get; set; }
        public int Tier { get; set; }
    }
''',
"SplitResult": '''    public class SplitResult
    {
        public int Share { get; set; }
        public int Remainder { get; set; }
    }
''',
"Limit": '''    public class Limit
    {
        public decimal Granted { get; set; }
    }
''',
"Fee": '''    public class Fee
    {
        public decimal Amount { get; set; }
    }
''',
"Wallet": '''    public class Wallet
    {
        public decimal Balance { get; set; }

        public Wallet(decimal opening)
        {
            Balance = opening;
        }

        public void Withdraw(decimal amount) => Balance -= amount;
    }
''',
"Discount": '''    public class Discount
    {
        public int Percent { get; set; }
    }
''',
"Schedule": '''    public class Schedule
    {
        public int Remaining { get; set; }
    }
''',
"Shipment": '''    public class Shipment
    {
        public int Shipping { get; set; }
    }
''',
"Cart": '''    public class Cart
    {
        public decimal Total { get; set; }
        public int Items { get; set; }
    }
''',
"CartLine": '''    public class CartLine
    {
        public decimal Price { get; set; }
        public int Qty { get; set; }
        public bool Gift { get; set; }
    }
''',
"Payout": '''    public class Payout
    {
        public decimal Amount { get; set; }
    }
''',
"Pick": '''    public class Pick
    {
        public int Left { get; set; }
    }
''',
"Bin": '''    public class Bin
    {
        public int Stock { get; set; }
    }
''',
"Tally": '''    public class Tally
    {
        public int Points { get; set; }
    }
''',
"LedgerEntry": '''    public class LedgerEntry
    {
        public decimal Amount { get; set; }
    }
''',
"Ledger": '''    public class Ledger
    {
        public List<LedgerEntry> Entries { get; } = new();
        public decimal Balance { get; set; }
        public int Postings { get; set; }

        public void Post(decimal amount)
        {
            Entries.Add(new LedgerEntry { Amount = amount });
            Balance = Entries.Sum(entry => entry.Amount);
            Postings++;
        }
    }
''',
"Subscription": '''    public class Subscription
    {
        public decimal MonthlyFee { get; set; }
        public int Seats { get; set; } = 1;
    }
''',
"Movement": '''    public class Movement
    {
        public string Account { get; set; } = string.Empty;
        public decimal Amount { get; set; }
    }
''',
"Statement": '''    public class Statement
    {
        public decimal Lowest { get; set; }
        public int Accounts { get; set; }
    }
''',
"Allocation": '''    public class Allocation
    {
        public int Remaining { get; set; }
    }
''',
"Offer": '''    public record Offer(decimal Price, decimal Rebate)
    {
        public decimal Net => Price - Rebate;
    }
''',
"Invoiced": '''    public class Invoiced
    {
        public decimal Due { get; set; }
    }
''',
"RiskAssessment": '''    public class RiskAssessment
    {
        public int Score { get; set; }
        public bool Blocked { get; set; }
    }
''',
}

SERVICES = {}

SERVICES["TaxService"] = '''    public class TaxService
    {
        public decimal RateForRegion(int region)
        {
            if (region == 1)
                return 5m;
            else if (region == 2)
                return 8m;
            else if (region == 3)
                return 12m;

            // unknown regions fall through to a sentinel that is later used as if it were a real rate
            return -1m;
        }

        public decimal TaxFor(decimal net, int region)
        {
            var rate = RateForRegion(region);
            var tax = net * rate / 100m;

            return tax;
        }
    }
'''

SERVICES["DiscountService"] = '''    public class DiscountService
    {
        public decimal TierPercent(int tier)
        {
            if (tier == 3)
                return 15m;
            else if (tier == 2)
                return 10m;
            else if (tier == 1)
                return 5m;

            return 0m;
        }

        public decimal VolumePercent(int quantity)
        {
            if (quantity >= 100)
                return 20m;
            else if (quantity >= 50)
                return 12m;
            else if (quantity >= 10)
                return 5m;

            return 0m;
        }

        public decimal PromoPercent(int promoCode)
        {
            if (promoCode == 777)
                return 80m;
            else if (promoCode == 100)
                return 10m;

            return 0m;
        }

        public decimal CombinedPercent(int tier, int quantity, int promoCode)
        {
            var tierPercent = TierPercent(tier);
            var volumePercent = VolumePercent(quantity);
            var promoPercent = PromoPercent(promoCode);

            // the stacked percentage is never capped, so tier + volume + promo can exceed 100
            var combined = tierPercent + volumePercent + promoPercent;

            return combined;
        }

        public decimal AmountFor(decimal subtotal, decimal percent)
        {
            var amount = subtotal * percent / 100m;

            return amount;
        }
    }
'''

SERVICES["ShippingService"] = '''    public class ShippingService
    {
        public decimal BaseCost(decimal weight)
        {
            if (weight > 20m)
                return 25m;
            else if (weight > 5m)
                return 12m;

            return 6m;
        }

        public decimal ZoneSurcharge(int zone)
        {
            if (zone == 3)
                return 15m;
            else if (zone == 2)
                return 7m;

            return 0m;
        }

        public decimal ShippingFor(decimal subtotal, decimal weight, int zone, int expedited)
        {
            var baseCost = BaseCost(weight);
            var surcharge = ZoneSurcharge(zone);
            var cost = baseCost + surcharge;

            if (expedited == 1)
            {
                cost = cost * 2m;
            }

            // free shipping credit for big baskets: larger than the cheapest possible parcel
            if (subtotal >= 200m)
            {
                cost = cost - 12m;
            }

            return cost;
        }
    }
'''

SERVICES["PricingService"] = '''    public class PricingService
    {
        private readonly DiscountService _discounts = new DiscountService();
        private readonly TaxService _tax = new TaxService();
        private readonly ShippingService _shipping = new ShippingService();

        public decimal LineTotal(decimal unitPrice, int quantity)
        {
            var total = unitPrice * quantity;

            return total;
        }

        public Order PriceOrder(int customerId, decimal unitPrice, int quantity, int tier, int promoCode, int region, int zone, decimal weight, int expedited)
        {
            var subtotal = LineTotal(unitPrice, quantity);
            var percent = _discounts.CombinedPercent(tier, quantity, promoCode);
            var discount = _discounts.AmountFor(subtotal, percent);
            var net = subtotal - discount;
            var tax = _tax.TaxFor(net, region);
            var shipping = _shipping.ShippingFor(subtotal, weight, zone, expedited);
            var total = net + tax + shipping;

            return new Order
            {
                OrderID = 1,
                CustomerID = customerId,
                Subtotal = subtotal,
                Discount = discount,
                Net = net,
                Tax = tax,
                Shipping = shipping,
                Total = total
            };
        }
    }
'''

SERVICES["InventoryService"] = '''    public class InventoryService
    {
        public int Available(int onHand, int reserved)
        {
            var available = onHand - reserved;

            return available;
        }

        public StockLevel Reserve(int onHand, int reserved, int quantity)
        {
            // never checks that the quantity is actually available
            var newReserved = reserved + quantity;
            var available = Available(onHand, newReserved);

            return new StockLevel
            {
                OnHand = onHand,
                Reserved = newReserved,
                Available = available
            };
        }
    }
'''

SERVICES["BillingService"] = '''    public class BillingService
    {
        public decimal Outstanding(decimal amount, decimal paid)
        {
            var outstanding = amount - paid;

            return outstanding;
        }

        public Invoice BuildInvoice(decimal amount, decimal paid)
        {
            // an overpayment gives a negative balance, nothing clamps it
            var balance = Outstanding(amount, paid);

            return new Invoice
            {
                InvoiceID = 1,
                Amount = amount,
                Paid = paid,
                Balance = balance
            };
        }
    }
'''

SERVICES["RefundService"] = '''    public class RefundService
    {
        public decimal FeeFor(decimal share)
        {
            // flat restocking fee, regardless of how little is being refunded
            return 15m;
        }

        public Refund RefundFor(decimal originalTotal, int returnedQuantity, int orderedQuantity)
        {
            var share = originalTotal * returnedQuantity / orderedQuantity;
            var fee = FeeFor(share);
            var amount = share - fee;

            return new Refund
            {
                OriginalTotal = originalTotal,
                Amount = amount,
                Fee = fee
            };
        }
    }
'''

SERVICES["LoyaltyService"] = '''    public class LoyaltyService
    {
        public int TierFor(int points)
        {
            if (points >= 5000)
                return 3;
            else if (points >= 1000)
                return 2;
            else if (points >= 100)
                return 1;

            return 0;
        }

        public LoyaltyAccount Redeem(int balance, int redeemed)
        {
            // redeeming more than the balance is not rejected
            var remaining = balance - redeemed;
            var tier = TierFor(remaining);

            return new LoyaltyAccount
            {
                Points = remaining,
                Tier = tier
            };
        }
    }
'''

SERVICES["FraudService"] = '''    public class FraudService
    {
        public int AmountRisk(decimal amount)
        {
            if (amount > 5000m)
                return 50;
            else if (amount > 1000m)
                return 25;

            return 5;
        }

        public int CountryRisk(int country)
        {
            if (country == 99)
                return 40;
            else if (country == 50)
                return 20;

            return 0;
        }

        public int NewCustomerRisk(int ordersPlaced)
        {
            if (ordersPlaced == 0)
                return 30;
            else if (ordersPlaced < 3)
                return 10;

            return 0;
        }

        public RiskAssessment Assess(decimal amount, int country, int ordersPlaced)
        {
            var amountRisk = AmountRisk(amount);
            var countryRisk = CountryRisk(country);
            var newCustomerRisk = NewCustomerRisk(ordersPlaced);

            // the score is a plain sum, it is documented as 0-100 but never clamped
            var score = amountRisk + countryRisk + newCustomerRisk;
            var blocked = false;

            if (score >= 80)
            {
                blocked = true;
            }

            return new RiskAssessment
            {
                Score = score,
                Blocked = blocked
            };
        }
    }
'''

SERVICES["SplitService"] = '''    public class SplitService
    {
        public SplitResult Split(int total, int people)
        {
            var share = total / people;
            var used = share * people;
            var remainder = total - used;

            // integer division drops the remainder, so the shares do not add up to the total
            return new SplitResult
            {
                Share = share,
                Remainder = remainder
            };
        }
    }
'''

SERVICES["LimitService"] = '''    public class LimitService
    {
        public Limit Grant(decimal requested, decimal available)
        {
            // should be the smaller of the two
            var granted = Math.Max(requested, available);

            return new Limit
            {
                Granted = granted
            };
        }
    }
'''

SERVICES["FeeService"] = '''    public class FeeService
    {
        public Fee Compute(decimal basis, bool useClock)
        {
            var amount = basis;

            if (useClock)
            {
                // the old value (possibly negative) must not survive: the clock value is unknown to the analysis
                amount = DateTime.UtcNow.Day;
            }

            return new Fee
            {
                Amount = amount
            };
        }
    }
'''

SERVICES["WalletService"] = '''    public class WalletService
    {
        public Wallet Settle(decimal opening, decimal amount)
        {
            var wallet = new Wallet(opening);
            // no check that the money is there
            wallet.Withdraw(amount);
            return wallet;
        }
    }
'''

SERVICES["TierService"] = '''    public class TierService
    {
        public Discount Rate(int points, int? manual, bool vip)
        {
            var earned = points switch
            {
                >= 1000 => 30,
                >= 500 => 20,
                >= 100 => 10,
                _ => 0
            };

            var chosen = manual ?? earned;

            // the VIP bonus is added without a cap
            var total = vip ? chosen + 90 : chosen;

            var discount = new Discount { Percent = total };
            return discount;
        }
    }
'''

SERVICES["ScheduleService"] = '''    public class ScheduleService
    {
        public Schedule Plan(int total, int count)
        {
            var remaining = total;
            var instalment = total / count;

            for (var i = 0; i < count; i++)
            {
                remaining -= instalment;
            }

            // whatever the division dropped is never collected
            return new Schedule { Remaining = remaining };
        }
    }
'''

SERVICES["ParcelService"] = '''    public interface IParcelRates
    {
        int For(int weight);
    }

    public class FlatRates : IParcelRates
    {
        public int For(int weight) => weight * 2 - 10;
    }

    public class ParcelService
    {
        private readonly IParcelRates _rates = new FlatRates();

        public Shipment Quote(int weight)
        {
            if (weight <= 0)
                throw new ArgumentOutOfRangeException(nameof(weight));

            var shipping = _rates.For(weight);

            if (IsFree(weight))
            {
                shipping = 0;
            }

            return new Shipment { Shipping = shipping };
        }

        private bool IsFree(int weight) => weight > 100;
    }
'''

SERVICES["CartService"] = '''    public class CartService
    {
        public Cart Checkout(decimal firstPrice, int firstQty, decimal secondPrice, int secondQty, decimal voucher)
        {
            var lines = new List<CartLine>
            {
                new CartLine { Price = firstPrice, Qty = firstQty },
                new CartLine { Price = secondPrice, Qty = secondQty },
                new CartLine { Price = 1m, Qty = 1, Gift = true }
            };

            var payable = lines.Where(line => !line.Gift && line.Qty > 0).ToList();

            // the voucher is never limited to what the basket is worth
            var total = payable.Sum(line => line.Price * line.Qty) - voucher;

            return new Cart { Total = total, Items = payable.Count };
        }
    }
'''

SERVICES["PayoutService"] = '''    public class PayoutService
    {
        public Payout Settle(decimal sales, decimal bonus, decimal penalty)
        {
            var entries = new[] { sales, bonus, -penalty };

            // penalties are summed with the earnings, so the payout can go below zero
            var earned = entries.Where(entry => entry != 0).Sum();

            return new Payout { Amount = earned };
        }
    }
'''

SERVICES["PickingService"] = '''    public class PickingService
    {
        public Pick Take(int shelf, int backroom, int requested)
        {
            var bins = new List<Bin> { new Bin { Stock = shelf }, new Bin { Stock = backroom } };

            var fullest = bins.OrderByDescending(bin => bin.Stock).First();

            // only the fullest bin is picked from, without checking that it holds enough
            return new Pick { Left = fullest.Stock - requested };
        }
    }
'''

SERVICES["TallyService"] = '''    public class TallyService
    {
        public Tally Count(int first, int second, int third)
        {
            var scores = new List<int>();
            scores.Add(first);
            scores.Add(second);
            scores.Add(third);

            var points = 0;
            foreach (var score in scores)
            {
                if (score > 0)
                {
                    points += score;
                }
            }

            // meant to be capped at 100, but the cap only applies when every score is high
            if (scores.All(score => score >= 50) && points > 100)
            {
                points = 100;
            }

            return new Tally { Points = points };
        }
    }
'''

SERVICES["LedgerService"] = '''    public class LedgerService
    {
        public Ledger Record(decimal deposit, decimal withdrawal)
        {
            var ledger = new Ledger();
            ledger.Post(deposit);

            // nothing checks the funds before posting the withdrawal
            ledger.Post(-withdrawal);

            return ledger;
        }
    }
'''

SERVICES["SubscriptionService"] = '''    public class SubscriptionService
    {
        public Subscription Start(int plan, int extraSeats)
        {
            var subscription = new Subscription();

            if (plan == 1)
            {
                subscription.MonthlyFee = 9m;
            }
            else if (plan == 2)
            {
                subscription.MonthlyFee = 29m;
            }

            // any other plan is accepted and left free
            subscription.Seats += extraSeats;

            return subscription;
        }
    }
'''

SERVICES["StatementService"] = '''    public class StatementService
    {
        public Statement Summarise(decimal salary, decimal rent, decimal savings)
        {
            var movements = new List<Movement>
            {
                new Movement { Account = "current", Amount = salary },
                new Movement { Account = "current", Amount = -rent },
                new Movement { Account = "savings", Amount = savings }
            };

            var totals = movements
                .GroupBy(movement => movement.Account)
                .ToDictionary(group => group.Key, group => group.Sum(movement => movement.Amount));

            // no overdraft check: rent can exceed what the current account received
            return new Statement { Lowest = totals.Values.Min(), Accounts = totals.Count };
        }
    }
'''

SERVICES["AllocationService"] = '''    public class AllocationService
    {
        public Allocation Allocate(int onHand, int firstOrder, int secondOrder)
        {
            var stock = new Dictionary<string, int> { ["widget"] = onHand };

            stock["widget"] -= firstOrder;

            // only the first order is checked against the stock
            if (stock.TryGetValue("widget", out var left) && left >= 0)
            {
                stock["widget"] -= secondOrder;
            }

            return new Allocation { Remaining = stock["widget"] };
        }
    }
'''

SERVICES["OfferService"] = '''    public class OfferService
    {
        public Invoiced Bill(decimal price, decimal rebate, bool loyal)
        {
            var offer = new Offer(price, rebate);

            // the loyalty rebate is added without looking at the price
            var final = loyal ? offer with { Rebate = offer.Rebate + 20m } : offer;

            return new Invoiced { Due = final.Net };
        }
    }
'''
