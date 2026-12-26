namespace Logicverix.Sample.Benchmark.Models
{
    public class Wallet
    {
        public decimal Balance { get; set; }

        public Wallet(decimal opening)
        {
            Balance = opening;
        }

        public void Withdraw(decimal amount) => Balance -= amount;
    }
}
