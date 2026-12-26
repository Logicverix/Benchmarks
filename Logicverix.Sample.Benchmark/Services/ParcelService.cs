using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public interface IParcelRates
    {
        int For(int weight);
    }

    public class FlatRates : IParcelRates
    {
        public int For(int weight) => weight * 2 - 10;
    }

    public class ParcelService
    {
        private readonly IParcelRates _rates = new FlatRates();

        public Shipment Quote(int weight)
        {
            if (weight <= 0)
                throw new ArgumentOutOfRangeException(nameof(weight));

            var shipping = _rates.For(weight);

            if (IsFree(weight))
            {
                shipping = 0;
            }

            return new Shipment { Shipping = shipping };
        }

        private bool IsFree(int weight) => weight > 100;
    }
}
