using Logicverix.Sample.Benchmark.Services;

namespace Logicverix.Sample.Benchmark.Scenarios
{
    public class CheckoutFlowScenarios
    {
        public void CheckoutFlow_Standard_Order()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(2001, 25m, 4, 2, 0, 1, 1, 3m, 0);
            var fraud = new FraudService();
            var risk = fraud.Assess(200m, 1, 10);
            var inventory = new InventoryService();
            var stock = inventory.Reserve(100, 10, 20);
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(100m, 100m);
        }

        public void CheckoutFlow_Bulk_Order_Foreign()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(2002, 12m, 60, 3, 100, 2, 2, 8m, 0);
            var fraud = new FraudService();
            var risk = fraud.Assess(1500m, 50, 2);
            var inventory = new InventoryService();
            var stock = inventory.Reserve(200, 20, 60);
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(720m, 0m);
        }

        public void CheckoutFlow_Stacked_Promo_Flow()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(2003, 10m, 120, 3, 777, 1, 1, 30m, 0);
            var fraud = new FraudService();
            var risk = fraud.Assess(1200m, 1, 4);
            var inventory = new InventoryService();
            var stock = inventory.Reserve(500, 100, 120);
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(1200m, 0m);
        }

        public void CheckoutFlow_Unknown_Region_Flow()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(2004, 40m, 5, 1, 0, 4, 1, 5m, 0);
            var fraud = new FraudService();
            var risk = fraud.Assess(300m, 1, 5);
            var inventory = new InventoryService();
            var stock = inventory.Reserve(50, 0, 5);
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(200m, 200m);
        }

        public void CheckoutFlow_Risky_Customer_Flow()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(2005, 900m, 1, 3, 0, 3, 3, 30m, 1);
            var fraud = new FraudService();
            var risk = fraud.Assess(9000m, 99, 0);
            var inventory = new InventoryService();
            var stock = inventory.Reserve(10, 2, 1);
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(900m, 900m);
        }

        public void CheckoutFlow_Oversold_Flow()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(2006, 30m, 20, 1, 0, 2, 2, 12m, 0);
            var fraud = new FraudService();
            var risk = fraud.Assess(600m, 1, 8);
            var inventory = new InventoryService();
            var stock = inventory.Reserve(10, 8, 5);
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(570m, 570m);
        }

        public void CheckoutFlow_Overpaid_Flow()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(2007, 45m, 6, 2, 0, 1, 3, 15m, 0);
            var fraud = new FraudService();
            var risk = fraud.Assess(270m, 50, 2);
            var inventory = new InventoryService();
            var stock = inventory.Reserve(80, 5, 6);
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(250m, 300m);
        }

        public void CheckoutFlow_Everything_Wrong()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(2008, 5m, 60, 2, 777, 9, 1, 2m, 0);
            var fraud = new FraudService();
            var risk = fraud.Assess(7000m, 99, 0);
            var inventory = new InventoryService();
            var stock = inventory.Reserve(4, 4, 3);
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(10m, 40m);
        }

        public void CheckoutFlow_Everything_Fine()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(2009, 19m, 2, 2, 0, 2, 3, 1m, 0);
            var fraud = new FraudService();
            var risk = fraud.Assess(100m, 1, 20);
            var inventory = new InventoryService();
            var stock = inventory.Reserve(1000, 0, 50);
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(38m, 38m);
        }

        // caller breaks a good value
        public void CheckoutFlow_Bulk_Then_Total_Broken()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(2010, 8m, 120, 0, 0, 3, 2, 40m, 0);
            var fraud = new FraudService();
            var risk = fraud.Assess(960m, 1, 9);
            var inventory = new InventoryService();
            var stock = inventory.Reserve(300, 0, 120);
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(500m, 500m);
            order.Total = -9m;
        }

        public void CheckoutFlow_Light_Basket_Credit()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(2011, 50m, 5, 0, 0, 1, 1, 2m, 0);
            var fraud = new FraudService();
            var risk = fraud.Assess(250m, 1, 3);
            var inventory = new InventoryService();
            var stock = inventory.Reserve(60, 10, 20);
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(250m, 250m);
        }

        // DECOY in a longer flow
        public void CheckoutFlow_Tax_Overridden_Flow()
        {
            var pricing = new PricingService();
            var order = pricing.PriceOrder(2012, 40m, 5, 1, 0, 4, 1, 5m, 0);
            var fraud = new FraudService();
            var risk = fraud.Assess(200m, 1, 10);
            var inventory = new InventoryService();
            var stock = inventory.Reserve(50, 0, 5);
            var billing = new BillingService();
            var invoice = billing.BuildInvoice(200m, 150m);
            order.Tax = 0m;
        }
    }
}
