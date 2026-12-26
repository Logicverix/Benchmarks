using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class PickingScenarios
    {
        public void Picking_From_Shelf()
        {
            var picking = new PickingService();
            var pick = picking.Take(8, 2, 5);
        }

        public void Picking_From_Backroom()
        {
            var picking = new PickingService();
            var pick = picking.Take(1, 9, 9);
        }

        // BUG B18: one bin is not enough
        public void Picking_Split_Stock()
        {
            var picking = new PickingService();
            var pick = picking.Take(4, 4, 6);
        }

        // BUG B18
        public void Picking_Too_Much()
        {
            var picking = new PickingService();
            var pick = picking.Take(2, 3, 10);
        }
    }
}
