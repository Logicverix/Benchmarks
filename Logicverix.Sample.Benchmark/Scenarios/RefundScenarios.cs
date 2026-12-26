using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class RefundScenarios
    {
        public void Refund_Full_Return()
        {
            var refunds = new RefundService();
            var refund = refunds.RefundFor(200m, 4, 4);
        }

        public void Refund_Two_Of_Three()
        {
            var refunds = new RefundService();
            var refund = refunds.RefundFor(120m, 2, 3);
        }

        public void Refund_Large_Partial()
        {
            var refunds = new RefundService();
            var refund = refunds.RefundFor(900m, 5, 10);
        }

        public void Refund_Just_Above_Fee()
        {
            var refunds = new RefundService();
            var refund = refunds.RefundFor(80m, 2, 4);
        }

        // BUG B2: flat 15 fee exceeds the refund share
        public void Refund_Tiny_Partial_Return()
        {
            var refunds = new RefundService();
            var refund = refunds.RefundFor(20m, 1, 4);
        }

        // BUG B2
        public void Refund_Cheap_Item_Of_Many()
        {
            var refunds = new RefundService();
            var refund = refunds.RefundFor(40m, 1, 10);
        }

        // DECOY: negative refund is overwritten by the caller
        public void Refund_Tiny_Return_Overridden()
        {
            var refunds = new RefundService();
            var refund = refunds.RefundFor(20m, 1, 4);
            refund.Amount = 0m;
        }

        // caller breaks a good value
        public void Refund_Clean_Then_Fee_Broken()
        {
            var refunds = new RefundService();
            var refund = refunds.RefundFor(200m, 4, 4);
            refund.Fee = -3m;
        }
    }
}
