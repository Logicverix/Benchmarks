using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class ParcelScenarios
    {
        public void Parcel_Normal()
        {
            var parcels = new ParcelService();
            var shipment = parcels.Quote(20);
        }

        public void Parcel_Free_Heavy()
        {
            var parcels = new ParcelService();
            var shipment = parcels.Quote(150);
        }

        // BUG B15: negative shipping for light parcels
        public void Parcel_Light()
        {
            var parcels = new ParcelService();
            var shipment = parcels.Quote(2);
        }

        // DECOY: rejected by the guard clause, nothing to report
        public void Parcel_Rejected()
        {
            var parcels = new ParcelService();
            var shipment = parcels.Quote(-3);
        }
    }
}
