using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class SubscriptionScenarios
    {
        public void Subscription_Basic()
        {
            var subscriptions = new SubscriptionService();
            var subscription = subscriptions.Start(1, 0);
        }

        public void Subscription_Team()
        {
            var subscriptions = new SubscriptionService();
            var subscription = subscriptions.Start(2, 4);
        }

        // BUG B21: the fee is never set, so it stays 0
        public void Subscription_Unknown_Plan()
        {
            var subscriptions = new SubscriptionService();
            var subscription = subscriptions.Start(3, 0);
        }

        // BUG B22: the declared starting seat can be taken away
        public void Subscription_Seats_Removed()
        {
            var subscriptions = new SubscriptionService();
            var subscription = subscriptions.Start(1, -1);
        }
    }
}
