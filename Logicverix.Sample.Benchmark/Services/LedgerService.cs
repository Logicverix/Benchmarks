using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class LedgerService
    {
        public Ledger Record(decimal deposit, decimal withdrawal)
        {
            var ledger = new Ledger();
            ledger.Post(deposit);

            // nothing checks the funds before posting the withdrawal
            ledger.Post(-withdrawal);

            return ledger;
        }
    }
}
