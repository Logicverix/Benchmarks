using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class LoyaltyScenarios
    {
        public void Loyalty_Redeem_Some()
        {
            var loyalty = new LoyaltyService();
            var account = loyalty.Redeem(2000, 500);
        }

        public void Loyalty_Redeem_To_Top_Tier()
        {
            var loyalty = new LoyaltyService();
            var account = loyalty.Redeem(6000, 500);
        }

        public void Loyalty_Redeem_Exactly_All()
        {
            var loyalty = new LoyaltyService();
            var account = loyalty.Redeem(150, 150);
        }

        public void Loyalty_Redeem_Nothing()
        {
            var loyalty = new LoyaltyService();
            var account = loyalty.Redeem(80, 0);
        }

        // BUG B6: redeems more points than the balance
        public void Loyalty_Redeem_More_Than_Balance()
        {
            var loyalty = new LoyaltyService();
            var account = loyalty.Redeem(100, 250);
        }

        // BUG B6
        public void Loyalty_Redeem_From_Empty()
        {
            var loyalty = new LoyaltyService();
            var account = loyalty.Redeem(0, 1);
        }

        // DECOY: negative points are overwritten by the caller
        public void Loyalty_Overdrawn_Overridden()
        {
            var loyalty = new LoyaltyService();
            var account = loyalty.Redeem(100, 250);
            account.Points = 0;
        }

        // caller breaks a good value
        public void Loyalty_Clean_Then_Tier_Broken()
        {
            var loyalty = new LoyaltyService();
            var account = loyalty.Redeem(2000, 500);
            account.Tier = -1;
        }
    }
}
