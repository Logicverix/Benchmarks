using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class FraudService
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
}
