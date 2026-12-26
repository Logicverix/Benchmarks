using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class DiscountService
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
}
