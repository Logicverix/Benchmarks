using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class CartScenarios
    {
        public void Cart_Plain()
        {
            var carts = new CartService();
            var cart = carts.Checkout(10m, 2, 5m, 1, 0m);
        }

        public void Cart_Voucher_Covers()
        {
            var carts = new CartService();
            var cart = carts.Checkout(10m, 2, 5m, 1, 25m);
        }

        public void Cart_Empty_Line_Ignored()
        {
            var carts = new CartService();
            var cart = carts.Checkout(10m, 0, 5m, 1, 5m);
        }

        // BUG B16: voucher exceeds the basket
        public void Cart_Voucher_Too_Big()
        {
            var carts = new CartService();
            var cart = carts.Checkout(10m, 1, 5m, 1, 40m);
        }

        // BUG B16
        public void Cart_Voucher_On_Nothing()
        {
            var carts = new CartService();
            var cart = carts.Checkout(10m, 0, 5m, 0, 1m);
        }
    }
}
