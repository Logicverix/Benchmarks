using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class PayoutService
    {
        public Payout Settle(decimal sales, decimal bonus, decimal penalty)
        {
            var entries = new[] { sales, bonus, -penalty };

            // penalties are summed with the earnings, so the payout can go below zero
            var earned = entries.Where(entry => entry != 0).Sum();

            return new Payout { Amount = earned };
        }
    }
}
