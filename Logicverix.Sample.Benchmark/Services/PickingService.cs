using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class PickingService
    {
        public Pick Take(int shelf, int backroom, int requested)
        {
            var bins = new List<Bin> { new Bin { Stock = shelf }, new Bin { Stock = backroom } };

            var fullest = bins.OrderByDescending(bin => bin.Stock).First();

            // only the fullest bin is picked from, without checking that it holds enough
            return new Pick { Left = fullest.Stock - requested };
        }
    }
}
