using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class ArithmeticScenarios
    {
        public void Arithmetic_Even_Split()
        {
            var splitter = new SplitService();
            var split = splitter.Split(100, 4);
        }

        public void Arithmetic_Split_Between_One()
        {
            var splitter = new SplitService();
            var split = splitter.Split(10, 1);
        }

        public void Arithmetic_Split_Three_Ways_Even()
        {
            var splitter = new SplitService();
            var split = splitter.Split(90, 3);
        }

        // BUG B9: integer division drops the remainder
        public void Arithmetic_Split_Loses_Remainder()
        {
            var splitter = new SplitService();
            var split = splitter.Split(100, 3);
        }

        // BUG B9
        public void Arithmetic_Split_Small_Amount()
        {
            var splitter = new SplitService();
            var split = splitter.Split(10, 4);
        }

        // DECOY: remainder is overwritten by the caller
        public void Arithmetic_Split_Remainder_Overridden()
        {
            var splitter = new SplitService();
            var split = splitter.Split(7, 2);
            split.Remainder = 0;
        }

        public void Arithmetic_Limit_Within_Available()
        {
            var limits = new LimitService();
            var limit = limits.Grant(200m, 500m);
        }

        public void Arithmetic_Limit_Equal()
        {
            var limits = new LimitService();
            var limit = limits.Grant(800m, 800m);
        }

        // BUG B10: Math.Max grants more than is available
        public void Arithmetic_Limit_Above_Available()
        {
            var limits = new LimitService();
            var limit = limits.Grant(5000m, 800m);
        }

        // BUG B10
        public void Arithmetic_Limit_Far_Above()
        {
            var limits = new LimitService();
            var limit = limits.Grant(1500m, 100m);
        }
    }
}
