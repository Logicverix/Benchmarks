using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class PayoutScenarios
    {
        public void Payout_Earned()
        {
            var payouts = new PayoutService();
            var payout = payouts.Settle(100m, 10m, 0m);
        }

        public void Payout_Small_Penalty()
        {
            var payouts = new PayoutService();
            var payout = payouts.Settle(100m, 0m, 30m);
        }

        // BUG B17: negative payout
        public void Payout_Heavy_Penalty()
        {
            var payouts = new PayoutService();
            var payout = payouts.Settle(20m, 5m, 80m);
        }
    }
}
