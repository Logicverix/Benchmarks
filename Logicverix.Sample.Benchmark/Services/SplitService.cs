using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class SplitService
    {
        public SplitResult Split(int total, int people)
        {
            var share = total / people;
            var used = share * people;
            var remainder = total - used;

            // integer division drops the remainder, so the shares do not add up to the total
            return new SplitResult
            {
                Share = share,
                Remainder = remainder
            };
        }
    }
}
