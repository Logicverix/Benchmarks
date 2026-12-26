using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class FeeService
    {
        public Fee Compute(decimal basis, bool useClock)
        {
            var amount = basis;

            if (useClock)
            {
                // the old value (possibly negative) must not survive: the clock value is unknown to the analysis
                amount = DateTime.UtcNow.Day;
            }

            return new Fee
            {
                Amount = amount
            };
        }
    }
}
