using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class FraudScenarios
    {
        public void Fraud_Small_Known_Customer()
        {
            var fraud = new FraudService();
            var risk = fraud.Assess(200m, 1, 10);
        }

        public void Fraud_Medium_Foreign()
        {
            var fraud = new FraudService();
            var risk = fraud.Assess(1500m, 50, 2);
        }

        public void Fraud_Large_Domestic()
        {
            var fraud = new FraudService();
            var risk = fraud.Assess(6000m, 1, 5);
        }

        public void Fraud_Boundary_Exactly_100()
        {
            var fraud = new FraudService();
            var risk = fraud.Assess(5200m, 99, 1);
        }

        // BUG B8: 50+40+30 = 120 on a 0-100 scale
        public void Fraud_Large_Risky_New()
        {
            var fraud = new FraudService();
            var risk = fraud.Assess(6000m, 99, 0);
        }

        // BUG B8
        public void Fraud_Huge_Risky_New()
        {
            var fraud = new FraudService();
            var risk = fraud.Assess(9000m, 99, 0);
        }

        // DECOY: score is capped by the caller
        public void Fraud_Score_Overridden()
        {
            var fraud = new FraudService();
            var risk = fraud.Assess(6000m, 99, 0);
            risk.Score = 100;
        }

        // caller breaks a good value
        public void Fraud_Clean_Then_Score_Broken()
        {
            var fraud = new FraudService();
            var risk = fraud.Assess(200m, 1, 10);
            risk.Score = -2;
        }
    }
}
