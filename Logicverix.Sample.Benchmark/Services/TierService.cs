using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class TierService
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
}
