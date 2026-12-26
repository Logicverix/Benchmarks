using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class WalletScenarios
    {
        public void Wallet_Covered()
        {
            var wallets = new WalletService();
            var wallet = wallets.Settle(100m, 40m);
        }

        public void Wallet_Emptied()
        {
            var wallets = new WalletService();
            var wallet = wallets.Settle(75m, 75m);
        }

        // BUG B12: withdrawal larger than the balance
        public void Wallet_Overdrawn()
        {
            var wallets = new WalletService();
            var wallet = wallets.Settle(50m, 80m);
        }

        // BUG B12
        public void Wallet_From_Nothing()
        {
            var wallets = new WalletService();
            var wallet = wallets.Settle(0m, 1m);
        }
    }
}
