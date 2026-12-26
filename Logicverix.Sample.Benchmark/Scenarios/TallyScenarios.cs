using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class TallyScenarios
    {
        public void Tally_Low()
        {
            var tallies = new TallyService();
            var tally = tallies.Count(10, 20, 30);
        }

        public void Tally_Capped()
        {
            var tallies = new TallyService();
            var tally = tallies.Count(60, 70, 80);
        }

        public void Tally_Negative_Ignored()
        {
            var tallies = new TallyService();
            var tally = tallies.Count(-5, 40, 40);
        }

        // BUG B19: cap skipped when one score is low
        public void Tally_Cap_Missed()
        {
            var tallies = new TallyService();
            var tally = tallies.Count(90, 40, 30);
        }
    }
}
