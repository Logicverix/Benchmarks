using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class StatementScenarios
    {
        public void Statement_In_Credit()
        {
            var statements = new StatementService();
            var statement = statements.Summarise(1000m, 400m, 50m);
        }

        public void Statement_Exactly_Spent()
        {
            var statements = new StatementService();
            var statement = statements.Summarise(500m, 500m, 0m);
        }

        // BUG B23: current account goes negative
        public void Statement_Overdrawn()
        {
            var statements = new StatementService();
            var statement = statements.Summarise(300m, 450m, 1000m);
        }
    }
}
