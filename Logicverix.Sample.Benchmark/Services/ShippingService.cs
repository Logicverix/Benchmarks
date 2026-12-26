using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class ShippingService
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
}
