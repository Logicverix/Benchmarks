"""generate_large.py <new empty dir> [--seed N] [--modules N]: a larger, harder benchmark than the one in this project.

Writes <dir>/Backoffice (the project to review, no comments or telling names), <dir>/rules.txt and <dir>/key.json.
The answer key is what the program really does: a copy of it is built and run, and the values each case ends with are recorded.
Which cases are kept goes by those values only (some that break a rule, and clean ones that come close), never by what an analyser says."""
import argparse, json, os, random, re, subprocess, sys

args = argparse.ArgumentParser()
args.add_argument('out'); args.add_argument('--seed', type=int, default=1); args.add_argument('--modules', type=int, default=36)
args = args.parse_args()
rnd = random.Random(args.seed)
if os.path.exists(args.out) and os.listdir(args.out): sys.exit('the directory is not empty')
CANDIDATES, KEPT = 60, 10
NOUNS = '''Freight Royalty Catering Rental Warranty Tuition Licence Storage Courier Repair Charter Advert Harvest Timber Textile Pharmacy Bakery Printing
Laundry Garden Museum Theatre Marina Airfield Quarry Dairy Orchard Foundry Glazing Roofing Paving Plumbing Survey Escrow Pension Lottery Ferry Tannery Brewery Kennel'''.split()

def m(v): return f'{v}m'
def pick(*options): return rnd.choice(options)

def line_reader(n):
    kind, every, pct, low = rnd.randint(1, 4), rnd.randint(2, 4), pick(40, 50, 60, 75), rnd.randint(2, 6)
    body = pick(f'''            var total = 0m;
            var counted = 0;

            foreach (var line in lines)
            {{
                if (line.Units <= 0)
                    continue;

                counted++;
                var amount = line.Price * line.Units;
                if (line.Kind == {kind})
                    amount -= line.Price;
                if (counted % {every} == 0)
                    amount = amount * {pct}m / 100m;

                total += amount;
            }}

            return total;''', f'''            var total = 0m;
            var previous = 0;

            for (var i = 0; i < lines.Count; i++)
            {{
                var line = lines[i];
                var price = line.Price;
                if (line.Kind == previous)
                    price = price - {low}m;
                if (line.Fragile && i > 0)
                    price += {pick(1, 2, 3)}m;

                total += price * line.Units;
                previous = line.Kind;
            }}

            return total;''', f'''            var goods = lines.Where(line => line.Units > 0).Sum(line => line.Price * line.Units);
            var fragile = lines.Count(line => line.Fragile);
            if (lines.Any(line => line.Kind == {kind}))
                goods -= {low * 3}m;

            return goods + fragile * {pick(2, 4, 5)}m;''')
    return f'''    public class {n}LineReader
    {{
        public decimal Gross(List<{n}Line> lines)
        {{
{body}
        }}

        public int Units(List<{n}Line> lines)
        {{
            var units = 0;
            foreach (var line in lines)
            {{
                units += {pick('line.Units', 'line.Fragile ? line.Units * 2 : line.Units', f'line.Kind == {kind} ? 1 : line.Units')};
            }}

            return units;
        }}
    }}
'''

def policies(n):
    a, b, c = pick(5, 8, 10), pick(12, 15, 18), pick(20, 25, 30)
    step, start = pick('1.5', '2', '2.5', '4'), rnd.randint(1, 4)
    return {f'I{n}Policy': f'''    public interface I{n}Policy
    {{
        decimal Reduction(decimal gross, int units, int years);
    }}
''', f'{n}VolumePolicy': f'''    public class {n}VolumePolicy : I{n}Policy
    {{
        public decimal Reduction(decimal gross, int units, int years)
        {{
            var percent = units switch
            {{
                >= {rnd.randint(40, 60)} => {c}m,
                >= {rnd.randint(15, 30)} => {b}m,
                >= {rnd.randint(4, 10)} => {a}m,
                _ => 0m
            }};

            if (years >= {rnd.randint(3, 7)})
                percent += {pick(10, 20, 45, 60)}m;

            return gross * percent / 100m;
        }}
    }}
''', f'{n}LoyaltyPolicy': f'''    public class {n}LoyaltyPolicy : I{n}Policy
    {{
        public decimal Reduction(decimal gross, int units, int years)
        {{
            var percent = {pick(0, 5, 10)}m;
            for (var year = {start}; year <= years; year++)
            {{
                percent += year % {rnd.randint(2, 4)} == 0 ? {pick(6, 9, 12)}m : {step}m;
            }}

            return gross * percent / 100m;
        }}
    }}
''', f'{n}FlatPolicy': f'''    public class {n}FlatPolicy : I{n}Policy
    {{
        public decimal Reduction(decimal gross, int units, int years)
        {{
            var reduction = {pick(15, 20, 35, 50)}m + units * {pick('0.5', '1', '1.25')}m;

            return {pick('reduction', 'Math.Max(reduction, years * 4m)', 'gross > 100m ? reduction : reduction / 2m')};
        }}
    }}
''', f'{n}PolicySelector': (lambda order: f'''    public class {n}PolicySelector
    {{
        public I{n}Policy For(int segment)
        {{
            if (segment == {order[3]})
                return new {n}{order[0]}Policy();
            if (segment >= {order[3] + rnd.randint(1, 2)})
                return new {n}{order[1]}Policy();

            return new {n}{order[2]}Policy();
        }}
    }}
''')(rnd.sample(['Volume', 'Loyalty', 'Flat'], 3) + [rnd.randint(1, 3)])}

def rate_book(n):
    zones = rnd.sample(range(1, 9), 5)
    entries = ',\n'.join(f'            [{z}] = {pick(4, 6, 7, 9, 11, 14, 18)}m' for z in zones)
    w1 = rnd.randint(4, 8); w2 = rnd.randint(12, 22)
    return f'''    public class {n}RateBook
    {{
        private readonly Dictionary<int, decimal> _zones = new Dictionary<int, decimal>
        {{
{entries}
        }};

        public decimal ZoneRate(int zone)
        {{
            return _zones.TryGetValue(zone, out var rate) ? rate : {pick('2', '0', '25', '-1')}m;
        }}

        public decimal WeightRate(decimal weight)
        {{
            if (weight > {w2}m)
                return {pick(20, 24, 28)}m;
            if (weight > {w1}m)
                return {pick(10, 12, 13)}m;

            return {pick(5, 6, 8)}m;
        }}
    }}
'''

def carriage(n):
    limit, credit = pick(120, 150, 200, 250), pick(10, 12, 15, 20)
    first = f'''            if (gross >= {limit}m)
                cost -= {credit}m;
'''
    second = f'''            if (express)
                cost = {pick('cost * 2m', 'cost * 1.5m', 'cost + 9m')};
'''
    steps = [first, second]; rnd.shuffle(steps)
    return f'''    public class {n}CarriageCalculator
    {{
        private readonly {n}RateBook _rates = new {n}RateBook();

        public decimal Cost(decimal gross, decimal weight, int zone, bool express)
        {{
            var cost = {pick('_rates.WeightRate(weight) + _rates.ZoneRate(zone)', '_rates.WeightRate(weight) + _rates.ZoneRate(zone) / 2m', 'Math.Max(_rates.WeightRate(weight), _rates.ZoneRate(zone))')};

{chr(10).join(steps)}
            return cost;
        }}
    }}
'''

def levy(n):
    if rnd.random() < .6:
        l1, l2 = pick(50, 80, 100), pick(150, 200)
        body = f'''            var left = net;
            var levy = 0m;

            foreach (var band in _bands)
            {{
                if (left <= 0m)
                    break;

                var part = Math.Min(left, band.Width);
                levy += part * band.Percent / 100m;
                left -= part;
            }}

            return levy - (country == {rnd.randint(1, 5)} ? {pick(3, 5, 8)}m : 0m);'''
        head = f'''        private readonly List<{n}Band> _bands = new List<{n}Band>
        {{
            new {n}Band {{ Width = {l1}m, Percent = {pick(4, 5)}m }},
            new {n}Band {{ Width = {l2}m, Percent = {pick(8, 10)}m }},
            new {n}Band {{ Width = 100000m, Percent = {pick(15, 20)}m }}
        }};

'''
    else:
        head = ''
        body = f'''            var percent = country switch
            {{
                1 => {pick(5, 6)}m,
                2 => {pick(8, 9)}m,
                3 or 4 => {pick(12, 15)}m,
                _ => {pick('-1', '0', '20')}m
            }};

            return net * percent / 100m;'''
    return f'''    public class {n}LevyCalculator
    {{
{head}        public decimal LevyFor(decimal net, int country)
        {{
{body}
        }}
    }}
'''

def stock(n):
    keep = rnd.randint(1, 3)
    body = pick(f'''            var left = wanted;
            var remaining = 0;

            foreach (var bin in bins)
            {{
                var taken = Math.Min(left, bin);
                left -= taken;
                remaining += bin - taken;
            }}

            return remaining - left;''', f'''            var best = 0;
            foreach (var bin in bins)
            {{
                if (bin > best)
                    best = bin;
            }}

            var spare = bins.Sum() - best;
            return spare > {keep * 4} ? best + {keep} - wanted : best - wanted;''', f'''            var remaining = bins.Sum();
            var parcels = 0;

            while (wanted > 0)
            {{
                var parcel = Math.Min(wanted, {pick(4, 5, 6)});
                remaining -= parcel;
                wanted -= parcel;
                parcels++;
            }}

            return parcels > {keep + 1} ? remaining - {keep} : remaining;''')
    return f'''    public class {n}StockKeeper
    {{
        public int LeftAfter(List<int> bins, int wanted)
        {{
{body}
        }}
    }}
'''

def risk(n):
    capped = rnd.randint(1, 5)
    return f'''    public class {n}RiskScorer
    {{
        public int Score(decimal gross, int country, int orders, bool express)
        {{
            var score = gross > {pick(300, 400)}m ? {pick(45, 50)} : gross > {pick(100, 150)}m ? {pick(25, 30)} : 5;

            if (country >= {rnd.randint(3, 5)})
                score += {pick(25, 30, 35)};
            if (orders == 0)
                score += {pick(20, 25, 30)};
            else if (orders < 3)
                score += 10;
            if (express)
                score += {pick(5, 10, 15)};

            return country == {capped} ? Math.Min(score, 100) : score;
        }}
    }}
'''

def settlement(n):
    late = pick(5, 8, 10)
    body = pick(f'''            var open = due;
            var received = 0;

            foreach (var payment in payments)
            {{
                open -= payment;
                received++;
                if (open > 0m && received >= {rnd.randint(2, 3)})
                    open += {late}m;
            }}

            return open;''', f'''            var open = due;

            foreach (var payment in payments)
            {{
                if (open <= 0m)
                    break;

                open -= payment;
            }}

            return open < -{pick(10, 20, 30)}m ? 0m : open;''', f'''            var paid = payments.Sum();
            if (payments.Count > {rnd.randint(1, 2)})
                paid -= {late}m;

            return due - paid;''')
    return f'''    public class {n}Settlement
    {{
        public decimal OpenAfter(decimal due, List<decimal> payments)
        {{
{body}
        }}
    }}
'''

def workflow(n):
    guard = pick('', f'''            if (rebate > gross && request.Years > {rnd.randint(3, 6)})
                rebate = gross;
''', f'''            if (request.Segment == {rnd.randint(1, 4)} && rebate > gross)
                rebate = gross;
''', f'''            if (rebate > gross)
                rebate = gross - {pick(0, 1, 5)}m;
''')
    tail = pick('', f'''
            if (sheet.Open < 0m && request.Country == {rnd.randint(1, 5)})
                sheet.Open = 0m;
''', f'''
            if (sheet.Carriage < 0m && !request.Express)
                sheet.Carriage = 0m;
''', f'''
            if (sheet.Left < 0 && request.Orders > {rnd.randint(1, 4)})
                sheet.Left = 0;
''')
    due = pick('net + levy + carriage', 'net + carriage + levy', 'Math.Round(net + levy, 0) + carriage')
    return f'''    public class {n}Workflow
    {{
        private readonly {n}LineReader _lines = new {n}LineReader();
        private readonly {n}PolicySelector _policies = new {n}PolicySelector();
        private readonly {n}CarriageCalculator _carriage = new {n}CarriageCalculator();
        private readonly {n}LevyCalculator _levy = new {n}LevyCalculator();
        private readonly {n}StockKeeper _stock = new {n}StockKeeper();
        private readonly {n}RiskScorer _risk = new {n}RiskScorer();
        private readonly {n}Settlement _settlement = new {n}Settlement();

        public {n}Sheet Run({n}Request request)
        {{
            var gross = _lines.Gross(request.Lines);
            var units = _lines.Units(request.Lines);
            var rebate = _policies.For(request.Segment).Reduction(gross, units, request.Years);
{guard}
            var net = gross - rebate;
            var levy = _levy.LevyFor(net, request.Country);
            var carriage = _carriage.Cost({pick('gross', 'net')}, request.Weight, request.Zone, request.Express);

            var sheet = new {n}Sheet
            {{
                Net = net,
                Levy = levy,
                Carriage = carriage,
                Score = _risk.Score(gross, request.Country, request.Orders, request.Express),
                Left = _stock.LeftAfter(request.Bins, units)
            }};
            sheet.Open = _settlement.OpenAfter({due}, request.Payments);
{tail}
            return sheet;
        }}

        public void Amend({n}Sheet sheet, decimal credit, int returned)
        {{
            sheet.Net -= credit;
            sheet.Open = {pick('sheet.Open - credit', 'sheet.Open > credit ? sheet.Open - credit : sheet.Open')};
            sheet.Left += returned;
        }}
    }}
'''

def models(n):
    return {f'{n}Line': f'''    public class {n}Line
    {{
        public decimal Price {{ get; set; }}
        public int Units {{ get; set; }}
        public int Kind {{ get; set; }}
        public bool Fragile {{ get; set; }}
    }}
''', f'{n}Band': f'''    public class {n}Band
    {{
        public decimal Width {{ get; set; }}
        public decimal Percent {{ get; set; }}
    }}
''', f'{n}Request': f'''    public class {n}Request
    {{
        public List<{n}Line> Lines {{ get; set; }} = new List<{n}Line>();
        public List<int> Bins {{ get; set; }} = new List<int>();
        public List<decimal> Payments {{ get; set; }} = new List<decimal>();
        public int Segment {{ get; set; }}
        public int Years {{ get; set; }}
        public int Zone {{ get; set; }}
        public int Country {{ get; set; }}
        public int Orders {{ get; set; }}
        public decimal Weight {{ get; set; }}
        public bool Express {{ get; set; }}
    }}
''', f'{n}Sheet': f'''    public class {n}Sheet
    {{
        public decimal Net {{ get; set; }}
        public decimal Levy {{ get; set; }}
        public decimal Carriage {{ get; set; }}
        public decimal Open {{ get; set; }}
        public int Score {{ get; set; }}
        public int Left {{ get; set; }}
    }}
'''}

RULES = [('Net', '>=', 0), ('Levy', '>=', 0), ('Carriage', '>=', 0), ('Open', '>=', 0), ('Score', '<=', 100), ('Left', '>=', 0)]

def case(n, var):
    lines = [f'new {n}Line {{ Price = {pick(4, 7, 9, 12, 15, 18, 22, 30, 45, "6.50", "11.25")}m, Units = {pick(0, 1, 2, 3, 4, 5, 8, 12)}, Kind = {rnd.randint(1, 4)}, Fragile = {pick("true", "false")} }}'
             for _ in range(rnd.randint(2, 4))]
    body = [f'var workflow = new {n}Workflow();', f'var request = new {n}Request', '{', '    Lines =', '    {', *[f'        {l},' for l in lines[:-1]], f'        {lines[-1]}', '    },',
            f'    Bins = {{ {", ".join(str(rnd.randint(2, 20)) for _ in range(rnd.randint(1, 3)))} }},']
    payments = [str(pick(10, 20, 25, 40, 60, 90, 120)) + 'm' for _ in range(rnd.randint(0, 3))]
    if payments: body.append(f'    Payments = {{ {", ".join(payments)} }},')
    body += [f'    Segment = {rnd.randint(1, 5)}, Years = {rnd.randint(0, 9)}, Zone = {rnd.randint(1, 9)}, Country = {rnd.randint(1, 6)}, Orders = {rnd.randint(0, 6)},',
             f'    Weight = {rnd.randint(1, 30)}m, Express = {pick("true", "false")}', '};', f'var {var} = workflow.Run(request);']
    extra = rnd.random()
    if extra < .25: body.append(f'workflow.Amend({var}, {pick(5, 10, 20, 35)}m, {rnd.randint(0, 6)});')
    elif extra < .4: body.append(pick(f'{var}.Open = 0m;', f'{var}.Left = Math.Abs({var}.Left);', f'if ({var}.Score > 100)\n                {var}.Score = 100;', f'{var}.Carriage += 6m;'))
    return '\n'.join('            ' + line for line in body)

def write(root, folder, name, text, usings=()):
    os.makedirs(f'{root}/{folder}', exist_ok=True)
    head = ''.join(f'using Backoffice.{u};\n' for u in usings) + ('\n' if usings else '')
    open(f'{root}/{folder}/{name}.cs', 'w', encoding='utf-8', newline='\n').write(f'{head}namespace Backoffice.{folder}\n{{\n{text}}}\n')

PROJECT = '''<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>disable</Nullable>{}
  </PropertyGroup>
</Project>
'''

nouns = rnd.sample(NOUNS, args.modules)
review, run = f'{args.out}/Backoffice', f'{args.out}/run'
cases = {}
for n in nouns:
    var = n[0].lower() + n[1:]
    services = {f'{n}LineReader': line_reader(n), **policies(n), f'{n}RateBook': rate_book(n), f'{n}CarriageCalculator': carriage(n), f'{n}LevyCalculator': levy(n),
                f'{n}StockKeeper': stock(n), f'{n}RiskScorer': risk(n), f'{n}Settlement': settlement(n), f'{n}Workflow': workflow(n)}
    for root in (review, run):
        for name, text in models(n).items(): write(root, 'Models', name, text)
        for name, text in services.items(): write(root, 'Services', name, text, ['Models'])
    cases[n] = [case(n, var) for _ in range(CANDIDATES)]
    probes = '\n\n'.join(f'        public void Try{i}()\n        {{\n{body}\n' + '\n'.join(f'            Console.WriteLine("{n}\\t{i}\\t{p}\\t" + {var}.{p}.ToString(System.Globalization.CultureInfo.InvariantCulture));' for p, _, _ in RULES)
                         + '\n        }' for i, body in enumerate(cases[n]))
    write(run, 'Scenarios', f'{n}Scenarios', f'    public class {n}Scenarios\n    {{\n{probes}\n    }}\n', ['Models', 'Services'])

open(f'{run}/Program.cs', 'w').write(''.join(f'{{ var s = new Backoffice.Scenarios.{n}Scenarios(); ' + ' '.join(f's.Try{i}();' for i in range(CANDIDATES)) + ' }\n' for n in nouns))
open(f'{run}/Run.csproj', 'w').write(PROJECT.format('\n    <OutputType>Exe</OutputType>'))
open(f'{review}/Backoffice.csproj', 'w').write(PROJECT.format(''))
built = subprocess.run(['dotnet', 'run', '--project', f'{run}/Run.csproj', '-v', 'q'], capture_output=True, text=True)
if built.returncode: sys.exit(built.stdout[-3000:] + built.stderr[-2000:])

ends = {}
for row in built.stdout.splitlines():
    n, i, p, v = row.split('\t'); ends.setdefault((n, int(i)), {})[p] = float(v)
broken = lambda values: [f'{p} {op} {limit}' for p, op, limit in RULES if not (values[p] >= limit if op == '>=' else values[p] <= limit)]
margin = lambda values: min(abs(values[p] - limit) for p, _, limit in RULES if p != 'Levy')

kept = []
for n in nouns:
    bad = [i for i in range(CANDIDATES) if broken(ends[n, i])]; good = [i for i in range(CANDIDATES) if not broken(ends[n, i])]
    rnd.shuffle(bad); good.sort(key=lambda i: margin(ends[n, i]))
    bad = sorted(bad, key=lambda i: len(broken(ends[n, i])) > 2)[:rnd.randint(1, 6)]
    kept += [(n, i) for i in bad + good[:KEPT - len(bad)]]
numbers = list(range(1, len(kept) + 1)); rnd.shuffle(numbers)
name = {entry: f'Case{number:03}' for entry, number in zip(kept, numbers)}
key = []
for n in nouns:
    mine = [entry for entry in kept if entry[0] == n]; rnd.shuffle(mine); var = n[0].lower() + n[1:]
    text = '\n\n'.join(f'        public void {name[e]}()\n        {{\n{cases[n][e[1]]}\n        }}' for e in mine)
    write(review, 'Scenarios', f'{n}Scenarios', f'    public class {n}Scenarios\n    {{\n{text}\n    }}\n', ['Models', 'Services'])
    key += [[name[e], f'{var}.{rule}', ends[e][rule.split()[0]]] for e in mine for rule in broken(ends[e])]
json.dump(sorted(key), open(f'{args.out}/key.json', 'w'), indent=0)
open(f'{args.out}/rules.txt', 'w').write(''.join(f'{n[0].lower() + n[1:]}.{p} {op} {limit}\n' for n in nouns for p, op, limit in RULES))
size = [len(open(os.path.join(r, f), encoding='utf-8').read().splitlines()) for r, _, fs in os.walk(review) for f in fs if f.endswith('.cs')]
print(f'{len(size)} files, {sum(size)} lines, {len(kept)} cases, {len(nouns) * len(RULES)} rules, {len(key)} violations in {len({k[0] for k in key})} cases')
from collections import Counter
print(Counter(k[1].split('.')[1] for k in key))
