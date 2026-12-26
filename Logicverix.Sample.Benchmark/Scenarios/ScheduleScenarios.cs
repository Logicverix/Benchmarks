using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class ScheduleScenarios
    {
        public void Schedule_Even()
        {
            var schedules = new ScheduleService();
            var schedule = schedules.Plan(100, 4);
        }

        public void Schedule_Single()
        {
            var schedules = new ScheduleService();
            var schedule = schedules.Plan(99, 1);
        }

        // BUG B14: the remainder is never collected
        public void Schedule_Uneven()
        {
            var schedules = new ScheduleService();
            var schedule = schedules.Plan(100, 3);
        }

        // BUG B14
        public void Schedule_Many()
        {
            var schedules = new ScheduleService();
            var schedule = schedules.Plan(500, 7);
        }
    }
}
