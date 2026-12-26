using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class RefundService
    {
        public decimal FeeFor(decimal share)
        {
            // flat restocking fee, regardless of how little is being refunded
            return 15m;
        }

        public Refund RefundFor(decimal originalTotal, int returnedQuantity, int orderedQuantity)
        {
            var share = originalTotal * returnedQuantity / orderedQuantity;
            var fee = FeeFor(share);
            var amount = share - fee;

            return new Refund
            {
                OriginalTotal = originalTotal,
                Amount = amount,
                Fee = fee
            };
        }
    }
}
