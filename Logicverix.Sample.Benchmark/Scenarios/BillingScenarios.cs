using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class BillingScenarios
    {
        public void Billing_Paid_In_Full()
        {
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(100m, 100m);
        }

        public void Billing_Part_Paid()
        {
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(100m, 40m);
        }

        public void Billing_Unpaid()
        {
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(250.5m, 0m);
        }

        public void Billing_Large_Invoice()
        {
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(12000m, 3000m);
        }

        // BUG B4: overpayment gives a negative balance
        public void Billing_Overpaid()
        {
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(100m, 130m);
        }

        // BUG B4
        public void Billing_Zero_Invoice_Paid()
        {
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(0m, 10m);
        }

        // DECOY: negative balance is overwritten by the caller
        public void Billing_Overpaid_Overridden()
        {
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(100m, 130m);
            invoice.Balance = 0m;
        }

        // caller breaks a good value
        public void Billing_Clean_Then_Paid_Broken()
        {
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(100m, 40m);
            invoice.Paid = -1m;
        }
    }
}
