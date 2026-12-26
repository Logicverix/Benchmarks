using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class InventoryScenarios
    {
        public void Inventory_Plenty_Of_Stock()
        {
            var inventory = new InventoryService();
            var stock = inventory.Reserve(100, 10, 20);
        }

        public void Inventory_Exactly_Available()
        {
            var inventory = new InventoryService();
            var stock = inventory.Reserve(50, 0, 50);
        }

        public void Inventory_Small_Reservation()
        {
            var inventory = new InventoryService();
            var stock = inventory.Reserve(30, 5, 10);
        }

        public void Inventory_Nothing_Reserved()
        {
            var inventory = new InventoryService();
            var stock = inventory.Reserve(500, 0, 0);
        }

        // BUG B3: reserves more than is available
        public void Inventory_Oversell_Partial()
        {
            var inventory = new InventoryService();
            var stock = inventory.Reserve(10, 8, 5);
        }

        // BUG B3
        public void Inventory_Oversell_Empty_Shelf()
        {
            var inventory = new InventoryService();
            var stock = inventory.Reserve(0, 0, 1);
        }

        // DECOY: negative stock is overwritten by the caller
        public void Inventory_Oversell_Overridden()
        {
            var inventory = new InventoryService();
            var stock = inventory.Reserve(10, 8, 5);
            stock.Available = 0;
        }

        // caller breaks a good value
        public void Inventory_Clean_Then_Reserved_Broken()
        {
            var inventory = new InventoryService();
            var stock = inventory.Reserve(100, 10, 20);
            stock.Reserved = -1;
        }
    }
}
