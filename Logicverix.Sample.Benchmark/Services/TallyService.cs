using Logicverix.Sample.Benchmark.Models;

namespace Logicverix.Sample.Benchmark.Services
{
    public class TallyService
    {
        public Tally Count(int first, int second, int third)
        {
            var scores = new List<int>();
            scores.Add(first);
            scores.Add(second);
            scores.Add(third);

            var points = 0;
            foreach (var score in scores)
            {
                if (score > 0)
                {
                    points += score;
                }
            }

            // meant to be capped at 100, but the cap only applies when every score is high
            if (scores.All(score => score >= 50) && points > 100)
            {
                points = 100;
            }

            return new Tally { Points = points };
        }
    }
}
