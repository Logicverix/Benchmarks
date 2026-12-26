namespace Logicverix.Sample.Benchmark.Models
{
    public class Ledger
    {
        public List<LedgerEntry> Entries { get; } = new();
        public decimal Balance { get; set; }
        public int Postings { get; set; }

        public void Post(decimal amount)
        {
            Entries.Add(new LedgerEntry { Amount = amount });
            Balance = Entries.Sum(entry => entry.Amount);
            Postings++;
        }
    }
}
