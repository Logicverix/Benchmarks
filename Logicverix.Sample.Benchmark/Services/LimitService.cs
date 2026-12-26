using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class LimitService
    {
        public Limit Grant(decimal requested, decimal available)
        {
            // should be the smaller of the two
            var granted = Math.Max(requested, available);

            return new Limit
            {
                Granted = granted
            };
        }
    }
}
