using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class PricingService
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
}
