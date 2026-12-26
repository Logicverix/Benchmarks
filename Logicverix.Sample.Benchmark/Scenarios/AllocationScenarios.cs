using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class AllocationScenarios
    {
        public void Allocation_Both_Fit()
        {
            var allocations = new AllocationService();
            var allocation = allocations.Allocate(10, 4, 6);
        }

        // BUG B24: the first order is never refused
        public void Allocation_First_Too_Big()
        {
            var allocations = new AllocationService();
            var allocation = allocations.Allocate(3, 5, 1);
        }

        // BUG B24: the second order is not checked
        public void Allocation_Second_Too_Big()
        {
            var allocations = new AllocationService();
            var allocation = allocations.Allocate(10, 4, 9);
        }
    }
}
