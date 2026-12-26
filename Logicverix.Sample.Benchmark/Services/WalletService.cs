using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class WalletService
    {
        public Wallet Settle(decimal opening, decimal amount)
        {
            var wallet = new Wallet(opening);
            // no check that the money is there
            wallet.Withdraw(amount);
            return wallet;
        }
    }
}
