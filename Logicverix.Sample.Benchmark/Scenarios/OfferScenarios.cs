using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class OfferScenarios
    {
        public void Offer_Standard()
        {
            var offers = new OfferService();
            var invoiced = offers.Bill(100m, 10m, false);
        }

        public void Offer_Loyal()
        {
            var offers = new OfferService();
            var invoiced = offers.Bill(100m, 10m, true);
        }

        // BUG B25: the loyalty rebate exceeds the price
        public void Offer_Loyal_Cheap()
        {
            var offers = new OfferService();
            var invoiced = offers.Bill(25m, 10m, true);
        }

        // BUG B25
        public void Offer_Rebate_Too_Big()
        {
            var offers = new OfferService();
            var invoiced = offers.Bill(5m, 8m, false);
        }
    }
}
