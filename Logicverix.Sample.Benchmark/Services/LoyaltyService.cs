using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class LoyaltyService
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
}
