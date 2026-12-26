using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class CheckoutScenarios
    {
        public void Checkout_Basic_Silver_Region1()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1001, 25m, 4, 2, 0, 1, 1, 3m, 0);
        }

        public void Checkout_Gold_Bulk_Promo100()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1002, 12m, 60, 3, 100, 2, 2, 8m, 0);
        }

        public void Checkout_Expedited_Heavy_Zone3()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1003, 40m, 2, 1, 0, 3, 3, 25m, 1);
        }

        public void Checkout_Single_Item_NoDiscount()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1004, 99m, 1, 0, 0, 1, 1, 1m, 0);
        }

        public void Checkout_Large_Basket_Heavy()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1005, 30m, 20, 1, 0, 2, 2, 12m, 0);
        }

        // boundary: credit exactly cancels the expedited cost
        public void Checkout_Large_Basket_Expedited_Light()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1006, 50m, 5, 0, 0, 1, 1, 2m, 1);
        }

        public void Checkout_Bulk_Volume_Only()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1007, 8m, 120, 0, 0, 3, 2, 40m, 0);
        }

        public void Checkout_Promo100_Region3()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1008, 60m, 3, 0, 100, 3, 1, 6m, 0);
        }

        public void Checkout_Tier3_Volume50()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1009, 14m, 55, 3, 0, 1, 2, 9m, 0);
        }

        public void Checkout_Zone3_Light()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1010, 19m, 2, 2, 0, 2, 3, 1m, 0);
        }

        public void Checkout_Expedited_Zone2()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1011, 75m, 3, 1, 100, 1, 2, 7m, 1);
        }

        public void Checkout_Cheap_Many_Region2()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1012, 2m, 30, 0, 0, 2, 1, 4m, 0);
        }

        public void Checkout_Premium_Single()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1013, 900m, 1, 3, 0, 3, 3, 30m, 1);
        }

        public void Checkout_Mid_Basket_NoPromo()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1014, 45m, 6, 2, 0, 1, 3, 15m, 0);
        }

        // BUG B1: tier+volume+promo = 115% so the order is paid back
        public void Checkout_Stacked_Discounts_Over100()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1101, 10m, 120, 3, 777, 1, 1, 30m, 0);
        }

        // BUG B1: 102% discount
        public void Checkout_Stacked_Discounts_Barely()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1102, 5m, 60, 2, 777, 2, 1, 2m, 0);
        }

        // BUG B5: 12 credit on a 6 parcel gives negative shipping
        public void Checkout_Free_Shipping_Credit_Light()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1103, 50m, 5, 0, 0, 1, 1, 2m, 0);
        }

        // BUG B5
        public void Checkout_Free_Shipping_Credit_Zone2()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1104, 80m, 3, 1, 0, 2, 1, 4m, 0);
        }

        // BUG B7: sentinel rate -1 gives negative tax
        public void Checkout_Unknown_Region()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1105, 40m, 5, 1, 0, 4, 1, 5m, 0);
        }

        // BUG B5 + B7
        public void Checkout_Unknown_Region_And_Credit()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1106, 60m, 6, 0, 0, 9, 1, 3m, 0);
        }

        // DECOY: bad tax is overwritten by the caller
        public void Checkout_Unknown_Region_Tax_Overridden()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1107, 40m, 5, 1, 0, 4, 1, 5m, 0);
            order.Tax = 0m;
        }

        // DECOY: bad shipping is overwritten by the caller
        public void Checkout_Credit_Shipping_Overridden()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1108, 80m, 3, 1, 0, 2, 1, 4m, 0);
            order.Shipping = 0m;
        }

        // caller breaks a good value
        public void Checkout_Clean_Then_Total_Broken()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1109, 25m, 4, 2, 0, 1, 1, 3m, 0);
            order.Total = -5m;
        }

        // caller breaks a good value
        public void Checkout_Clean_Then_Discount_Broken()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(1110, 12m, 60, 3, 100, 2, 2, 8m, 0);
            order.Discount = -1m;
        }
    }
}
