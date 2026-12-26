using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class LedgerScenarios
    {
        public void Ledger_Covered()
        {
            var ledgers = new LedgerService();
            var ledger = ledgers.Record(100m, 40m);
        }

        public void Ledger_Emptied()
        {
            var ledgers = new LedgerService();
            var ledger = ledgers.Record(50m, 50m);
        }

        // BUG B20: withdrawal larger than the funds
        public void Ledger_Overdrawn()
        {
            var ledgers = new LedgerService();
            var ledger = ledgers.Record(20m, 30m);
        }
    }
}
