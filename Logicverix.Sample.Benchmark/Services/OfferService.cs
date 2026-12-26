using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class OfferService
    {
        public Invoiced Bill(decimal price, decimal rebate, bool loyal)
        {
            var offer = new Offer(price, rebate);

            // the loyalty rebate is added without looking at the price
            var final = loyal ? offer with { Rebate = offer.Rebate + 20m } : offer;

            return new Invoiced { Due = final.Net };
        }
    }
}
