using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class TierScenarios
    {
        public void Tier_None()
        {
            var tiers = new TierService();
            var discount = tiers.Rate(10, null, false);
        }

        public void Tier_Gold()
        {
            var tiers = new TierService();
            var discount = tiers.Rate(600, null, false);
        }

        public void Tier_Manual_Wins()
        {
            var tiers = new TierService();
            var discount = tiers.Rate(600, 5, false);
        }

        public void Tier_Vip_Small()
        {
            var tiers = new TierService();
            var discount = tiers.Rate(10, null, true);
        }

        // BUG B13: more than 100 percent
        public void Tier_Vip_Stacked()
        {
            var tiers = new TierService();
            var discount = tiers.Rate(1000, null, true);
        }

        // BUG B13
        public void Tier_Vip_Manual()
        {
            var tiers = new TierService();
            var discount = tiers.Rate(10, 50, true);
        }
    }
}
