using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class SubscriptionService
    {
        public Subscription Start(int plan, int extraSeats)
        {
            var subscription = new Subscription();

            if (plan == 1)
            {
                subscription.MonthlyFee = 9m;
            }
            else if (plan == 2)
            {
                subscription.MonthlyFee = 29m;
            }

            // any other plan is accepted and left free
            subscription.Seats += extraSeats;

            return subscription;
        }
    }
}
