using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class AllocationService
    {
        public Allocation Allocate(int onHand, int firstOrder, int secondOrder)
        {
            var stock = new Dictionary<string, int> { ["widget"] = onHand };

            stock["widget"] -= firstOrder;

            // only the first order is checked against the stock
            if (stock.TryGetValue("widget", out var left) && left >= 0)
            {
                stock["widget"] -= secondOrder;
            }

            return new Allocation { Remaining = stock["widget"] };
        }
    }
}
