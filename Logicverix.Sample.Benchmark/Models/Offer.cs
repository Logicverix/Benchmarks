namespace Logicverix.Sample.Benchmark.Models
{
    public record Offer(decimal Price, decimal Rebate)
    {
        public decimal Net => Price - Rebate;
    }
}
