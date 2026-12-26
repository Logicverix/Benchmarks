using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class ScheduleService
    {
        public Schedule Plan(int total, int count)
        {
            var remaining = total;
            var instalment = total / count;

            for (var i = 0; i < count; i++)
            {
                remaining -= instalment;
            }

            // whatever the division dropped is never collected
            return new Schedule { Remaining = remaining };
        }
    }
}
