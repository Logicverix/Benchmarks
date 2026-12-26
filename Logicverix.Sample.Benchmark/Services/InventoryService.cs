using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class InventoryService
    {
        public int Available(int onHand, int reserved)
        {
            var available = onHand - reserved;

            return available;
        }

        public StockLevel Reserve(int onHand, int reserved, int quantity)
        {
            // never checks that the quantity is actually available
            var newReserved = reserved + quantity;
            var available = Available(onHand, newReserved);

            return new StockLevel
            {
                OnHand = onHand,
                Reserved = newReserved,
                Available = available
            };
        }
    }
}
