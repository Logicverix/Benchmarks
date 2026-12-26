using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class BillingService
    {
        public decimal Outstanding(decimal amount, decimal paid)
        {
            var outstanding = amount - paid;

            return outstanding;
        }

        public Invoice BuildInvoice(decimal amount, decimal paid)
        {
            // an overpayment gives a negative balance, nothing clamps it
            var balance = Outstanding(amount, paid);

            return new Invoice
            {
                InvoiceID = 1,
                Amount = amount,
                Paid = paid,
                Balance = balance
            };
        }
    }
}
