using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class StatementService
    {
        public Statement Summarise(decimal salary, decimal rent, decimal savings)
        {
            var movements = new List<Movement>
            {
                new Movement { Account = "current", Amount = salary },
                new Movement { Account = "current", Amount = -rent },
                new Movement { Account = "savings", Amount = savings }
            };

            var totals = movements
                .GroupBy(movement => movement.Account)
                .ToDictionary(group => group.Key, group => group.Sum(movement => movement.Amount));

            // no overdraft check: rent can exceed what the current account received
            return new Statement { Lowest = totals.Values.Min(), Accounts = totals.Count };
        }
    }
}
