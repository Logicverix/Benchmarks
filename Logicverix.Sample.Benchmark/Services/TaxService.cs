using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class TaxService
    {
        public decimal RateForRegion(int region)
        {
            if (region == 1)
                return 5m;
            else if (region == 2)
                return 8m;
            else if (region == 3)
                return 12m;

            // unknown regions fall through to a sentinel that is later used as if it were a real rate
            return -1m;
        }

        public decimal TaxFor(decimal net, int region)
        {
            var rate = RateForRegion(region);
            var tax = net * rate / 100m;

            return tax;
        }
    }
}
