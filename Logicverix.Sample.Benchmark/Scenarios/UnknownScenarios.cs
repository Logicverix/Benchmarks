using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class UnknownScenarios
    {
        public void Unknown_Fee_Plain()
        {
            var fees = new FeeService();
            var fee = fees.Compute(10m, false);
        }

        // BUG B11: negative fee
        public void Unknown_Fee_Negative_Basis()
        {
            var fees = new FeeService();
            var fee = fees.Compute(-5m, false);
        }

        // DECOY: value replaced by an unknown, so nothing may be reported
        public void Unknown_Fee_Clock_Overrides_Negative()
        {
            var fees = new FeeService();
            var fee = fees.Compute(-5m, true);
        }

        // DECOY
        public void Unknown_Fee_Clock_Positive()
        {
            var fees = new FeeService();
            var fee = fees.Compute(10m, true);
        }
    }
}
