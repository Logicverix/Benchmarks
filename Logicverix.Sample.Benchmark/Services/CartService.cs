using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class CartService
    {
        public Cart Checkout(decimal firstPrice, int firstQty, decimal secondPrice, int secondQty, decimal voucher)
        {
            var lines = new List<CartLine>
            {
                new CartLine { Price = firstPrice, Qty = firstQty },
                new CartLine { Price = secondPrice, Qty = secondQty },
                new CartLine { Price = 1m, Qty = 1, Gift = true }
            };

            var payable = lines.Where(line => !line.Gift && line.Qty > 0).ToList();

            // the voucher is never limited to what the basket is worth
            var total = payable.Sum(line => line.Price * line.Qty) - voucher;

            return new Cart { Total = total, Items = payable.Count };
        }
    }
}
