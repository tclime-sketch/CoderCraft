#!/usr/bin/env python3
"""Reproduce the authored C#/web catalogs; never run by the application.

The prose, code, tests, and markup rules below are curated data, not generated
by an online service. Existing Python/C/C++/Rust IDs and files are untouched.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "data/lessons"


def example(code, output, annotation):
    return dict(code=code, output=output, annotation=annotation)


def lesson(id, title, theory, examples, task, starter, solution, tests, hints,
           why, mistakes, rules=None, project="", **extra):
    return dict(id=id, title=title, minutes=12 if project else 7, theory=theory,
                examples=examples, mistakes=mistakes, project=project,
                exercise=dict(task=task, starter=starter, solution=solution,
                              tests=tests, hints=hints, why=why, rules=rules or [], **extra))


def level(id, title, description, lessons):
    return dict(id=id, title=title, description=description, lessons=lessons)


def write(id, title, symbol, order, description, outcome, levels, weekly):
    directory = ROOT / id
    directory.mkdir(exist_ok=True)
    data = dict(id=id, title=title, language=id, symbol=symbol, order=order,
                description=description, outcome=outcome, levels=levels)
    (directory / "course.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n")
    (directory / "weekly.json").write_text(json.dumps(dict(templates=weekly), indent=2)+"\n")


USINGS = "using System;\nusing System.Collections.Generic;\nusing System.Linq;\nusing System.IO;\n"


def cs(body="", main="", types=""):
    return USINGS + types + "\npublic class Program {\n" + body + "\npublic static void Main(string[] args){\n" + main + "\n}\n}\n"


def ce(main, output, annotation, body="", types=""):
    return example(cs(body, main, types), output, annotation)


def cl(id, title, theory, samples, task, starter_body, body, assertions,
       hints, why, mistakes, main="", types="", starter_types=None, project="", rules=None):
    return lesson(id, title, theory, samples, task,
                  cs(starter_body, main, types if starter_types is None else starter_types),
                  cs(body, main, types), [dict(assertions=assertions, stdout="")],
                  hints, why, mistakes, rules, project)


def csharp():
    fundamentals = [
        lesson("hello", "A first message from C#",
               "C# runs on .NET (or a compatible Mono installation). Codercraft compiles locally, never downloads NuGet packages, and shows setup guidance if the optional compiler is absent.\n\nA class groups members. Main is the executable entry point; static means no Program instance is required. Console.WriteLine writes a newline; Console.Write doesn't. Braces group statements and semicolons end them. We'll use a traditional Program class so the same examples also work with older Mono compilers.",
               [ce('Console.WriteLine("Hello, moon!");', "Hello, moon!\n", "WriteLine includes a newline."),
                ce('Console.Write("Small ");Console.WriteLine("steps");', "Small steps\n", "Write and WriteLine can compose a line.")],
               "Display Hello, moon! then I am learning C#. on separate lines.",
               cs(main="// Add your messages."), cs(main='Console.WriteLine("Hello, moon!");Console.WriteLine("I am learning C#.");'),
               [dict(stdout="Hello, moon!\nI am learning C#.\n")],
               ["Keep the provided Main method.", "Call Console.WriteLine for each line.", "Match the requested punctuation exactly."],
               "The .NET entry point writes two lines in order.", "C# is case-sensitive: Console and WriteLine need their capital letters."),
        cl("variables", "Typed values and readable messages",
           "Declare int for whole numbers, bool for true/false, and string for text. Initialize local variables before reading them. var infers a fixed compile-time type; it doesn't turn the variable into dynamically typed data.\n\nString interpolation inserts expressions with $\"...{value}...\". A const value cannot change after declaration. Decimal is useful when base-ten fractional arithmetic matters; our final task app stores no money. Choose a type according to the data, not just because an example happened to use it.",
           [ce('string name="Luna";int xp=25;Console.WriteLine($"{name}: {xp}");', "Luna: 25\n", "Interpolation formats typed values."),
            ce('const int duration=5;var sessions=3;Console.WriteLine(duration*sessions);', "15\n", "var infers int from the initializer.")],
           "Implement public static string Summary(string name,int lessons), returning NAME completed N lessons. including its final period.",
           'public static string Summary(string name,int lessons){return "";}', 'public static string Summary(string name,int lessons){return $"{name} completed {lessons} lessons.";}', 
           'Expect(Program.Summary("Luna",4)=="Luna completed 4 lessons.");Expect(Program.Summary("Rui",0)=="Rui completed 0 lessons.");',
           ["Return text, rather than printing inside Summary.", "Use an interpolated string.", 'Insert {name} and {lessons} into the requested sentence.'],
           "A typed reusable method produces messages for different callers.", "An interpolation needs $ before the opening quote."),
        cl("arithmetic", "Complete groups and leftovers",
           "Integer / truncates the quotient and % returns a remainder. A floating-point or decimal operand changes division's type. Casting after integer division can't restore an already discarded fraction.\n\nTypes have finite ranges. checked arithmetic can detect overflow rather than silently relying on it; test data in this lesson is deliberately small. A divisor must not be zero. Keep calculations separate from display so later code can reuse them.",
           [ce('Console.WriteLine($"{23/5} {23%5}");', "4 3\n", "Quotient and remainder describe five-minute groups."),
            ce('decimal mean=7m/2m;Console.WriteLine(mean.ToString("F2",System.Globalization.CultureInfo.InvariantCulture));', "3.50\n", "The m suffix chooses decimal; invariant formatting makes output predictable.")],
           "Implement Sessions(int minutes), returning zero for negative input and otherwise complete five-minute sessions.",
           'public static int Sessions(int minutes){return 0;}', 'public static int Sessions(int minutes){return minutes<0?0:minutes/5;}',
           'Expect(Program.Sessions(23)==4);Expect(Program.Sessions(0)==0);Expect(Program.Sessions(-2)==0);',
           ["Guard the negative range.", "Use integer division by five.", "Return the calculation, not a formatted message."],
           "The calculation has an explicit invalid-range policy.", "Don't divide by zero or assume floating-point values are exact decimal money."),
        lesson("input", "Input without conversion exceptions",
               "Console.ReadLine returns the next line, or null at EOF. int.TryParse converts a complete valid integer and reports success through bool, placing the value in an out parameter.\n\nUse TryParse for expected user mistakes instead of throwing exceptions with int.Parse. A blank line, EOF, junk, or an overflowing integer is invalid input, not a reason to crash. Tests supply input automatically, so avoid extra prompts unless requested.",
               [ce('int n;Console.WriteLine(int.TryParse("12",out n)?n.ToString():"Invalid");', "12\n", "TryParse returns both a success flag and an output value."),
                ce('int n;Console.WriteLine(int.TryParse("12junk",out n)?"Valid":"Please enter a number.");', "Please enter a number.\n", "A numeric prefix isn't enough.")],
               "Read one line. If int.TryParse succeeds, print Minutes: N; otherwise print Please enter a number.",
               cs(main='string text=Console.ReadLine();\n// Parse and respond.'), cs(main='int n;if(int.TryParse(Console.ReadLine(),out n))Console.WriteLine($"Minutes: {n}");else Console.WriteLine("Please enter a number.");'),
               [dict(stdin="12\n", stdout="Minutes: 12\n"), dict(stdin="moon\n", stdout="Please enter a number.\n"), dict(stdin="", stdout="Please enter a number.\n")],
               ["Declare an int for the out result.", "Use if(int.TryParse(...,out n)).", "Handle the false branch with the exact friendly message."],
               "Expected invalid input never becomes an unhandled conversion exception.", "ReadLine can return null; TryParse handles that as a failed conversion.")
    ]
    logic = [
        cl("conditions", "Make one deliberate choice",
           "if requires a bool condition. Comparisons include == and >=; &&, ||, and ! combine boolean values. Logical operators short-circuit. Assignment = is not an equality test.\n\nOrder overlapping thresholds from largest to smallest. Use braces to make the controlled statements clear. A method can return early once an answer is known.",
           [ce('int minutes=10;Console.WriteLine(minutes>=5?"Learn":"Rest");', "Learn\n", "A conditional expression chooses between compatible values."),
            ce('bool rested=true;Console.WriteLine(rested&&5>=5);', "True\n", "Boolean conditions are explicit.")],
           "Implement Plan(int minutes): at least 15 returns Full lesson; at least 5 returns Quick review; otherwise Rest tonight.",
           'public static string Plan(int minutes){return "";}', 'public static string Plan(int minutes){if(minutes>=15)return "Full lesson";if(minutes>=5)return "Quick review";return "Rest tonight.";}',
           'Expect(Program.Plan(15)=="Full lesson");Expect(Program.Plan(5)=="Quick review");Expect(Program.Plan(4)=="Rest tonight.");',
           ["Check the largest threshold first.", "Use >= to include exact boundaries.", "Return the small-range message last."],
           "Ordered conditions partition input into clear outcomes.", "A semicolon immediately after if creates an empty controlled statement."),
        lesson("for-loops", "Accumulate a little at a time",
               "A for loop groups initialization, condition, and update. for(int i=1;i<=n;i++) visits 1 through n. Declare an accumulator outside the loop so it retains earlier additions.\n\nwhile is useful when a condition determines repetition. Both loop forms need progress toward termination. Codercraft stops infinite loops with a timeout, but the useful fix is to inspect the condition and update.",
               [ce('for(int i=1;i<=3;i++)Console.WriteLine(i);', "1\n2\n3\n", "An inclusive upper bound visits three numbers."),
                ce('int n=3;while(n>0){Console.Write($"{n} ");n--;}Console.WriteLine("Ready");', "3 2 1 Ready\n", "The update makes the condition eventually false.")],
               "Read n from 0 to 80. Use a for loop to sum 1 through n and print the total once.",
               cs(main='int n;if(!int.TryParse(Console.ReadLine(),out n))return;int total=0;\n// Sum the range.'),
               cs(main='int n;if(!int.TryParse(Console.ReadLine(),out n))return;int total=0;for(int i=1;i<=n;i++)total+=i;Console.WriteLine(total);'),
               [dict(stdin="4\n",stdout="10\n"),dict(stdin="0\n",stdout="0\n"),dict(stdin="80\n",stdout="3240\n")],
               ["Keep total outside the loop.", "Visit i=1 through i<=n.", "Print after all additions."],
               "Each included number contributes once, and the empty case remains zero.", "Resetting total inside the loop loses previous work.",
               rules=[dict(type="regex",pattern=r"\bfor\s*\(",description="a for loop")]),
        cl("switch", "A readable menu",
           "switch maps a value to constant cases. Use break or return to end a case; C# prevents ordinary accidental fallthrough between nonempty sections. A default handles unsupported values.\n\nC# can switch on strings as well as integers. For a beginner menu, classic case syntax is easy to read and works on both .NET and older Mono. Pattern matching provides more advanced possibilities later.",
           [ce('int n=2;switch(n){case 1:Console.WriteLine("Read");break;case 2:Console.WriteLine("Build");break;default:Console.WriteLine("Rest");break;}', "Build\n", "Exactly one section handles this choice."),
            ce('string command="QUIT";switch(command){case "QUIT":Console.WriteLine("Good night");break;default:Console.WriteLine("Try again");break;}', "Good night\n", "String cases compare text values.")],
           "Implement Menu(int choice) using switch: 1 returns Read, 2 returns Build, default returns Unknown choice.",
           'public static string Menu(int choice){return "";}', 'public static string Menu(int choice){switch(choice){case 1:return "Read";case 2:return "Build";default:return "Unknown choice.";}}',
           'Expect(Program.Menu(1)=="Read");Expect(Program.Menu(2)=="Build");Expect(Program.Menu(9)=="Unknown choice.");',
           ["Add a section for each known number.", "A return can finish each case.", "Include default."],
           "The method has a predictable response for unsupported choices.", "Don't omit the fallback path.",
           rules=[dict(type="regex",pattern=r"\bswitch\s*\(",description="a switch menu")]),
        lesson("study-planner", "Mini-project: an evening plan",
               "Combine input, a loop, and a summary. Each full session consumes five minutes. Track remaining minutes and sessions separately, and test zero, just below five, exactly five, and an ordinary value.\n\nBoundary-first testing helps later with list indices and file counts. Keeping calculation separate from presentation makes it easier to replace the CLI with a future desktop interface.",
               [ce('int budget=12,count=0;while(budget>=5){budget-=5;count++;}Console.WriteLine($"{count} {budget}");', "2 2\n", "Each iteration consumes one full session."),
                ce('int count=0;if(count==0)Console.WriteLine("Rest is welcome.");', "Rest is welcome.\n", "An empty plan deserves kind feedback.")],
               "Read a budget from 0 to 120. Use while to spend five minutes per session. Print Sessions: N and Remaining: M; add Rest is welcome. if there are no sessions.",
               cs(main='int budget;if(!int.TryParse(Console.ReadLine(),out budget))return;int sessions=0;\n// Plan and summarize.'),
               cs(main='int budget;if(!int.TryParse(Console.ReadLine(),out budget))return;int sessions=0;while(budget>=5){budget-=5;sessions++;}Console.WriteLine($"Sessions: {sessions}\\nRemaining: {budget}");if(sessions==0)Console.WriteLine("Rest is welcome.");'),
               [dict(stdin="12\n",stdout="Sessions: 2\nRemaining: 2\n"),dict(stdin="5\n",stdout="Sessions: 1\nRemaining: 0\n"),dict(stdin="0\n",stdout="Sessions: 0\nRemaining: 0\nRest is welcome.\n")],
               ["Both variables change during planning.", "Subtract five and increase the count per iteration.", "Print the final summary outside the loop."],
               "The loop handles exact and empty budgets without a special-case calculation.", "Using >5 would miss exactly five minutes.",
               rules=[dict(type="regex",pattern=r"\bwhile\s*\(",description="a bounded while loop")],project="Evening planner")
    ]
    collections = [
        cl("strings", "Immutable text and clear comparison",
           "A C# string is immutable: operations like Trim and Replace return another string instead of changing the original. == compares string contents, not object identity.\n\nLength counts UTF-16 code units, not necessarily visible characters. Avoid arbitrary slicing of user text when preserving Unicode matters. Use StringComparison.Ordinal for explicit case-sensitive identifier comparisons and an intentional policy for case-insensitive user-facing search.",
           [ce('string name="  Luna  ";string clean=name.Trim();Console.WriteLine($"[{clean}]");', "[Luna]\n", "Store the returned trimmed string."),
            ce('Console.WriteLine("moonrise".Contains("moon"));', "True\n", "Contains searches for the requested substring.")],
           "Implement CleanTitle(string text). Return empty text for null; otherwise return Trim() without changing the caller's string.",
           'public static string CleanTitle(string text){return "";}', 'public static string CleanTitle(string text){return text==null?"":text.Trim();}',
           'string original="  Read  ";Expect(Program.CleanTitle(original)=="Read");Expect(original=="  Read  ");Expect(Program.CleanTitle(null)=="");',
           ["Handle null first.", "Trim returns a new result.", "Return the normalized text."],
           "The helper normalizes input without a hidden mutation.", "Calling Trim without using its return value doesn't trim the original."),
        cl("lists", "A list that grows with your data",
           "List<T> owns an ordered growable collection. Add appends, Count reports active items, and RemoveAt deletes by index. Arrays have fixed length; lists suit a changing task collection.\n\nforeach visits each element without manual indexing. Don't structurally modify a list during ordinary foreach iteration; use a different loop or a staged change. User-supplied indices need checks before the indexer or RemoveAt.",
           [ce('var values=new List<int>{2,4};values.Add(6);foreach(int value in values)Console.WriteLine(value);', "2\n4\n6\n", "The generic list guarantees integer elements."),
            ce('var values=new List<string>();Console.WriteLine(values.Count);', "0\n", "An empty list is a valid collection.")],
           "Implement PositiveSum(List<int> values), summing only positive entries. Inputs and total fit int; an empty list returns zero.",
           'public static int PositiveSum(List<int> values){return 0;}', 'public static int PositiveSum(List<int> values){int total=0;foreach(int value in values)if(value>0)total+=value;return total;}',
           'Expect(Program.PositiveSum(new List<int>{2,-1,5})==7);Expect(Program.PositiveSum(new List<int>())==0);',
           ["Keep a running total.", "Visit each value with foreach.", "Only add values greater than zero."],
           "The list's length doesn't need to be guessed or manually tracked.", "Use i<Count rather than i<=Count if you choose indexing."),
        cl("dictionaries", "Look up a value by its key",
           "Dictionary<TKey,TValue> associates keys with values. The indexer throws for an absent key on reads; TryGetValue combines lookup and absence handling. Don't assume dictionary iteration has a meaningful sorted order.\n\nChoose a comparer explicitly when key identity matters. StringComparer.Ordinal treats identifiers as exact text; OrdinalIgnoreCase makes another deliberate policy. Repeated titles in our final organizer are rejected using ordinal equality.",
           [ce('var xp=new Dictionary<string,int>{{"Luna",25}};int n;Console.WriteLine(xp.TryGetValue("Luna",out n)?n:0);', "25\n", "TryGetValue supplies a success flag and value."),
            ce('var xp=new Dictionary<string,int>();int n;Console.WriteLine(xp.TryGetValue("Rui",out n)?n:0);', "0\n", "The absent case is normal control flow.")],
           "Implement XpFor(Dictionary<string,int> xp,string name), using TryGetValue and returning zero when absent.",
           'public static int XpFor(Dictionary<string,int> xp,string name){return 0;}', 'public static int XpFor(Dictionary<string,int> xp,string name){int n;return xp.TryGetValue(name,out n)?n:0;}',
           'var xp=new Dictionary<string,int>{{"Luna",25}};Expect(Program.XpFor(xp,"Luna")==25);Expect(Program.XpFor(xp,"Rui")==0);Expect(xp.Count==1);',
           ["Declare an output integer.", "Use TryGetValue, not the indexer.", "Return zero on false without inserting."],
           "Read-only lookup has a clear absent-key policy.", "An unknown dictionary key isn't safe to read using the indexer."),
        cl("linq", "A pipeline with a clear result",
           "LINQ supplies typed collection operations such as Where, Select, OrderBy, and Distinct through System.Linq. A lambda n=>n>0 describes a small function.\n\nMany LINQ operations are deferred: they don't enumerate until the result is consumed. ToList materializes a snapshot. Avoid side effects in query lambdas, and don't assume Distinct sorts its output. Sort explicitly when order matters.",
           [ce('var values=new[]{3,-1,2};Console.WriteLine(string.Join(",",values.Where(n=>n>0).OrderBy(n=>n)));', "2,3\n", "Filtering and sorting have distinct jobs."),
            ce('var lengths=new[]{"Moon","Sky"}.Select(s=>s.Length).ToList();Console.WriteLine(string.Join(",",lengths));', "4,3\n", "Projection creates another shape of data.")],
           "Implement UniqueSorted(List<int> values), returning a new List<int> using Distinct, OrderBy, and ToList. Preserve the input.",
           'public static List<int> UniqueSorted(List<int> values){return values;}', 'public static List<int> UniqueSorted(List<int> values){return values.Distinct().OrderBy(n=>n).ToList();}',
           'var v=new List<int>{3,1,3,-2};Expect(Program.UniqueSorted(v).SequenceEqual(new[]{-2,1,3}));Expect(v.Count==4);Expect(Program.UniqueSorted(new List<int>()).Count==0);',
           ["Remove duplicates with Distinct.", "Sort explicitly using OrderBy.", "Materialize with ToList before returning."],
           "The pipeline communicates intent and returns an independent snapshot.", "Distinct alone doesn't promise sorted order.")
    ]
    functions = [
        cl("methods", "Give a reusable job a name",
           "A method signature names its result type and parameter types. static methods can be called without an instance; instance methods operate on a particular object's state.\n\nReturn results rather than printing inside every helper. The caller then chooses terminal, GUI, or test output. Optional arguments need sensible defaults, and a helper must validate preconditions like a nonzero divisor.",
           [ce('Console.WriteLine(Double(4));', "8\n", "The helper returns a calculation.", 'public static int Double(int n){return n*2;}'),
            ce('Console.WriteLine(Sessions(12,3));', "4\n", "A parameter makes the operation reusable.", 'public static int Sessions(int n,int duration=5){return n/duration;}')],
           "Implement SessionsWithDuration(int minutes,int duration=5). Return zero for negative minutes or non-positive duration, else complete sessions.",
           'public static int SessionsWithDuration(int minutes,int duration=5){return 0;}', 'public static int SessionsWithDuration(int minutes,int duration=5){if(minutes<0||duration<=0)return 0;return minutes/duration;}',
           'Expect(Program.SessionsWithDuration(12)==2);Expect(Program.SessionsWithDuration(12,3)==4);Expect(Program.SessionsWithDuration(-1)==0);Expect(Program.SessionsWithDuration(12,0)==0);',
           ["Guard both invalid ranges.", "Use an early return for invalid input.", "Divide only on the valid path."],
           "A clear signature and validation make the calculation usable by several interfaces.", "A return value and console output are different responsibilities."),
        cl("out-parameters", "A success flag and an output value",
           "Ordinary parameters pass values; for a class reference, the reference value is copied, not the entire object. out explicitly lets a method assign a caller's variable and requires assignment before returning.\n\nThe Try pattern combines bool success with an out value. Use it for expected conversion failures. ref has a different contract: the caller must initialize the variable, and the method may read and replace it. Prefer ordinary returns when one result is sufficient.",
           [ce('int n;Console.WriteLine(int.TryParse("42",out n));Console.WriteLine(n);', "True\n42\n", "TryParse follows the bool-plus-out convention."),
            ce('int n;bool ok=TryDouble(3,out n);Console.WriteLine($"{ok}: {n}");', "True: 6\n", "Your own method can use the same contract.", 'public static bool TryDouble(int n,out int result){result=n*2;return true;}')],
           "Implement TryMinutes(string text,out int minutes). Accept trimmed integers 0–1440. On any failure set minutes=0 and return false.",
           'public static bool TryMinutes(string text,out int minutes){minutes=0;return false;}', 'public static bool TryMinutes(string text,out int minutes){int n;if(!int.TryParse(text,out n)||n<0||n>1440){minutes=0;return false;}minutes=n;return true;}',
           'int n;Expect(Program.TryMinutes(" 12 ",out n)&&n==12);Expect(!Program.TryMinutes("junk",out n)&&n==0);Expect(!Program.TryMinutes("1441",out n)&&n==0);Expect(!Program.TryMinutes(null,out n));',
           ["Parse into a temporary local.", "Check the range after conversion.", "Assign the out value on every return path."],
           "The output parameter never contains an ambiguous stale result.", "An out parameter must be assigned even when the method returns false."),
        cl("namespaces", "Keep related names together",
           "A namespace groups types and prevents collisions. using shortens names; it doesn't download a package or copy source. A project may split classes into files compiled together.\n\nA class library exposes public types/methods to consumers. Keep internal helpers non-public where possible. Codercraft's exercises compile a single source, but namespaces and classes preserve the structure you can later split into a normal .csproj.",
           [ce('Console.WriteLine(Planning.Tools.Duration());', "5\n", "The fully qualified name identifies the group.", types='namespace Planning{public static class Tools{public static int Duration(){return 5;}}}'),
            ce('Console.WriteLine(Math.Max(0,-2));', "0\n", "System.Math is another namespaced helper type.")],
           "Define namespace Planning with public static class Tools and public static int Sessions(int minutes), returning zero for negative minutes, otherwise minutes/5.",
           "", "", 'Expect(Planning.Tools.Sessions(12)==2);Expect(Planning.Tools.Sessions(-1)==0);',
           ["Put the helper outside Program.", "Expose both the class and its method publicly.", "Keep validation inside Sessions."],
           "A named public interface can move into a library without changing callers.", "A using directive isn't a package installation.",
           types='namespace Planning{public static class Tools{public static int Sessions(int minutes){return minutes<0?0:minutes/5;}}}',
           starter_types='namespace Planning{\n// Add the public helper type.\n}'),
        cl("exceptions", "Recover at a useful boundary",
           "Exceptions report failures that can't be represented by an ordinary result at that point. Catch a specific type when you can recover; don't hide every exception or continue with partially valid state.\n\nUse TryParse for ordinary numeric mistakes. File operations can still throw for permissions, missing paths, and corrupt encodings. Our final app catches those at its save/load boundary, preserving the live model. finally and using support reliable cleanup.",
           [ce('try{throw new InvalidDataException("A version is missing.");}catch(InvalidDataException e){Console.WriteLine(e.Message);}', "A version is missing.\n", "A specific error gets a meaningful boundary response."),
            ce('using(var text=new StringReader("Read\\nBuild")){Console.WriteLine(text.ReadLine());}', "Read\n", "using disposes an IDisposable even after an exception.")],
           "Implement ReadFirst(string text), reading one line through StringReader inside a using block. Return empty text for null or no line.",
           'public static string ReadFirst(string text){return "";}', 'public static string ReadFirst(string text){using(var input=new StringReader(text??"")){return input.ReadLine()??"";}}',
           'Expect(Program.ReadFirst("Read\\nBuild")=="Read");Expect(Program.ReadFirst("")=="");Expect(Program.ReadFirst(null)=="");',
           ["Replace null with empty text.", "Create the reader inside using(...).", "ReadLine can itself return null."],
           "Resource lifetime is explicit even when later reader code fails.", "Don't catch all errors merely to pretend an operation succeeded.")
    ]
    objects = [
        cl("classes", "Encapsulate state and its rules",
           "A class is a reference type: assigning its variable copies a reference to the same object. Fields store state, and methods control permitted changes. private hides implementation details; public exposes the supported interface.\n\nA constructor establishes initial invariants. A read-only property can expose observations without allowing arbitrary replacement. Classes needn't expose writable lists just because they own one.",
           [ce('var a=new Counter();var b=a;b.Increment();Console.WriteLine(a.Value);', "1\n", "Both references identify the same object.", types='public class Counter{private int value;public int Value{get{return value;}}public void Increment(){value++;}}'),
            ce('var a=new Counter();var b=new Counter();a.Increment();Console.WriteLine(b.Value);', "0\n", "Two new expressions create independent instances.", types='public class Counter{private int value;public int Value{get{return value;}}public void Increment(){value++;}}')],
           "Implement class Counter with private int value initialized to zero, public Increment(), and a public read-only int Value property.",
           "", "", 'var a=new Counter();var b=new Counter();a.Increment();a.Increment();Expect(a.Value==2&&b.Value==0);',
           ["Put the field inside the class.", "Expose a getter without a public setter.", "Increment updates the private field."],
           "An object's interface controls how its state changes.", "Two references to one class instance aren't independent copies.",
           types='public class Counter{private int value=0;public void Increment(){value++;}public int Value{get{return value;}}}',
           starter_types='public class Counter{\n// Add private state and the public interface.\n}'),
        cl("properties", "Validate at the model boundary",
           "Properties provide method-like access with field-like syntax. A private setter lets the class change a value while callers only observe it. A constructor is a useful place to normalize input and reject invalid initial state.\n\nAvoid throwing from a harmless getter. Keep validation in the mutation or factory that receives new user data. Our task class owns its title and completion state, while the organizer validates additions.",
           [ce('var task=new TaskItem("Read");Console.WriteLine(task.Title);', "Read\n", "The constructor initializes the externally readable property.", types='public class TaskItem{public string Title{get;private set;}public TaskItem(string title){Title=title;}}'),
            ce('var task=new TaskItem("Read");task.Complete();Console.WriteLine(task.Done);', "True\n", "A named operation changes completion deliberately.", types='public class TaskItem{public string Title{get;private set;}public bool Done{get;private set;}public TaskItem(string title){Title=title;}public void Complete(){Done=true;}}')],
           "Implement public TaskItem(string title), read-only-to-callers Title and Done properties, and Complete(). New tasks begin incomplete; Complete is idempotent.",
           "", "", 'var t=new TaskItem("Read");Expect(t.Title=="Read"&&!t.Done);t.Complete();t.Complete();Expect(t.Done);',
           ["Use private set on both properties.", "Set the title in the constructor.", "Complete should assign true rather than toggle."],
           "The interface exposes a deliberate transition rather than arbitrary flags.", "A Complete operation shouldn't toggle an already completed task back open.",
           types='public class TaskItem{public string Title{get;private set;}public bool Done{get;private set;}public TaskItem(string title){Title=title;Done=false;}public void Complete(){Done=true;}}',
           starter_types='public class TaskItem{\n// Add properties, constructor, and completion method.\n}'),
        cl("interfaces", "Describe the capability you need",
           "An interface names operations without choosing their implementation. Different classes can satisfy the same contract. This supports substituting a memory store in tests or a file store in production.\n\nComposition often communicates intent more clearly than a deep inheritance tree. Accept a narrow capability rather than a large concrete object when the caller only needs one operation. Don't make an interface for every class mechanically: introduce it when substitution is useful.",
           [ce('IGreeter g=new MoonGreeter();Console.WriteLine(g.Greet());', "Hello, moon!\n", "The caller depends on the capability.", types='public interface IGreeter{string Greet();}public class MoonGreeter:IGreeter{public string Greet(){return "Hello, moon!";}}'),
            ce('Console.WriteLine(Twice(new SmallStep()));', "2\n", "The implementation can vary.", 'public static int Twice(IStep step){return step.Size()*2;}', 'public interface IStep{int Size();}public class SmallStep:IStep{public int Size(){return 1;}}')],
           "Implement public interface ILabel { string Text(); } and class MoonLabel returning Moon Book. Implement Program.Render(ILabel label) returning [TEXT].",
           'public static string Render(ILabel label){return "";}', 'public static string Render(ILabel label){return "["+label.Text()+"]";}',
           'Expect(Program.Render(new MoonLabel())=="[Moon Book]");Expect(Program.Render(new AlternateLabel())=="[Other]");',
           ["The class implements the named interface.", "Call the capability rather than hardcoding Moon Book in Render.", "Surround the returned text with brackets."],
           "The renderer works for any implementation of the small contract.", "A concrete-type check would defeat this substitution.",
           types='public interface ILabel{string Text();}public class MoonLabel:ILabel{public string Text(){return "Moon Book";}}public class AlternateLabel:ILabel{public string Text(){return "Other";}}',
           starter_types='public interface ILabel{string Text();}\npublic class MoonLabel:ILabel{public string Text(){return "";}}\npublic class AlternateLabel:ILabel{public string Text(){return "Other";}}'),
        cl("enums-events", "Named states and small callbacks",
           "An enum gives names to related states, avoiding undocumented integer flags. A delegate represents a callable method; Action is a common built-in delegate for a callback without a return value.\n\nAn event restricts who can raise notifications, while subscribers register handlers. GUI controls use events for clicks. Keep model work separate from the event handler so it stays testable without opening a window. A callback can be absent, so check before invoking.",
           [ce('State state=State.Done;Console.WriteLine(state);', "Done\n", "A named state is clearer than a magic number.", types='public enum State{Open,Done}'),
            ce('Action action=()=>Console.WriteLine("One small step");action();', "One small step\n", "A lambda supplies a callback.")],
           "Implement RunTwice(Action action), invoking a non-null callback exactly twice and safely doing nothing for null.",
           'public static void RunTwice(Action action){}', 'public static void RunTwice(Action action){if(action==null)return;action();action();}',
           'int count=0;Program.RunTwice(()=>count++);Expect(count==2);Program.RunTwice(null);',
           ["Guard null first.", "Call the delegate with ().", "Don't introduce a loop that runs more than twice."],
           "The callback is decoupled from whatever UI triggers it.", "A callback that captures a UI object must not be kept longer than its intended lifetime.")
    ]
    model = '''public class TaskItem{public string Title{get;private set;}public bool Done{get;private set;}public TaskItem(string title){Title=title;}public void Complete(){Done=true;}}
public class Organizer{private List<TaskItem> rows=new List<TaskItem>();public int Count{get{return rows.Count;}}public IEnumerable<TaskItem> Entries{get{return rows.AsReadOnly();}}
public bool Add(string text){if(text==null)return false;string title=text.Trim();if(title.Length==0||title.Length>80||title.IndexOfAny(new[]{'\\r','\\n','\\t'})>=0||rows.Count>=20||rows.Any(t=>t.Title==title))return false;rows.Add(new TaskItem(title));return true;}
public bool Complete(int number){if(number<1||number>rows.Count)return false;rows[number-1].Complete();return true;}
public bool Remove(int number){if(number<1||number>rows.Count)return false;rows.RemoveAt(number-1);return true;}
}'''
    command = '''public static string Command(Organizer book,string line){
if(line=="LIST"){if(book.Count==0)return "Your list is quiet.";return string.Join("\\n",book.Entries.Select((t,i)=>$"{i+1}. [{(t.Done?"x":" ")}] {t.Title}"));}
if(line.StartsWith("ADD ",StringComparison.Ordinal))return book.Add(line.Substring(4))?"Added.":"Could not add task.";
if(line.StartsWith("DONE ",StringComparison.Ordinal)||line.StartsWith("REMOVE ",StringComparison.Ordinal)){bool remove=line.StartsWith("REMOVE ",StringComparison.Ordinal);int n;if(!int.TryParse(line.Substring(remove?7:5),out n))return "Invalid task number.";return (remove?book.Remove(n):book.Complete(n))?(remove?"Removed.":"Marked complete."):"Invalid task number.";}return "Unknown command."; }'''
    persistence = '''public static bool Save(Organizer book,string path){string temp=path+".tmp";try{var lines=new List<string>{"MOON_TASKS_V1",book.Count.ToString(System.Globalization.CultureInfo.InvariantCulture)};lines.AddRange(book.Entries.Select(t=>(t.Done?"1":"0")+"\\t"+t.Title));File.WriteAllLines(temp,lines,new System.Text.UTF8Encoding(false,true));if(File.Exists(path))File.Replace(temp,path,null);else File.Move(temp,path);return true;}catch(IOException){return false;}catch(UnauthorizedAccessException){return false;}finally{try{if(File.Exists(temp))File.Delete(temp);}catch(IOException){}catch(UnauthorizedAccessException){}}}
public static bool Load(string path,out Organizer result){result=null;try{string[] lines=File.ReadAllLines(path,new System.Text.UTF8Encoding(false,true));int count;if(lines.Length<2||lines[0]!="MOON_TASKS_V1"||!int.TryParse(lines[1],out count)||count<0||count>20||lines.Length!=count+2)return false;var staged=new Organizer();for(int i=0;i<count;i++){string row=lines[i+2];if(row.Length<3||row[1]!='\\t'||(row[0]!='0'&&row[0]!='1')||!staged.Add(row.Substring(2)))return false;if(row[0]=='1')staged.Complete(i+1);}result=staged;return true;}catch(IOException){return false;}catch(UnauthorizedAccessException){return false;}catch(System.Text.DecoderFallbackException){return false;}}'''
    cli = '''string path=args.Length>0?args[0]:"moon-tasks.txt";var book=new Organizer();Console.WriteLine("Moon Tasks ready.");string line;while((line=Console.ReadLine())!=null){if(line=="QUIT"){Console.WriteLine("Good night.");break;}if(line.Length==0)continue;if(line.Length>256){Console.WriteLine("Command too long.");continue;}if(line=="SAVE"){Console.WriteLine(Save(book,path)?"Saved.":"Couldn't save yet.");continue;}if(line=="LOAD"){Organizer restored;if(Load(path,out restored)){book=restored;Console.WriteLine("Loaded.");}else Console.WriteLine("Couldn't load; your list is unchanged.");continue;}Console.WriteLine(Command(book,line));}'''
    forms = '''#if WINDOWS_FORMS
using System;
using System.Windows.Forms;
public class Program{[STAThread]public static void Main(){Application.EnableVisualStyles();var window=new Form{Text="Moon Counter",Width=340,Height=180};var button=new Button{Text="One small step",Dock=DockStyle.Fill};int count=0;button.Click+=(s,e)=>button.Text="Steps: "+(++count);window.Controls.Add(button);Application.Run(window);}}
#else
using System;
public class Program{public static void Main(){Console.WriteLine("WinForms is optional and Windows-only.");}}
#endif
'''
    projects = [
        cl("optional-winforms", "Optional horizon: a WinForms window",
           "Windows Forms is a Windows-only .NET GUI toolkit. It isn't required for this Linux-friendly console course. A button's Click event calls a handler; Application.Run starts the message loop.\n\nOn Windows with a .NET SDK, create a WinForms project, replace Program.cs with example two, and add WINDOWS_FORMS to DefineConstants in the project file. Keep its netX.0-windows target and UseWindowsForms=true. Run dotnet run on Windows. The guarded branch is a real small counter window; Codercraft builds only its console fallback.\n\nDon't present WinForms as cross-platform. A future Linux GUI would need a different toolkit; your model can remain reusable either way.",
           [ce('int count=0;Action click=()=>count++;click();Console.WriteLine(count);', "1\n", "Event-like behavior is testable without a window."),
            example(forms, "WinForms is optional and Windows-only.\n", "The actual Windows branch is intentionally inactive in Codercraft.")],
           "Implement OnClicks(Action click,int count), invoking the callback count times for nonnegative counts, and doing nothing for negative counts or a null action.",
           'public static void OnClicks(Action click,int count){}', 'public static void OnClicks(Action click,int count){if(click==null)return;for(int i=0;i<count;i++)click();}',
           'int n=0;Program.OnClicks(()=>n++,3);Expect(n==3);Program.OnClicks(()=>n++,-1);Expect(n==3);Program.OnClicks(null,2);',
           ["Guard null.", "Use a bounded loop.", "Keep UI-specific code outside this helper."],
           "The callback contract is verified independently of Windows.", "A Windows GUI cannot be validated by merely running a Linux console fallback."),
        cl("task-model", "Moon Tasks · a protected organizer",
           "The organizer owns up to twenty tasks. Titles are trimmed, unique, single-line text up to eighty UTF-16 code units. A TaskItem protects Title and Done with private setters.\n\nExpose Entries as an enumerable read-only collection instead of a writable list. Add validates before mutation. Complete marks rather than toggles, and Remove checks one-based selections. The same model can serve console commands or an optional future GUI.",
           [ce('Console.WriteLine(new TaskItem("Read").Title);', "Read\n", "A task owns a stable title.", types=model),
            ce('var book=new Organizer();book.Add("Read");Console.WriteLine(book.Count);', "1\n", "The organizer controls accepted additions.", types=model)],
           "Complete Organizer.Add, Complete, and Remove using the supplied fields/properties. Enforce trimmed unique titles, 1–80 code units, no internal CR/newline/tab, and at most twenty tasks. Return false on rejection; Complete and Remove use one-based numbers.",
           "", "", 'var b=new Organizer();Expect(b.Add("  Read  "));Expect(b.Entries.First().Title=="Read");Expect(!b.Add("Read"));Expect(!b.Add("a\\nb"));Expect(!b.Add(new string(\'x\',81)));Expect(!b.Complete(0));Expect(b.Complete(1)&&b.Entries.First().Done);Expect(b.Remove(1)&&b.Count==0);for(int i=0;i<20;i++)Expect(b.Add("Task "+i));Expect(!b.Add("Overflow"));',
           ["Normalize before checking duplicates.", "Check the number before subtracting one.", "Append only after every validation succeeds."],
           "The object owns its rules instead of relying on every UI caller to remember them.", "A read-only enumerable doesn't justify exposing mutable fields on each record.",
           types=model, starter_types=model[:model.index("public bool Add")]+'public bool Add(string text){return false;}public bool Complete(int number){return false;}public bool Remove(int number){return false;}}',
           project="Moon Tasks · 1 / 3"),
        cl("task-commands", "Moon Tasks · clear console actions",
           "Translate text into model operations. ADD takes the rest of the line as a title; DONE and REMOVE take a complete integer; LIST formats a stable snapshot in insertion order.\n\nThe command helper returns text, letting tests inspect it without redirecting the console. int.TryParse rejects junk and overflow before a selection reaches the model. LINQ helps display rows but shouldn't introduce hidden mutations.",
           [ce('Console.WriteLine(string.Join(",",new[]{"Read","Build"}.Select((t,i)=>(i+1)+". "+t)));', "1. Read,2. Build\n", "Indexed Select supplies display numbers."),
            ce('int n;Console.WriteLine(int.TryParse("1junk",out n));', "False\n", "A complete number is required.")],
           "Implement Command(Organizer book,string line): ADD title, DONE n, REMOVE n, and LIST. Success messages are Added., Marked complete., Removed.; invalid add returns Could not add task.; invalid selection returns Invalid task number. LIST uses 1. [ ] TITLE or [x]; empty returns Your list is quiet. Otherwise Unknown command.",
           'public static string Command(Organizer book,string line){return "Unknown command.";}', command,
           'var b=new Organizer();Expect(Program.Command(b,"ADD Read")=="Added.");Expect(Program.Command(b,"DONE 0")=="Invalid task number.");Expect(Program.Command(b,"DONE 1junk")=="Invalid task number.");Expect(Program.Command(b,"DONE 1")=="Marked complete.");Expect(Program.Command(b,"LIST")=="1. [x] Read");Expect(Program.Command(b,"REMOVE 1")=="Removed.");Expect(Program.Command(b,"LIST")=="Your list is quiet.");',
           ["Use ordinal StartsWith for command prefixes.", "Parse the full selection suffix before calling the model.", "Join formatted lines with newline, not an extra final blank line."],
           "Text mistakes produce messages without corrupting the model.", "Don't use Contains to recognize commands: a title could contain the same word.",
           types=model, project="Moon Tasks · 2 / 3"),
        lesson("moon-tasks", "Moon Tasks · remember your work",
               "The complete app adds SAVE, LOAD, and QUIT. Its versioned UTF-8 file records a count and status-tab-title rows. Load validates every row into a staged Organizer and replaces the live model only on success.\n\nSave writes a distinct temporary neighbor and then replaces an existing target or moves a new file into place. Exceptions become false at this boundary, and failure doesn't delete the old save. This teaching format assumes one writer per path and isn't a backup guarantee.\n\nExport and create a local .NET console project, replacing its Program.cs with your source. dotnet run optionally accepts a save path after --. It uses only the framework, no NuGet packages. The supplied interface remains fully functional when you finish the persistence helpers.",
               [ce('Console.WriteLine("0\\tRead tonight");', "0\tRead tonight\n", "A restricted single-line title fits the simple record format."),
                ce('using(var input=new StringReader("MOON_TASKS_V1\\n1\\n0\\tRead"))Console.WriteLine(input.ReadLine());', "MOON_TASKS_V1\n", "A version header makes future changes detectable.")],
               "Finish Save(Organizer,string) and Load(string,out Organizer). Save the MOON_TASKS_V1 header, count, then status-tab-title lines through a temporary neighbor before replacing/moving the target. Load checks exact count <=20, valid flags and model rules, returning false/null on failure. Preserve the supplied complete CLI; failed LOAD must leave it unchanged.",
               cs('public static bool Save(Organizer book,string path){return false;}\npublic static bool Load(string path,out Organizer result){result=null;return false;}\n'+command,cli,model),
               cs(persistence+"\n"+command,cli,model),
               [dict(assertions='var b=new Organizer();Expect(b.Add("Read tonight"));b.Complete(1);Expect(Program.Save(b,"tasks.txt"));Organizer restored;Expect(Program.Load("tasks.txt",out restored)&&restored.Count==1&&restored.Entries.First().Done);Expect(b.Add("Build"));Expect(Program.Save(b,"tasks.txt"));Expect(Program.Load("tasks.txt",out restored)&&restored.Count==2);File.WriteAllText("bad.txt","MOON_TASKS_V1\\n2\\n0\\tRead\\n");Expect(!Program.Load("bad.txt",out restored)&&restored==null);Expect(!Program.Save(b,"missing-folder/tasks.txt"));',stdout=""),
                dict(stdin="ADD Read tonight\nDONE 1\nSAVE\nADD Build\nLOAD\nLIST\nQUIT\n",stdout="Moon Tasks ready.\nAdded.\nMarked complete.\nSaved.\nAdded.\nLoaded.\n1. [x] Read tonight\nGood night.\n")],
               ["Use a staged Organizer and its Add method to validate file records.", "Write the temporary file completely before replacement; catch expected I/O failures.", "Require exact header/count/flags and only publish the staged model after every row passes."],
               "The complete CLI combines OOP, LINQ, checked parsing, and recoverable persistence without an external library.", "Don't replace the live model on a failed or partial load. Don't delete the old target to force an overwrite.",
               project="Moon Tasks · 3 / 3")
    ]
    write("csharp","C#","C#",4,"Typed ideas, useful objects, thoughtful applications.",
          "Build Moon Tasks, a persistent console organizer using OOP and LINQ. Explore an optional Windows-only WinForms window.",
          [level("fundamentals","A first .NET program","Output, types, arithmetic, and checked input.",fundamentals),
           level("logic","Choices and repetition","Branches, loops, menus, and an evening planner.",logic),
           level("collections","Text and useful collections","Strings, lists, dictionaries, and LINQ.",collections),
           level("functions","Reusable helpers","Methods, out parameters, namespaces, and recoverable errors.",functions),
           level("objects","Objects with clear contracts","Encapsulation, properties, interfaces, and callbacks.",objects),
           level("projects","Build Moon Tasks","An optional GUI horizon, then a verified model, commands, and persistent CLI.",projects)],
          [dict(lesson="for-loops",generator="range_sum"),dict(lesson="study-planner",generator="study_planner")])


def ht(tag, count=1):
    return dict(type="html", check="tag", tag=tag, count=count, description=f"at least {count} {tag} element(s)")


def ha(tag, attribute, value=None):
    rule = dict(type="html", check="attribute", tag=tag, attribute=attribute,
                description=f"{tag} with {attribute}" + (f"={value}" if value is not None else ""))
    if value is not None:
        rule["value"] = value
    return rule


def hx(tag, contains):
    return dict(type="html", check="text", tag=tag, contains=contains, description=f"{tag} containing {contains}")


def hn(tag, child):
    return dict(type="html", check="nested", tag=tag, child=child, description=f"{child} inside {tag}")


def hc(check):
    return dict(type="html", check=check, description={
        "labels":"a label for every data-entry control", "heading_order":"headings beginning at h1 without upward level skips",
        "links":"nonempty links with valid same-page targets", "unique_ids":"unique, nonempty IDs"}[check])


def rx(pattern, description):
    return dict(type="regex", pattern=pattern, description=description)


def wl(id, title, theory, samples, task, starter, solution, rules, hints, why, mistakes, project="", **extra):
    return lesson(id, title, theory, [example(code, "", note) for code, note in samples],
                  task, starter, solution, [dict(stdout="")], hints, why, mistakes, rules, project, **extra)


def document(title, body, head=""):
    return f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{title}</title>\n{head}\n</head>\n<body>\n{body}\n</body>\n</html>\n'


SITE_CSS = '''*{box-sizing:border-box}body{margin:0;background:#19171c;color:#f5eef3;font:1rem/1.6 system-ui,sans-serif}
a{color:#ffb4cc}a:hover{text-decoration-thickness:.18em}a:focus-visible,button:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid #ffb4cc;outline-offset:4px}
.skip{position:absolute;left:1rem;top:-5rem}.skip:focus{top:1rem;background:#19171c;padding:.6rem}
header,main,footer{max-width:65rem;margin:auto;padding:1.5rem}nav{display:flex;flex-wrap:wrap;gap:1rem}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:1rem}
article{background:#29252e;border:1px solid #65515e;border-radius:1rem;padding:1.2rem}
img{max-width:100%;height:auto}label{display:block;margin-top:1rem}input,textarea,button{font:inherit;max-width:100%;padding:.6rem}
input,textarea{display:block;width:100%;max-width:38rem;background:#29252e;color:#f5eef3;border:1px solid #65515e;border-radius:.5rem}
button{display:block;margin-top:1rem;background:#ffb4cc;color:#19171c;border:0;border-radius:.5rem}footer{color:#d0beca}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
'''
MOON_SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="160" viewBox="0 0 240 160"><rect width="240" height="160" fill="#19171c"/><circle cx="120" cy="80" r="52" fill="#ffb4cc"/><circle cx="143" cy="62" r="48" fill="#19171c"/></svg>'
NAV = '<a class="skip" href="#content">Skip to content</a>\n<header><p>Moon Studio</p><nav aria-label="Main"><a href="index.html">Home</a><a href="about.html">About</a><a href="contact.html">Contact</a></nav></header>'
FOOT = '<footer><p>Made with care. Works offline.</p></footer>'
ABOUT = document("About · Moon Studio", NAV+'<main id="content"><h1>About Moon Studio</h1><p>A quiet place for thoughtful local projects.</p><section><h2>Our approach</h2><ul><li>Small steps</li><li>Accessible pages</li><li>Offline first</li></ul></section></main>'+FOOT, '<link rel="stylesheet" href="styles.css">')
CONTACT = document("Contact · Moon Studio", NAV+'''<main id="content"><h1>Contact Moon Studio</h1><p id="demo-note">Offline demonstration: this form does not send or store a message.</p>
<form aria-describedby="demo-note"><label for="name">Name</label><input id="name" name="name" autocomplete="name" required>
<label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" required>
<label for="message">Message</label><textarea id="message" name="message" rows="5" required></textarea>
<button type="button">Demo only · nothing is sent</button></form></main>'''+FOOT, '<link rel="stylesheet" href="styles.css">')
HOME = document("Home · Moon Studio", NAV+'''<main id="content"><h1>Small projects, bright ideas</h1><p>Welcome to Moon Studio, a portfolio that works offline.</p>
<figure><img src="assets/moon.svg" alt="Rose crescent moon against a charcoal sky" width="240" height="160"><figcaption>A small beginning.</figcaption></figure>
<section aria-labelledby="projects"><h2 id="projects">Projects</h2><div class="cards"><article><h3>Moon Notes</h3><p>A quiet writing space.</p></article><article><h3>Night Planner</h3><p>One small step at a time.</p></article></div></section>
<p><a href="about.html">Meet the studio</a></p></main>'''+FOOT, '<link rel="stylesheet" href="styles.css">')


def html():
    basics = [
        wl("document", "Give a page its document structure",
           "HTML describes meaning and structure, not a series of drawing commands. A browser reads elements and attributes to build a document tree. Most elements have opening and closing tags; void elements such as meta and img don't contain children.\n\n<!doctype html> selects standards mode. html carries the document language, head contains metadata, and body holds visible content. A title names the browser tab; it is different from the visible h1. Codercraft parses structure locally and never runs scripts or fetches assets. Export .html to view it in your own browser.",
           [(document("Hello", "<h1>Hello, moon!</h1>"), "The title labels the tab; h1 labels the page."),
            ('<p>A small <strong>important</strong> beginning.</p>', "Nesting describes which words have strong importance.")],
           "Create a full HTML document with doctype, html lang=en, head containing title Moon Notes and meta charset=utf-8, and body containing h1 Hello, moon!.",
           '<!doctype html>\n<html lang="en">\n<head><!-- Add metadata. --></head>\n<body><!-- Add the heading. --></body>\n</html>',
           document("Moon Notes","<h1>Hello, moon!</h1>"),
           [rx(r"(?i)<!doctype\s+html\s*>","the HTML doctype"),ha("html","lang","en"),hn("head","title"),hx("title","Moon Notes"),ha("meta","charset","utf-8"),hn("body","h1"),hx("h1","Hello, moon!")],
           ["Keep visible content inside body.", "Put title and charset inside head.", "Use h1 for the visible greeting, not another title element."],
           "Your page has a clear document skeleton and language metadata.", "Don't place visible page content inside head."),
        wl("headings", "Headings describe an outline",
           "Use h1 for the main subject, h2 for its sections, and h3 for subsections. Choose by hierarchy rather than by font size; CSS can adjust appearance later. Paragraphs use p and remain separate structural blocks.\n\nA sensible outline helps readers, keyboard users, and assistive technology navigate. This course begins each page at h1 and doesn't skip upward levels. A page may later return from h3 to h2 for a new section.",
           [('<h1>Moon Notes</h1><h2>Tonight</h2><p>Read one chapter.</p>',"A heading introduces related paragraph content."),
            ('<h1>Studio</h1><h2>Projects</h2><h3>Planner</h3><h2>Contact</h2>',"Returning to h2 starts another peer section.")],
           "Write h1 Moon Notes, h2 Tonight, a paragraph about reading, and h3 One small step. Keep that heading order.",
           '<!-- Add a meaningful page outline. -->',
           '<h1>Moon Notes</h1><h2>Tonight</h2><p>Read one chapter.</p><h3>One small step</h3>',
           [hx("h1","Moon Notes"),hx("h2","Tonight"),hx("p","read"),hx("h3","One small step"),hc("heading_order")],
           ["Start with one h1.", "Tonight is a section, so use h2.", "A subsection below it uses h3."],
           "The page outline expresses relationships independently of styling.", "Don't use headings merely to make text larger."),
        wl("text", "Emphasis has meaning",
           "strong indicates importance; em indicates stress emphasis. They aren't simply instructions for bold and italic decoration. Use CSS for appearance without meaning.\n\nA paragraph can include inline phrasing elements. Don't nest block paragraphs inside each other. br creates a meaningful line break, useful for an address or poem, not a substitute for paragraph spacing.",
           [('<p><strong>Save first.</strong> Then try the change.</p>',"The warning has semantic importance."),
            ('<p>I <em>really</em> mean one small step.</p>',"Stress changes the sentence's emphasis.")],
           "Write a paragraph containing strong Save first. and em small steps. Include both inside the paragraph.",
           '<p><!-- Add the emphasized advice. --></p>',
           '<p><strong>Save first.</strong> Learn through <em>small steps</em>.</p>',
           [hn("p","strong"),hn("p","em"),hx("strong","Save first."),hx("em","small steps")],
           ["Keep both inline elements inside p.", "Use strong for importance.", "Use em around the requested stressed phrase."],
           "The markup communicates why words matter, not just how they might look.", "Don't replace all meaningful paragraphs with repeated br elements."),
        wl("entities", "Text that looks like markup",
           "Certain characters need escaping in HTML text: &lt; represents <, &gt; represents >, and &amp; represents &. A code element identifies a short code fragment; pre preserves formatting for a larger block.\n\nHTML comments use <!-- ... --> and aren't displayed as ordinary page text. They are still visible in source, so never put secrets in them. Whitespace normally collapses in paragraphs, unlike text inside pre.",
           [('<p>Tea &amp; books</p>',"The browser shows a literal ampersand."),
            ('<pre><code>&lt;h1&gt;Hello&lt;/h1&gt;</code></pre>',"Escaped tags appear as code, not actual headings.")],
           "Create a pre containing code that displays the literal text <h1>Moon</h1>. Add a paragraph displaying Tea & books using an escaped ampersand.",
           '<pre><code><!-- Put escaped sample markup here. --></code></pre>',
           '<pre><code>&lt;h1&gt;Moon&lt;/h1&gt;</code></pre><p>Tea &amp; books</p>',
           [hn("pre","code"),hx("code","<h1>Moon</h1>"),hx("p","Tea & books"),rx(r"&amp;","an escaped ampersand")],
           ["Escape angle brackets inside code.", "Use &lt; and &gt; rather than real h1 tags.", "Use &amp; in the paragraph."],
           "The document displays sample syntax rather than accidentally interpreting it.", "Comments don't protect confidential information.")
    ]
    navigation = [
        wl("links", "Links need a destination and a purpose",
           "a creates a hyperlink when it has href. Link text should describe the destination, not merely say click here. A relative path such as about.html points to a neighboring file; #notes points to an element with id=notes on the same page.\n\nIDs must be unique within a document. Broken fragment targets make keyboard navigation frustrating. Avoid an empty # placeholder in a finished page.",
           [('<a href="about.html">About the studio</a>',"A relative link works within an exported local site."),
            ('<a href="#notes">Read the notes</a><section id="notes"><h2>Notes</h2></section>',"The fragment has a real matching target.")],
           "Add a link to about.html reading About the studio, plus a link to #notes reading Read the notes and a section id=notes containing h2 Notes.",
           '<!-- Add two links and their section target. -->',
           '<a href="about.html">About the studio</a><a href="#notes">Read the notes</a><section id="notes"><h2>Notes</h2></section>',
           [ha("a","href","about.html"),hx("a","About the studio"),ha("a","href","#notes"),ha("section","id","notes"),hn("section","h2"),hc("links"),hc("unique_ids")],
           ["A link needs href.", "The fragment omits the # in the target's id.", "Give the section a heading."],
           "Both local navigation and same-page navigation have meaningful targets.", "An href of # alone isn't a useful finished destination."),
        wl("lists", "Choose whether order matters",
           "ul is an unordered collection and ol is an ordered sequence. Both contain li items. Choose according to meaning: steps depend on order; a collection of features may not.\n\ndl represents name/value or term/description groups using dt and dd. A nested list belongs inside the parent li rather than as an unrelated sibling. Use CSS later to change markers without losing list semantics.",
           [('<ul><li>Offline</li><li>Accessible</li></ul>',"Feature order isn't essential."),
            ('<ol><li>Read</li><li>Build</li><li>Review</li></ol>',"The sequence has an intentional order.")],
           "Create an ordered list with Read, Build, Review, and an unordered list with Offline and Accessible.",
           '<!-- Add both kinds of list. -->',
           '<ol><li>Read</li><li>Build</li><li>Review</li></ol><ul><li>Offline</li><li>Accessible</li></ul>',
           [hn("ol","li"),hn("ul","li"),ht("li",5),hx("ol","Read"),hx("ol","Review"),hx("ul","Offline")],
           ["Each entry belongs inside li.", "Use ol for the learning sequence.", "Use ul for the two features."],
           "The structure tells readers whether the order is meaningful.", "Don't put bare text directly into a list instead of li elements."),
        wl("images", "Images need a text alternative",
           "img embeds an image through src. alt describes its purpose when the image can't be seen. A purely decorative image can have alt=\"\", but a meaningful image needs useful text.\n\nwidth and height reserve layout space. Relative paths work offline if the asset is exported alongside the page. figure and figcaption associate a caption with media. Don't copy an image from the web without considering its license.",
           [('<img src="moon.svg" alt="Rose crescent moon" width="240" height="160">',"Alternative text describes the meaningful subject."),
            ('<figure><img src="moon.svg" alt="Crescent illustration"><figcaption>A quiet evening.</figcaption></figure>',"The caption is visible content, not a replacement for appropriate alt text.")],
           "Add figure containing img src=assets/moon.svg, alt=Rose crescent moon, width=240, height=160, followed by figcaption A quiet evening.",
           '<figure><!-- Add the local image and caption. --></figure>',
           '<figure><img src="assets/moon.svg" alt="Rose crescent moon" width="240" height="160"><figcaption>A quiet evening.</figcaption></figure>',
           [hn("figure","img"),ha("img","src","assets/moon.svg"),ha("img","alt","Rose crescent moon"),ha("img","width","240"),ha("img","height","160"),hx("figcaption","A quiet evening.")],
           ["img is void: no closing img is needed.", "Place both the image and caption in figure.", "Use the supplied relative path and meaningful alt."],
           "The image's purpose remains available without seeing it.", "Don't use a file name as the only description of a meaningful image."),
        wl("paths", "A tiny site, not a pile of broken links",
           "A relative path resolves from the current document's location. about.html is a sibling, assets/moon.svg enters a child folder, and ../index.html goes to a parent. Case-sensitive filesystems distinguish About.html from about.html.\n\nRoot-relative /paths aren't portable when opening a site directly with file URLs. Use consistent relative names for this offline portfolio. nav groups a major navigation set; aria-label distinguishes multiple navigation landmarks.",
           [('<nav aria-label="Main"><a href="index.html">Home</a><a href="about.html">About</a></nav>',"A named navigation region groups local links."),
            ('<link rel="stylesheet" href="styles.css">',"The stylesheet is another local companion file.")],
           "Create nav aria-label=Main with links to index.html, about.html, and contact.html using Home, About, Contact as text.",
           '<nav aria-label="Main"><!-- Add three sibling-page links. --></nav>',
           '<nav aria-label="Main"><a href="index.html">Home</a><a href="about.html">About</a><a href="contact.html">Contact</a></nav>',
           [ha("nav","aria-label","Main"),hn("nav","a"),ht("a",3),ha("a","href","index.html"),ha("a","href","about.html"),ha("a","href","contact.html"),hx("a","Contact"),hc("links")],
           ["All three files are siblings.", "Keep their lowercase names consistent.", "Put the anchors inside the nav region."],
           "The same navigation can be shared across every exported page.", "An absolute path from your computer won't work on another learner's machine.")
    ]
    semantics = [
        wl("landmarks", "A page readers can navigate",
           "header introduces a page or section, nav identifies major navigation, main holds the dominant content, and footer provides related closing information. A page normally has one main landmark.\n\nsection groups a thematic region, ideally with a heading. div is a neutral grouping element for cases with no stronger meaning. Don't add redundant ARIA roles to native elements without a reason.",
           [('<header><p>Moon Studio</p></header><main><h1>Welcome</h1></main><footer><p>Made locally.</p></footer>',"Native landmarks express the page's overall regions."),
            ('<section><h2>Projects</h2><p>Small, useful tools.</p></section>',"A section has a clear subject.")],
           "Write header with Moon Studio, main with h1 Welcome and section containing h2 Projects, then footer with Made locally.",
           '<!-- Add native page landmarks. -->',
           '<header><p>Moon Studio</p></header><main><h1>Welcome</h1><section><h2>Projects</h2></section></main><footer><p>Made locally.</p></footer>',
           [hx("header","Moon Studio"),hn("main","h1"),hx("h1","Welcome"),hn("main","section"),hn("section","h2"),hx("h2","Projects"),hx("footer","Made locally."),hc("heading_order")],
           ["Use one main for the primary content.", "Give the project section a heading.", "Keep closing information in footer."],
           "Readers get useful landmark and heading navigation before any CSS exists.", "A div soup loses meaning that native elements already provide."),
        wl("articles", "Content that stands on its own",
           "article suits a self-contained item such as a project card or blog post. section is a thematic group; aside provides tangentially related information. The choice depends on meaning, not appearance.\n\ntime can include a machine-readable datetime while displaying friendly text. A card's heading belongs in the surrounding page hierarchy: project cards under h2 use h3.",
           [('<section><h2>Projects</h2><article><h3>Moon Notes</h3><p>A local notebook.</p></article></section>',"An independently meaningful card lives within a project section."),
            ('<p>Published <time datetime="2026-12-17">17 December 2026</time></p>',"The machine-readable date and visible phrase serve different readers.")],
           "Create h1 Studio, then section with h2 Projects and two articles headed h3 Moon Notes and h3 Night Planner. Each article needs a paragraph.",
           '<h1>Studio</h1>\n<!-- Add the project section and two articles. -->',
           '<h1>Studio</h1><section><h2>Projects</h2><article><h3>Moon Notes</h3><p>A local notebook.</p></article><article><h3>Night Planner</h3><p>A calm evening plan.</p></article></section>',
           [ht("article",2),ht("p",2),hn("section","article"),hx("h3","Moon Notes"),hx("h3","Night Planner"),hc("heading_order")],
           ["Projects is a section below the page's h1.", "Each card gets its own article.", "Use h3 beneath h2."],
           "The cards remain understandable when read independently.", "Don't use article merely as a generic styling hook."),
        wl("tables", "Tabular relationships, not page layout",
           "table represents data arranged in rows and columns. caption names the table, tr groups a row, th labels headers, and td contains data. scope=\"col\" or scope=\"row\" clarifies which cells a simple header describes.\n\nUse thead and tbody to group heading and data rows. Tables aren't a layout tool for unrelated page content. Complex tables need more deliberate accessibility design than this small introductory example.",
           [('<table><caption>Sessions</caption><thead><tr><th scope="col">Day</th><th scope="col">Minutes</th></tr></thead><tbody><tr><td>Monday</td><td>10</td></tr></tbody></table>',"A caption and scoped headers describe the data."),
            ('<table><caption>Totals</caption><tbody><tr><th scope="row">Read</th><td>3</td></tr></tbody></table>',"A row header labels its adjacent value.")],
           "Build a Sessions table with caption, thead containing two th scope=col labels Day and Minutes, and tbody with a Monday / 10 data row.",
           '<table><!-- Add caption, headers, and data. --></table>',
           '<table><caption>Sessions</caption><thead><tr><th scope="col">Day</th><th scope="col">Minutes</th></tr></thead><tbody><tr><td>Monday</td><td>10</td></tr></tbody></table>',
           [hx("caption","Sessions"),hn("thead","th"),ht("th",2),ha("th","scope","col"),hn("tbody","td"),ht("td",2),hx("td","Monday"),hx("th","Minutes")],
           ["Use caption inside table.", "Headers use th rather than td.", "Put the data row inside tbody."],
           "Header and data relationships remain explicit without visual styling.", "Never use tables just to position page columns."),
        wl("details", "Native disclosure without a script",
           "details creates a disclosure widget; its first summary is the visible control. A browser handles its keyboard and pointer behavior without JavaScript. The open attribute makes it expanded initially.\n\nUse it for optional supplementary information, not to hide essential instructions. Native behavior is more robust than inventing a clickable div with incomplete keyboard handling.",
           [('<details><summary>Save format</summary><p>Plain UTF-8 text.</p></details>',"The summary is the native disclosure control."),
            ('<details open><summary>Offline use</summary><p>All files are local.</p></details>',"The boolean open attribute supplies the initial expanded state.")],
           "Create details open with summary Offline use and paragraph All files are local.",
           '<!-- Add a native expanded disclosure. -->',
           '<details open><summary>Offline use</summary><p>All files are local.</p></details>',
           [ha("details","open"),hn("details","summary"),hx("summary","Offline use"),hx("p","All files are local.")],
           ["Boolean attributes only need to be present.", "Put summary first inside details.", "The paragraph is the supplementary content."],
           "The browser supplies a keyboard-operable disclosure without an external dependency.", "A generic clickable div isn't automatically an accessible disclosure.")
    ]
    forms = [
        wl("labels", "Every input deserves a name",
           "A label associates visible text with a form control. Its for must exactly match the input's unique id, or it can wrap the control. name identifies submitted data; id identifies a document element. They serve different purposes.\n\nPlaceholder text isn't a persistent label. A meaningful type such as email supplies appropriate browser behavior. This course's forms are offline demonstrations and don't send or store personal data.",
           [('<label for="email">Email</label><input id="email" name="email" type="email">',"The association remains visible while typing."),
            ('<label>Name <input name="name" autocomplete="name"></label>',"Wrapping is another valid label association.")],
           "Create a form with labeled input id=name name=name autocomplete=name and labeled input id=email name=email type=email. Every data-entry control must have a label.",
           '<form><!-- Add both labeled controls. --></form>',
           '<form><label for="name">Name</label><input id="name" name="name" autocomplete="name"><label for="email">Email</label><input id="email" name="email" type="email"></form>',
           [ht("input",2),ha("input","id","name"),ha("input","name","name"),ha("input","autocomplete","name"),ha("input","id","email"),ha("input","type","email"),hc("labels"),hc("unique_ids")],
           ["Use distinct IDs.", "Each label's for matches a control ID.", "Don't replace the label with placeholder."],
           "The fields have persistent, programmatically associated names.", "id alone doesn't name submitted form data."),
        wl("input-types", "Let native constraints help",
           "required marks a mandatory control. type=email checks a basic email shape; min, max, and step guide numeric input. autocomplete can help users fill familiar personal fields.\n\nClient-side validation improves usability but isn't a security boundary or proof of deliverability. Real services must validate on the server too. Don't collect data in an offline teaching demo while implying it was submitted.",
           [('<label for="email">Email</label><input id="email" type="email" required autocomplete="email">',"Native attributes provide useful input behavior."),
            ('<label for="minutes">Minutes</label><input id="minutes" type="number" min="0" max="60" step="5">',"Numeric constraints express the intended range.")],
           "Create labeled input id=minutes name=minutes type=number min=0 max=60 step=5 required. Keep its label visible.",
           '<!-- Add a constrained, labeled numeric input. -->',
           '<label for="minutes">Minutes</label><input id="minutes" name="minutes" type="number" min="0" max="60" step="5" required>',
           [ha("input","id","minutes"),ha("input","type","number"),ha("input","min","0"),ha("input","max","60"),ha("input","step","5"),ha("input","required"),hc("labels")],
           ["Use type=number.", "Set the three numeric constraints explicitly.", "required is boolean: its presence enables it."],
           "The input communicates its allowed range without custom scripts.", "Browser validation isn't a substitute for server-side validation in a real app."),
        wl("choices", "Group related choices",
           "select offers choices through option children. textarea holds multiline text. fieldset groups related controls, and legend names that group.\n\nA group label doesn't replace individual labels. For radio buttons, a shared name forms the group while distinct IDs associate their labels. Choose a control based on the interaction, not merely how it looks.",
           [('<label for="topic">Topic</label><select id="topic" name="topic"><option value="study">Study</option><option value="project">Project</option></select>',"Option values are stable data; text is the visible label."),
            ('<fieldset><legend>Your note</legend><label for="message">Message</label><textarea id="message" name="message" rows="4"></textarea></fieldset>',"The fieldset describes the group and the label identifies the control.")],
           "Create fieldset with legend Your note, a labeled select id=topic name=topic containing Study and Project options, and a labeled textarea id=message name=message rows=4.",
           '<fieldset><legend>Your note</legend><!-- Add both labeled controls. --></fieldset>',
           '<fieldset><legend>Your note</legend><label for="topic">Topic</label><select id="topic" name="topic"><option value="study">Study</option><option value="project">Project</option></select><label for="message">Message</label><textarea id="message" name="message" rows="4"></textarea></fieldset>',
           [hx("legend","Your note"),hn("fieldset","select"),ht("option",2),hx("option","Study"),hx("option","Project"),ha("textarea","rows","4"),hc("labels"),hc("unique_ids")],
           ["Put both controls inside fieldset.", "Each still needs its own label.", "Options belong inside select."],
           "The controls have both group context and individual accessible names.", "A legend doesn't label every control by itself."),
        wl("form-demo", "Be honest about an offline form",
           "A button's type matters: submit triggers form submission, reset clears controls, and button performs no default submission. A button without type inside a form normally submits.\n\nOur offline demo uses type=button and explicitly states that no message is sent or saved. aria-describedby links a control group to helpful explanatory text. A real submission service is outside this HTML-only course.",
           [('<button type="button">Demo only</button>',"This button doesn't accidentally navigate or submit."),
            ('<p id="note">No data is sent.</p><form aria-describedby="note"><label for="name">Name</label><input id="name"></form>',"The helper text is programmatically related to the form.")],
           "Create p id=demo-note saying No data is sent or saved. Add form aria-describedby=demo-note containing a labeled name input and button type=button reading Demo only.",
           '<!-- Explain the demo and add the form. -->',
           '<p id="demo-note">No data is sent or saved.</p><form aria-describedby="demo-note"><label for="name">Name</label><input id="name" name="name"><button type="button">Demo only</button></form>',
           [ha("p","id","demo-note"),hx("p","No data is sent or saved."),ha("form","aria-describedby","demo-note"),hn("form","button"),ha("button","type","button"),hx("button","Demo only"),hc("labels"),hc("unique_ids")],
           ["Keep the disclosure visible.", "Point aria-describedby at its ID.", "Use type=button to avoid default submission."],
           "The interface makes its limitations explicit instead of falsely confirming a message.", "Don't claim that HTML alone delivered or persisted a form submission.")
    ]
    quality = [
        wl("metadata", "A portable, readable document",
           "charset=utf-8 declares text encoding. A viewport meta tag lets mobile browsers use the device width rather than a legacy wide desktop viewport. lang helps speech tools and translation.\n\nA descriptive title distinguishes browser tabs. Link an external local stylesheet through rel=stylesheet. Metadata doesn't replace accessible content structure, but it gives the browser useful context before rendering.",
           [(document("About · Moon Studio","<h1>About</h1>",'<link rel="stylesheet" href="styles.css">'),"The local CSS stays separate from semantic HTML."),
            ('<meta name="description" content="A quiet offline portfolio.">',"A concise description summarizes the page.")],
           "Create a complete About · Moon Studio document with lang=en, utf-8, viewport content=width=device-width, initial-scale=1, local styles.css, and h1 About.",
           '<!doctype html>\n<html lang="en"><head><!-- Add metadata. --></head><body><h1>About</h1></body></html>',
           document("About · Moon Studio","<h1>About</h1>",'<link rel="stylesheet" href="styles.css">'),
           [ha("html","lang","en"),ha("meta","charset","utf-8"),ha("meta","name","viewport"),ha("meta","content","width=device-width, initial-scale=1"),ha("link","rel","stylesheet"),ha("link","href","styles.css"),hx("title","About · Moon Studio")],
           ["Keep metadata in head.", "Use the exact viewport content.", "Link the neighboring stylesheet with rel=stylesheet."],
           "Your document travels with its local styles and declares encoding, language, and viewport.", "A viewport tag doesn't itself create a responsive layout; CSS must still cooperate."),
        wl("skip-link", "Offer a keyboard shortcut to content",
           "A skip link near the start of the body lets keyboard users bypass repeated navigation. It targets a real main ID and must become visible when focused; the CSS course supplies that styling.\n\nUse native links and buttons so browser keyboard behavior works. Avoid positive tabindex values that impose a confusing custom order. Check headings, labels, focus visibility, and link destinations manually in a browser too: local structural rules aren't a full accessibility audit.",
           [('<a href="#content">Skip to content</a><nav><a href="index.html">Home</a></nav><main id="content"><h1>Welcome</h1></main>',"The first link targets the main region."),
            ('<button type="button">Show details</button>',"A native button has semantics that a clickable span lacks.")],
           "Write a Skip to content link href=#content before nav containing Home, then main id=content with h1 Welcome. Ensure all fragments resolve and IDs are unique.",
           '<!-- Put the skip link before navigation. -->',
           '<a href="#content">Skip to content</a><nav><a href="index.html">Home</a></nav><main id="content"><h1>Welcome</h1></main>',
           [ha("a","href","#content"),hx("a","Skip to content"),hn("nav","a"),ha("main","id","content"),hx("h1","Welcome"),hc("links"),hc("unique_ids"),rx(r'(?s)href=["\']#content["\'].*<nav',"skip link before navigation")],
           ["Make the skip link the first interactive element.", "The target is main's id.", "Use a real href rather than a scripted click."],
           "Repeated navigation can be bypassed with native keyboard behavior.", "Never remove focus outlines without supplying an equally visible replacement."),
        wl("media", "Media needs an alternative too",
           "video can provide native controls, a poster image, and source alternatives. Captions are supplied with track, usually in WebVTT format. Audio needs a transcript, and essential visual information may need description.\n\nAvoid autoplay and surprise sound. Referencing media in HTML doesn't make it exist: export the local assets and caption files yourself. Codercraft doesn't play media or contact a remote server; its checks only inspect structure.",
           [('<video controls width="320"><source src="tour.mp4" type="video/mp4"><track kind="captions" src="captions.vtt" srclang="en" label="English"><p>Read the transcript instead.</p></video>',"Local media includes controls and a caption track."),
            ('<audio controls><source src="intro.ogg" type="audio/ogg"><p>Audio unavailable.</p></audio><p>Transcript: Welcome to the studio.</p>',"A visible transcript communicates the audio's words.")],
           "Create video controls with source src=tour.mp4 type=video/mp4, track kind=captions src=captions.vtt srclang=en label=English, and a paragraph saying Read the transcript. No media file is required for this structural checkpoint.",
           '<video controls><!-- Add source, captions, and fallback text. --></video>',
           '<video controls><source src="tour.mp4" type="video/mp4"><track kind="captions" src="captions.vtt" srclang="en" label="English"><p>Read the transcript.</p></video>',
           [ha("video","controls"),hn("video","source"),ha("source","src","tour.mp4"),ha("source","type","video/mp4"),hn("video","track"),ha("track","kind","captions"),ha("track","src","captions.vtt"),ha("track","srclang","en"),hx("p","Read the transcript.")],
           ["source and track are void elements.", "Captions need a language and local file reference.", "Keep fallback text inside video."],
           "The structure includes native controls and an explicit alternative-media plan.", "Referencing a caption file doesn't prove it exists or that its captions are accurate."),
        wl("audit", "Review more than a passing rule",
           "A local checker can verify expected elements and attributes, but it can't prove a site's usability, contrast, content quality, or every browser behavior. Treat passing tests as evidence, not a certificate.\n\nBefore shipping, open each exported page offline, follow every local link, navigate with Tab and Shift+Tab, zoom to 200%, and inspect a narrow viewport. Confirm image alternatives and label wording make sense. The next level builds a small complete site with no remote assets or JavaScript.",
           [('<h1>Review</h1><ul><li>Keyboard</li><li>Links</li><li>Narrow layout</li></ul>',"An explicit checklist supports repeatable manual review."),
            ('<a href="about.html">About the studio</a>',"Specific link text remains useful out of context.")],
           "Write h1 Launch checklist and an unordered list with Keyboard, Local links, Narrow layout, and Text alternatives. Add an anchor to about.html reading About the studio.",
           '<!-- Create your manual review checklist. -->',
           '<h1>Launch checklist</h1><ul><li>Keyboard</li><li>Local links</li><li>Narrow layout</li><li>Text alternatives</li></ul><a href="about.html">About the studio</a>',
           [hx("h1","Launch checklist"),ht("li",4),hx("ul","Keyboard"),hx("ul","Local links"),hx("ul","Narrow layout"),hx("ul","Text alternatives"),ha("a","href","about.html")],
           ["Make the checks separate li items.", "Include both visual and nonvisual concerns.", "Use a meaningful link destination."],
           "You now have a repeatable manual review plan alongside automated structural checks.", "A passed parser check isn't proof of full HTML conformance or accessibility.")
    ]
    projects = [
        wl("site-plan", "Moon Studio · map the pages",
           "A small site needs a deliberate information structure. Our portfolio has Home, About, and Contact pages, one shared local stylesheet, and a bundled SVG illustration. Every page uses the same navigation and a distinct title/h1.\n\nA sitemap is useful even before styling. Write links with the exact eventual filenames so case-sensitive local navigation works. The final project will export all companion files together.",
           [('<nav aria-label="Main"><a href="index.html">Home</a><a href="about.html">About</a><a href="contact.html">Contact</a></nav>',"Consistent sibling paths simplify navigation."),
            ('<ul><li>index.html — welcome</li><li>about.html — approach</li><li>contact.html — honest demo</li></ul>',"Each page has one clear purpose.")],
           "Build a planning page with h1 Moon Studio sitemap, nav aria-label=Main linking index.html, about.html, contact.html, and a three-item purpose list.",
           '<h1>Moon Studio sitemap</h1>\n<!-- Add navigation and page purposes. -->',
           '<h1>Moon Studio sitemap</h1><nav aria-label="Main"><a href="index.html">Home</a><a href="about.html">About</a><a href="contact.html">Contact</a></nav><ul><li>Welcome</li><li>Our approach</li><li>Offline contact demo</li></ul>',
           [hx("h1","Moon Studio sitemap"),ha("nav","aria-label","Main"),ha("a","href","index.html"),ha("a","href","about.html"),ha("a","href","contact.html"),ht("li",3)],
           ["Keep filenames lowercase.", "Group primary links in nav.", "Give each page a distinct purpose."],
           "A clear site map prevents accidental dead ends as pages are added.", "Don't invent destinations that aren't included in your eventual export.",project="Moon Studio · 1 / 4"),
        wl("studio-home", "Moon Studio · a semantic homepage",
           "Build content before visual polish. The homepage introduces the studio, then groups two independently meaningful project articles beneath a Projects heading. A skip link and shared navigation make the repeated structure manageable.\n\nThe local moon SVG has a meaningful text alternative and reserved dimensions. Export now includes the referenced companions, so you can inspect this checkpoint as a real local website. The next page will refine the About content.",
           [('<section aria-labelledby="projects"><h2 id="projects">Projects</h2><article><h3>Moon Notes</h3><p>A quiet notebook.</p></article></section>',"The section and each card have useful names."),
            ('<a href="#content">Skip to content</a><main id="content"><h1>Welcome</h1></main>',"The repeated header can be bypassed.")],
           "Complete a full Home · Moon Studio page with viewport/charset/lang, local styles.css, shared three-page nav, skip link to main id=content, h1 Small projects, bright ideas, a figure with local assets/moon.svg and nonempty alt, and a Projects section with two articles headed Moon Notes and Night Planner. Include footer Works offline.",
           document("Home · Moon Studio",NAV+'<main id="content"><!-- Build your homepage here. --></main>'+FOOT,'<link rel="stylesheet" href="styles.css">'),
           HOME,
           [ha("html","lang","en"),hx("title","Home · Moon Studio"),ha("meta","name","viewport"),ha("link","href","styles.css"),ha("main","id","content"),hx("h1","Small projects, bright ideas"),ht("article",2),hx("h3","Moon Notes"),hx("h3","Night Planner"),ha("img","src","assets/moon.svg"),ha("img","alt","Rose crescent moon against a charcoal sky"),hx("footer","Works offline"),hc("heading_order"),hc("links"),hc("unique_ids")],
           ["Use the supplied shared page shell.", "Projects is h2; each project card uses h3.", "Make image paths and skip targets match the exported files."],
           "The homepage's semantics work independently of its bundled visual design.", "Don't rely on the image alone to name a project.",project="Moon Studio · 2 / 4",
           export_name="index.html",companion_files={"about.html":ABOUT,"contact.html":CONTACT,"styles.css":SITE_CSS,"assets/moon.svg":MOON_SVG}),
        wl("studio-about", "Moon Studio · a distinct About page",
           "A second page should add information rather than repeat the homepage. Explain the studio's approach with a clear section and a concise list. Preserve the shared navigation, skip target, stylesheet, and footer.\n\nEach browser tab needs a distinct title. Relative links still work because all HTML pages are siblings. This checkpoint exports your current About editor text as about.html and includes the other pages beside it.",
           [('<h1>About Moon Studio</h1><p>A quiet place for thoughtful projects.</p>',"The page has its own purpose and primary heading."),
            ('<section><h2>Our approach</h2><ul><li>Small steps</li><li>Accessible pages</li><li>Offline first</li></ul></section>',"A meaningful section groups the studio's principles.")],
           "Create About · Moon Studio with shared nav to all three pages, main id=content, h1 About Moon Studio, an explanatory paragraph, and h2 Our approach above a list containing Small steps, Accessible pages, Offline first. Keep lang, viewport, local stylesheet, and footer.",
           document("About · Moon Studio",NAV+'<main id="content"><!-- Explain the studio. --></main>'+FOOT,'<link rel="stylesheet" href="styles.css">'),
           ABOUT,
           [hx("title","About · Moon Studio"),ha("html","lang","en"),ha("meta","name","viewport"),ha("link","href","styles.css"),hx("h1","About Moon Studio"),hn("main","p"),hx("h2","Our approach"),ht("li",3),hx("ul","Small steps"),hx("ul","Accessible pages"),hx("ul","Offline first"),ha("a","href","contact.html"),hc("links"),hc("heading_order")],
           ["Keep the shared shell.", "Explain the approach with actual content.", "Match the list's three principles."],
           "The site now has a distinct, navigable second page.", "A different filename with identical content doesn't make a useful new page.",project="Moon Studio · 3 / 4",
           export_name="about.html",companion_files={"index.html":HOME,"contact.html":CONTACT,"styles.css":SITE_CSS,"assets/moon.svg":MOON_SVG}),
        wl("moon-studio", "Moon Studio · export the complete site",
           "Finish the Contact page with labeled fields and an honest offline-demo notice. The button intentionally does not submit. No hidden endpoint, script, or network connection is included.\n\nExport creates a ZIP containing your current contact.html, index.html, about.html, styles.css, and assets/moon.svg. Extract all files into one directory and open index.html in your browser. Follow every link, try the keyboard, zoom, and test a narrow viewport. Pages from earlier checkpoints are supplied reference companions; if you customized them, copy your own exported versions into the final site.\n\nYour result is a complete three-page static portfolio. A production contact service, hosting, and legal/privacy policies would be separate work.",
           [('<p id="demo-note">Offline demo: nothing is sent.</p><form aria-describedby="demo-note"><button type="button">Demo only</button></form>',"The demo's limitation remains visible."),
            ('<label for="message">Message</label><textarea id="message" name="message" rows="5" required></textarea>',"A visible label and native control preserve keyboard usability.")],
           "Finish Contact · Moon Studio with shared three-page navigation, skip link/main id=content, h1 Contact Moon Studio, p id=demo-note explicitly saying this form does not send or store a message, form aria-describedby=demo-note, labeled required name, email(type=email), and message(textarea rows=5) controls, and button type=button saying Demo only. Export the complete offline site.",
           document("Contact · Moon Studio",NAV+'<main id="content"><h1>Contact Moon Studio</h1><!-- Add an honest, labeled demonstration form. --></main>'+FOOT,'<link rel="stylesheet" href="styles.css">'),
           CONTACT,
           [hx("title","Contact · Moon Studio"),ha("html","lang","en"),ha("meta","name","viewport"),ha("link","href","styles.css"),hx("h1","Contact Moon Studio"),ha("main","id","content"),ha("p","id","demo-note"),hx("p","does not send or store a message"),ha("form","aria-describedby","demo-note"),ht("input",2),ha("input","name","name"),ha("input","name","email"),ha("input","type","email"),ha("input","required"),ha("textarea","name","message"),ha("textarea","rows","5"),ha("textarea","required"),ha("button","type","button"),hx("button","Demo only"),ha("a","href","index.html"),ha("a","href","about.html"),ha("a","href","contact.html"),hc("labels"),hc("unique_ids"),hc("links"),hc("heading_order")],
           ["Give every field its own persistent label and name.", "Use the visible notice's ID in aria-describedby.", "Keep the button non-submitting, then export and inspect all local pages."],
           "You built a complete offline multi-page website with navigation, semantic content, accessible form structure, and bundled local assets.", "Never falsely confirm that a static demonstration sent or saved personal data.",project="Moon Studio · 4 / 4",
           export_name="contact.html",companion_files={"index.html":HOME,"about.html":ABOUT,"styles.css":SITE_CSS,"assets/moon.svg":MOON_SVG})
    ]
    write("html","HTML","<>",6,"Meaningful pages, clear navigation, accessible content.",
          "Build Moon Studio, an exportable three-page offline portfolio with local assets and an honest, labeled contact demo.",
          [level("fundamentals","A meaningful document","Structure, headings, text, and escaped code.",basics),
           level("navigation","Connect your content","Links, lists, images, and portable paths.",navigation),
           level("semantics","Structure readers can navigate","Landmarks, articles, tables, and native disclosure.",semantics),
           level("forms","Forms with clear names","Labels, native constraints, choices, and honest demos.",forms),
           level("quality","Review the whole experience","Metadata, keyboard shortcuts, media alternatives, and manual audits.",quality),
           level("projects","Build Moon Studio","Plan, author, and export a complete local multi-page website.",projects)],
          [dict(lesson="headings",generator="html_outline")])


def cp(selector, property, value=None, **extra):
    rule = dict(type="css", selector=selector, property=property,
                description=f"{selector}: {property}" + (f": {value}" if value else ""), **extra)
    if value is not None:
        rule["value"] = value
    return rule


def ca(name, prelude):
    return dict(type="css", check="at_rule", name=name, prelude_contains=prelude,
                description=f"@{name} including {prelude}")


STYLE_PAGE = document("Moon Studio · responsive portfolio",'''<a class="skip" href="#content">Skip to content</a>
<header class="site-header"><a class="brand" href="#content">Moon Studio</a><nav aria-label="Main"><a href="#projects">Projects</a><a href="#about">About</a><a href="#contact">Contact</a></nav></header>
<main id="content"><section class="hero"><div><p class="eyebrow">Offline · thoughtful · accessible</p><h1>Small projects, bright ideas</h1><p>A quiet portfolio built one useful step at a time.</p><a class="button" href="#projects">Explore projects</a></div><img src="assets/moon.svg" alt="Rose crescent moon against a charcoal sky" width="240" height="160"></section>
<section id="projects"><h2>Projects</h2><div class="cards"><article class="card"><h3>Moon Notes</h3><p>A local notebook for a quieter evening.</p><a href="#about">About the approach</a></article><article class="card"><h3>Night Planner</h3><p>One small step, with room for rest.</p><a href="#contact">Contact demo</a></article><article class="card"><h3>Moon Ledger</h3><p>Useful data, clearly presented.</p><a href="#about">Read more</a></article></div></section>
<section id="about"><h2>About</h2><p>We favor small steps, semantic pages, and offline-first projects.</p></section>
<section id="contact"><h2>Contact</h2><p id="demo-note">Offline demonstration: no message is sent or saved.</p><form aria-describedby="demo-note"><label for="name">Name</label><input id="name" name="name" autocomplete="name" required><label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" required><label for="message">Message</label><textarea id="message" name="message" rows="4" required></textarea><button type="button">Demo only · nothing is sent</button></form></section></main>
<footer><p>Moon Studio · built with care · works offline</p></footer>''','<link rel="stylesheet" href="styles.css">')
FINAL_CSS = ''':root{
  --bg:#19171c; --panel:#29252e; --text:#f5eef3; --muted:#d0beca;
  --accent:#ffb4cc; --line:#65515e; --space:1rem;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,sans-serif;line-height:1.6}
img{max-width:100%;height:auto}
a{color:var(--accent);text-underline-offset:.2em}
a:hover{text-decoration-thickness:.18em}
a:focus-visible,button:focus-visible,input:focus-visible,textarea:focus-visible{
  outline:3px solid var(--accent);outline-offset:4px;
}
.skip{position:absolute;top:-5rem;left:1rem;padding:.7rem;background:var(--bg)}
.skip:focus{top:1rem;z-index:10}
.site-header,main,footer{width:min(100%,70rem);margin-inline:auto;padding:clamp(1rem,4vw,2rem)}
.site-header{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:var(--space)}
nav{display:flex;flex-wrap:wrap;gap:var(--space)}
.brand{font-weight:700}
.hero{display:grid;grid-template-columns:1fr;gap:2rem;align-items:center}
h1{font-size:clamp(2rem,6vw,3.8rem);line-height:1.15;max-width:18ch}
p{max-width:65ch}
.eyebrow{color:var(--muted)}
section{margin-block:2rem;scroll-margin-top:1rem}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:var(--space)}
.card{background:var(--panel);border:1px solid var(--line);border-radius:1rem;padding:1.3rem;box-shadow:0 .7rem 2rem #0005;transition:transform 150ms ease}
.card:hover{transform:translateY(-3px)}
.button,button{display:inline-block;background:var(--accent);color:var(--bg);padding:.7rem 1rem;border:0;border-radius:.6rem;font:inherit;font-weight:700}
label{display:block;margin-block-start:1rem}
input,textarea{display:block;width:100%;max-width:38rem;padding:.7rem;border:1px solid var(--line);border-radius:.5rem;background:var(--panel);color:var(--text);font:inherit}
button{margin-block-start:1rem}
footer{color:var(--muted)}
@media(min-width:48rem){.hero{grid-template-columns:2fr 1fr}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.card{transition:none}.card:hover{transform:none}}
@media print{body{background:white;color:black}.site-header,form,.skip{display:none}.card{box-shadow:none;border:1px solid black}a{color:black}footer{color:black}}
'''


def css():
    basics = [
        wl("rules", "A selector and a declaration",
           "CSS styles a structured document. A rule has a selector and a brace-enclosed declaration block; each declaration is a property:value pair. Semicolons separate declarations.\n\nLink a local styles.css from HTML with rel=stylesheet. Codercraft parses CSS locally but doesn't claim to be a full browser renderer. Export your stylesheet and companion page to inspect real layout. Unsupported or misspelled properties can be ignored by browsers, so parser success alone isn't proof of a useful style.",
           [('p { color: #ffb4cc; }',"Every matched paragraph gets the rose text color."),
            ('body { background: #19171c; color: #f5eef3; }',"Background and foreground should be chosen together.")],
           "Style body with background:#19171c and color:#f5eef3; style p with color:#ffb4cc.",
           'body {\n /* Add background and text colors. */\n}\np {\n}\n',
           'body { background: #19171c; color: #f5eef3; }\np { color: #ffb4cc; }',
           [cp("body","background","#19171c"),cp("body","color","#f5eef3"),cp("p","color","#ffb4cc")],
           ["Put declarations inside braces.", "Separate property and value with a colon.", "End each declaration with a semicolon."],
           "The stylesheet separates appearance from document meaning.", "A CSS comment uses /* ... */, not an HTML comment."),
        wl("selectors", "Target the element you mean",
           "A type selector matches an element name, .card matches a class, and #content matches a unique ID. Classes are reusable styling hooks; IDs primarily identify unique document targets.\n\nA descendant selector such as .card p matches paragraphs anywhere inside a card. > requires a direct child. Commas group selectors. Avoid excessively specific chains that become hard to override later.",
           [('.card { padding: 1rem; }',"A reusable class styles every matching card."),
            ('.card p { color: #d0beca; }\nnav > a { font-weight: 700; }',"Descendant and direct-child relationships are different.")],
           "Use .card to set padding:1rem, .card p to set color:#d0beca, and nav > a to set font-weight:700.",
           '/* Add three targeted rules. */',
           '.card { padding: 1rem; }\n.card p { color: #d0beca; }\nnav > a { font-weight: 700; }',
           [cp(".card","padding","1rem"),cp(".card p","color","#d0beca"),cp("nav > a","font-weight","700")],
           ["A class selector begins with a dot.", "A space describes a descendant.", "Use > for the direct child."],
           "Each rule communicates a deliberate structural target.", "A bare card selector targets a tag named card, not class=card."),
        wl("cascade", "Understand why one rule wins",
           "The cascade considers origin, importance, layers, specificity, and source order. Within the simple author styles used here, a class selector is more specific than a type selector, and later equal-specificity declarations win.\n\nSome properties such as color and font-family inherit; margin usually doesn't. Don't solve every conflict with !important. Keep a small, readable selector system and use browser developer tools to inspect the actual winning declaration.",
           [('p { color: #f5eef3; }\n.note { color: #ffb4cc; }',"A paragraph with class=note gets the more specific class rule."),
            ('.note { color: #d0beca; }\n.note { color: #ffb4cc; }',"Among equal specificity in this simple case, the later declaration wins.")],
           "Set body color:#f5eef3, .note color:#d0beca, and .note strong color:#ffb4cc without !important.",
           '/* Define a clear inherited base and specific accents. */',
           'body { color: #f5eef3; }\n.note { color: #d0beca; }\n.note strong { color: #ffb4cc; }',
           [cp("body","color","#f5eef3"),cp(".note","color","#d0beca"),cp(".note strong","color","#ffb4cc")],
           ["Give the document a base text color.", "Override the note deliberately.", "Target strong only inside the note."],
           "A small selector hierarchy is easier to maintain than escalating importance.", "Matching a declaration structurally doesn't compute the full cascade; inspect it in a browser."),
        wl("units", "Sizes that respond to their context",
           "rem relates to the root font size; em often relates to the current element's font; percentages depend on the property's containing context. px is a CSS reference pixel, not necessarily one physical screen pixel.\n\nUse unitless line-height so it scales naturally with text. max-width in ch can limit approximate reading measure, although ch measures the zero glyph rather than exact characters. Avoid fixed heights that clip enlarged text.",
           [('p { max-width: 65ch; line-height: 1.6; }',"A readable measure and scalable line spacing."),
            ('.page { width: 90%; max-width: 70rem; margin-inline: auto; }',"A fluid width is bounded on larger displays.")],
           "Style .page width:90%, max-width:70rem, margin-inline:auto; set p max-width:65ch and line-height:1.6.",
           '.page {\n}\np {\n}\n',
           '.page { width: 90%; max-width: 70rem; margin-inline: auto; }\np { max-width: 65ch; line-height: 1.6; }',
           [cp(".page","width","90%"),cp(".page","max-width","70rem"),cp(".page","margin-inline","auto"),cp("p","max-width","65ch"),cp("p","line-height","1.6")],
           ["Use a percentage for the fluid outer width.", "Constrain it with a rem maximum.", "Keep line-height unitless."],
           "The layout adapts to both space and text settings.", "A fixed pixel height can hide content at high zoom.")
    ]
    boxes = [
        wl("box-sizing", "Know what the width includes",
           "The box model has content, padding, border, and margin. Under content-box, declared width excludes padding and border; border-box includes them in the declared width. Margin remains outside either calculation.\n\nA global border-box rule makes component sizing easier to predict. It doesn't remove the need to test long content, narrow screens, and intrinsic minimum sizes.",
           [('* { box-sizing: border-box; }',"A predictable default for all matched elements."),
            ('.card { width: 100%; padding: 1rem; border: 1px solid #65515e; }',"With border-box, padding doesn't add overflow to the declared full width.")],
           "Set * box-sizing:border-box. Style .card width:100%, padding:1rem, border:1px solid #65515e.",
           '* {\n}\n.card {\n}\n',
           '* { box-sizing: border-box; }\n.card { width: 100%; padding: 1rem; border: 1px solid #65515e; }',
           [cp("*","box-sizing","border-box"),cp(".card","width","100%"),cp(".card","padding","1rem"),cp(".card","border","1px solid #65515e")],
           ["The universal selector is *.", "Padding belongs inside the border.", "Margin would still be outside this width."],
           "The card's declared width accounts for its visible box.", "border-box doesn't include margin in width."),
        wl("spacing", "A calm spacing rhythm",
           "Padding creates space within a box; margin separates it from neighbors. Logical properties such as margin-block and padding-inline follow the document's writing direction instead of assuming left-to-right text.\n\ngap separates flex/grid items without special last-child margins. Vertical margins can collapse in normal block layout, so don't assume adjacent margins always add. Prefer a simple spacing scale rather than many unrelated values.",
           [('.card { padding: 1rem; }\nsection { margin-block: 2rem; }',"Inner and outer space have different jobs."),
            ('.stack { display: flex; flex-direction: column; gap: 1rem; }',"A gap gives consistent separation between children.")],
           "Set .stack display:flex, flex-direction:column, gap:1rem. Set .card padding:1rem and section margin-block:2rem.",
           '.stack {\n}\n.card {\n}\nsection {\n}\n',
           '.stack { display: flex; flex-direction: column; gap: 1rem; }\n.card { padding: 1rem; }\nsection { margin-block: 2rem; }',
           [cp(".stack","display","flex"),cp(".stack","flex-direction","column"),cp(".stack","gap","1rem"),cp(".card","padding","1rem"),cp("section","margin-block","2rem")],
           ["A column flex container creates the stack.", "gap separates its direct children.", "Use padding inside cards and margin outside sections."],
           "A small spacing scale creates consistent rhythm without fragile per-item offsets.", "Normal block margins and flex gaps don't follow identical rules."),
        wl("colors", "A coherent, readable palette",
           "Choose foreground and background together. Hex colors can express RGB, with an optional alpha channel. Transparency blends with what is behind the element, so contrast can change with the background.\n\nA palette isn't automatically accessible because it looks pleasant. Measure contrast for text and controls, don't use color as the only signal, and inspect states. The rose/charcoal values here provide the project's starting visual direction.",
           [('body { background: #19171c; color: #f5eef3; }',"The document defines an explicit foreground/background pair."),
            ('.card { background: #29252e; border: 1px solid #65515e; }',"A solid surface is more predictable than excessive transparency.")],
           "Set body background:#19171c and color:#f5eef3; .card background:#29252e; a color:#ffb4cc; .muted color:#d0beca.",
           '/* Create the rose-and-charcoal base palette. */',
           'body { background: #19171c; color: #f5eef3; }\n.card { background: #29252e; }\na { color: #ffb4cc; }\n.muted { color: #d0beca; }',
           [cp("body","background","#19171c"),cp("body","color","#f5eef3"),cp(".card","background","#29252e"),cp("a","color","#ffb4cc"),cp(".muted","color","#d0beca")],
           ["Start with the paired body colors.", "Use a separate surface color for cards.", "Keep link and supporting text roles distinct."],
           "The palette expresses surface and text roles consistently.", "Color alone must not distinguish an error or completed state."),
        wl("typography", "Let content stay readable",
           "A system font stack works offline without downloading web fonts. Body text benefits from comfortable line-height and a bounded measure. Headings need a clear scale rather than arbitrary giant sizes.\n\nText remains user content: avoid clipping with fixed heights or forcing unbroken words to overflow. overflow-wrap:anywhere can help with long URLs. Don't disable zoom or reduce text merely to fit a layout.",
           [('body { font-family: system-ui, sans-serif; line-height: 1.6; }',"The font stack needs no network asset."),
            ('h1 { font-size: 2.5rem; line-height: 1.15; }\np { max-width: 65ch; overflow-wrap: anywhere; }',"Headings and paragraphs have different rhythm.")],
           "Set body font-family:system-ui, sans-serif and line-height:1.6; h1 font-size:2.5rem and line-height:1.15; p max-width:65ch and overflow-wrap:anywhere.",
           'body {\n}\nh1 {\n}\np {\n}\n',
           'body { font-family: system-ui, sans-serif; line-height: 1.6; }\nh1 { font-size: 2.5rem; line-height: 1.15; }\np { max-width: 65ch; overflow-wrap: anywhere; }',
           [cp("body","font-family","system-ui, sans-serif"),cp("body","line-height","1.6"),cp("h1","font-size","2.5rem"),cp("h1","line-height","1.15"),cp("p","max-width","65ch"),cp("p","overflow-wrap","anywhere")],
           ["Use a local system font stack.", "Keep line-height unitless.", "Limit measure without setting a fixed paragraph height."],
           "Typography remains useful offline, at zoom, and with long content.", "A web font URL is a network dependency even if the rest of the site is static.")
    ]
    layouts = [
        wl("flex", "One-dimensional layout with room to wrap",
           "Flexbox arranges direct children along a main axis. display:flex creates the container; flex-direction chooses row or column. flex-wrap:wrap lets items move to another line when necessary.\n\ngap handles separation. Flex is useful for navigation and small control rows. Visual order shouldn't contradict reading/keyboard order: prefer changing the source order over cosmetic order tricks.",
           [('nav { display: flex; flex-wrap: wrap; gap: 1rem; }',"Navigation can wrap rather than overflow."),
            ('.stack { display: flex; flex-direction: column; gap: .5rem; }',"The same layout model can form a vertical stack.")],
           "Style nav with display:flex, flex-wrap:wrap, and gap:1rem. Style .stack with display:flex and flex-direction:column.",
           'nav {\n}\n.stack {\n}\n',
           'nav { display: flex; flex-wrap: wrap; gap: 1rem; }\n.stack { display: flex; flex-direction: column; }',
           [cp("nav","display","flex"),cp("nav","flex-wrap","wrap"),cp("nav","gap","1rem"),cp(".stack","display","flex"),cp(".stack","flex-direction","column")],
           ["The parent becomes the flex container.", "Enable wrapping for the navigation.", "Column changes the stack's main axis."],
           "The navigation adapts to available width without reordering its meaning.", "Only direct children become flex items."),
        wl("alignment", "Align on the correct axis",
           "justify-content aligns items along the main axis; align-items aligns across it. Their visible direction changes with flex-direction. space-between distributes spare main-axis space.\n\nAlignment isn't a replacement for wrapping and intrinsic sizing. A header can combine a brand with a link group while allowing both to wrap. Test translated text and a narrow viewport rather than assuming fixed label lengths.",
           [('.header { display: flex; justify-content: space-between; align-items: center; }',"A row header separates groups and aligns them across its axis."),
            ('.center { display: flex; justify-content: center; align-items: center; min-height: 8rem; }',"Centering uses the container's spare space.")],
           "Set .header display:flex, flex-wrap:wrap, justify-content:space-between, align-items:center, and gap:1rem.",
           '.header {\n /* Align two header groups and allow wrapping. */\n}\n',
           '.header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 1rem; }',
           [cp(".header","display","flex"),cp(".header","flex-wrap","wrap"),cp(".header","justify-content","space-between"),cp(".header","align-items","center"),cp(".header","gap","1rem")],
           ["Start by creating the flex container.", "Use main-axis distribution and cross-axis alignment separately.", "Retain wrapping and gap for small screens."],
           "The header has deliberate alignment without rigid positioning.", "justify-content isn't always horizontal; it follows the main axis."),
        wl("grid", "Two-dimensional layout without manual coordinates",
           "Grid defines rows and columns. grid-template-columns:repeat(3,1fr) creates three equal flexible tracks, while gap separates cells. fr divides free space, not necessarily total content width.\n\nminmax(0,1fr) allows a track to shrink below its content's automatic minimum, useful with long content. A grid item's minimum size can still need attention. Don't position every card with absolute coordinates when a layout system can do it.",
           [('.cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem; }',"Three equal columns describe a relationship rather than fixed positions."),
            ('.sidebar-layout { display: grid; grid-template-columns: 15rem minmax(0, 1fr); }',"Tracks can combine a bounded sidebar and flexible content.")],
           "Set .cards display:grid, grid-template-columns:repeat(3, minmax(0, 1fr)), and gap:1rem.",
           '.cards {\n}\n',
           '.cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem; }',
           [cp(".cards","display","grid"),cp(".cards","grid-template-columns","repeat(3, minmax(0, 1fr))"),cp(".cards","gap","1rem")],
           ["Grid is declared on the parent.", "Use repeat for three identical tracks.", "minmax allows the tracks to shrink."],
           "The card layout is a maintainable track system.", "Three fixed columns alone aren't a complete small-screen design."),
        wl("fluid-grid", "Cards that choose their own column count",
           "repeat(auto-fit,...) creates as many tracks as fit the container, then shares available space. minmax defines a useful lower size and a flexible upper size.\n\nmin(100%,16rem) prevents the minimum track size from exceeding a very narrow container. Combined with 1fr, it gives cards a useful baseline without forcing horizontal scrolling. Still test long words, zoom, and actual content.",
           [('.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr)); gap: 1rem; }',"A fluid grid can adapt without a single device-specific breakpoint."),
            ('.card { min-width: 0; overflow-wrap: anywhere; }',"Long content shouldn't force a track wider than its space.")],
           "Create .cards with display:grid, grid-template-columns:repeat(auto-fit, minmax(min(100%, 16rem), 1fr)), gap:1rem. Set .card min-width:0 and overflow-wrap:anywhere.",
           '.cards {\n}\n.card {\n}\n',
           '.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr)); gap: 1rem; }\n.card { min-width: 0; overflow-wrap: anywhere; }',
           [cp(".cards","display","grid"),cp(".cards","grid-template-columns","repeat(auto-fit, minmax(min(100%, 16rem), 1fr))"),cp(".cards","gap","1rem"),cp(".card","min-width","0"),cp(".card","overflow-wrap","anywhere")],
           ["Start from the fluid-grid example.", "The nested min keeps the lower bound inside the viewport.", "Allow card content to wrap."],
           "Column count follows available space instead of a list of device widths.", "Responsive CSS still needs manual inspection with real content.")
    ]
    interaction = [
        wl("focus", "Keyboard states are part of the design",
           ":hover describes pointer hover; :focus-visible lets the browser show focus for interactions that need it, often keyboard navigation. Provide a clear outline with enough offset and contrast.\n\nDon't remove focus indicators simply because they look unfamiliar. A hover-only action excludes keyboard and touch users. Native links and buttons should remain recognizable, and state must not rely on color alone.",
           [('a:hover { text-decoration-thickness: .18em; }',"A pointer state reinforces link affordance."),
            ('a:focus-visible { outline: 3px solid #ffb4cc; outline-offset: 4px; }',"A clear focus ring shows keyboard position.")],
           "Set a:hover text-decoration-thickness:.18em. Give a:focus-visible and button:focus-visible outline:3px solid #ffb4cc and outline-offset:4px.",
           '/* Add pointer and keyboard states. */',
           'a:hover { text-decoration-thickness: .18em; }\na:focus-visible, button:focus-visible { outline: 3px solid #ffb4cc; outline-offset: 4px; }',
           [cp("a:hover","text-decoration-thickness",".18em"),cp("a:focus-visible","outline","3px solid #ffb4cc"),cp("button:focus-visible","outline","3px solid #ffb4cc"),cp("a:focus-visible","outline-offset","4px"),cp("button:focus-visible","outline-offset","4px")],
           ["Group the two focus selectors with a comma.", "Apply both outline and offset.", "Keep the separate hover underline cue."],
           "Keyboard position stays visible alongside pointer feedback.", "outline:none without a replacement removes essential navigation feedback."),
        wl("transitions", "A small motion, not constant distraction",
           "transition animates a change between values. Name only the property you intend to animate rather than using all. A short transform can give a card subtle pointer feedback without changing document flow.\n\nMotion should not be required to understand an action. Users may prefer reduced motion, which we'll honor next. Avoid perpetual decorative movement and consider battery/CPU use as well as comfort.",
           [('.card { transition: transform 150ms ease; }\n.card:hover { transform: translateY(-3px); }',"A brief lift responds to interaction."),
            ('.button { transition: background-color 120ms ease; }',"A targeted transition avoids accidentally animating layout changes.")],
           "Set .card transition:transform 150ms ease and .card:hover transform:translateY(-3px).",
           '.card {\n}\n.card:hover {\n}\n',
           '.card { transition: transform 150ms ease; }\n.card:hover { transform: translateY(-3px); }',
           [cp(".card","transition","transform 150ms ease"),cp(".card:hover","transform","translateY(-3px)")],
           ["The transition belongs on the resting rule.", "The hover rule supplies the changed value.", "Use transform rather than repositioning margins."],
           "Feedback is brief and tied to interaction rather than constantly consuming attention.", "transition:all can animate changes you never intended."),
        wl("reduced-motion", "Honor a preference for less movement",
           "@media(prefers-reduced-motion:reduce) detects a system preference. Remove nonessential transitions and transforms there, and disable smooth scrolling. It is an alternative presentation, not a feature to dismiss.\n\nThe rule should follow the base styles so its equal-specificity declarations win in this simple stylesheet. Ensure the nonmoving state still communicates everything through text, outline, and structure.",
           [('@media (prefers-reduced-motion: reduce) { .card { transition: none; } }',"The preference disables decorative interpolation."),
            ('@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } .card:hover { transform: none; } }',"Scrolling and hover motion are both considered.")],
           "Keep .card transition:transform 150ms ease, then add a reduced-motion media query setting .card transition:none, .card:hover transform:none, and html scroll-behavior:auto.",
           '.card { transition: transform 150ms ease; }\n/* Add the preference override below. */',
           '.card { transition: transform 150ms ease; }\n@media (prefers-reduced-motion: reduce) { .card { transition: none; } .card:hover { transform: none; } html { scroll-behavior: auto; } }',
           [ca("media","prefers-reduced-motion"),cp(".card","transition","none",at="prefers-reduced-motion"),cp(".card:hover","transform","none",at="prefers-reduced-motion"),cp("html","scroll-behavior","auto",at="prefers-reduced-motion")],
           ["Use @media with prefers-reduced-motion:reduce.", "Put overrides inside that query.", "Disable the transform as well as the transition."],
           "The layout remains informative without decorative motion.", "Setting transition:none alone still permits an abrupt moving hover transform."),
        wl("variables", "Design tokens with a clear role",
           "Custom properties begin with -- and are read with var(). Defining semantic tokens in :root gives the document a coherent palette and spacing system. They participate in the cascade and inherit.\n\nChoose names by role, such as --accent and --panel, rather than tying every component to a one-off literal. A fallback var(--accent,#ffb4cc) can help when a token may be absent, but it doesn't validate every possible value.",
           [(':root { --accent: #ffb4cc; }\na { color: var(--accent); }',"A semantic token connects shared design choices."),
            (':root { --space: 1rem; }\n.cards { gap: var(--space); }',"Tokens can describe spacing as well as color.")],
           "Define :root --accent:#ffb4cc, --panel:#29252e, --space:1rem. Use a color:var(--accent), .card background:var(--panel), and .cards gap:var(--space).",
           ':root {\n /* Define semantic tokens. */\n}\n',
           ':root { --accent: #ffb4cc; --panel: #29252e; --space: 1rem; }\na { color: var(--accent); }\n.card { background: var(--panel); }\n.cards { gap: var(--space); }',
           [cp(":root","--accent","#ffb4cc"),cp(":root","--panel","#29252e"),cp(":root","--space","1rem"),cp("a","color","var(--accent)"),cp(".card","background","var(--panel)"),cp(".cards","gap","var(--space)")],
           ["Custom properties keep both leading hyphens.", "Read them through var(...).", "Use role names consistently across components."],
           "A future palette adjustment can update the whole design coherently.", "Custom property names are case-sensitive.")
    ]
    responsive = [
        wl("breakpoints", "Start small, expand when space permits",
           "A mobile-first stylesheet begins with a readable narrow layout, then adds a min-width media query where content has enough room for another column. A breakpoint should follow the content's needs rather than a particular phone model.\n\nThe viewport metadata belongs in HTML. CSS still needs fluid widths and sensible intrinsic sizing. Inspect both sides of each breakpoint and try 200% zoom.",
           [('.hero { display: grid; grid-template-columns: 1fr; }\n@media (min-width: 48rem) { .hero { grid-template-columns: 2fr 1fr; } }',"The narrow single column is the default."),
            ('.page { width: min(100%, 70rem); margin-inline: auto; }',"A fluid container avoids fixed desktop widths.")],
           "Set .hero display:grid, grid-template-columns:1fr, gap:2rem. In @media(min-width:48rem), change its grid-template-columns to 2fr 1fr.",
           '.hero {\n}\n/* Add the wide-screen enhancement. */',
           '.hero { display: grid; grid-template-columns: 1fr; gap: 2rem; }\n@media (min-width: 48rem) { .hero { grid-template-columns: 2fr 1fr; } }',
           [cp(".hero","display","grid"),cp(".hero","grid-template-columns","1fr"),cp(".hero","gap","2rem"),ca("media","min-width: 48rem"),cp(".hero","grid-template-columns","2fr 1fr",at="min-width: 48rem")],
           ["Define the usable small layout first.", "The wider layout belongs inside @media.", "Keep the breakpoint enhancement below the base rule."],
           "Content has a deliberate layout on both narrow and wide screens.", "A media query alone doesn't fix overflowing fixed-width children."),
        wl("fluid-type", "Bound a fluid size",
           "clamp(min,preferred,max) lets a value respond while staying within useful limits. Combining rem and viewport units gives a heading a controlled size range. min and max can also cap container widths.\n\nResponsive images need max-width:100% and height:auto to preserve proportions. Don't force every image to stretch or crop without considering its purpose and available resolution.",
           [('h1 { font-size: clamp(2rem, 6vw, 3.8rem); }',"The heading's fluid size has lower and upper bounds."),
            ('img { max-width: 100%; height: auto; }',"The image shrinks without distorting its aspect ratio.")],
           "Set h1 font-size:clamp(2rem, 6vw, 3.8rem) and line-height:1.15. Set img max-width:100% and height:auto.",
           'h1 {\n}\nimg {\n}\n',
           'h1 { font-size: clamp(2rem, 6vw, 3.8rem); line-height: 1.15; }\nimg { max-width: 100%; height: auto; }',
           [cp("h1","font-size","clamp(2rem, 6vw, 3.8rem)"),cp("h1","line-height","1.15"),cp("img","max-width","100%"),cp("img","height","auto")],
           ["clamp takes three ordered values.", "Use rem bounds around the viewport-based preferred size.", "Preserve the image's natural aspect ratio."],
           "Typography and images can respond without growing indefinitely.", "Pure viewport font sizing can resist a user's preferred text scale."),
        wl("supports", "Enhance without breaking the fallback",
           "@supports tests whether a browser recognizes a property/value combination. Supply a useful fallback first, then enhance it. This is feature detection, not a proof of identical rendering in every browser.\n\nFor example, a simple block stack can become a grid when grid support is available. Don't make essential content depend on a fancy effect. Unsupported enhancement should leave a readable document.",
           [('.cards { display: block; }\n@supports (display: grid) { .cards { display: grid; gap: 1rem; } }',"The fallback still exposes all content."),
            ('.card { margin-block: 1rem; }',"Normal flow can provide a readable baseline.")],
           "Set .cards display:block as a fallback. In @supports(display:grid), set .cards display:grid and gap:1rem.",
           '.cards { display: block; }\n/* Add a feature-tested enhancement. */',
           '.cards { display: block; }\n@supports (display: grid) { .cards { display: grid; gap: 1rem; } }',
           [cp(".cards","display","block"),ca("supports","display: grid"),cp(".cards","display","grid",at="display: grid"),cp(".cards","gap","1rem",at="display: grid")],
           ["Keep the fallback before the query.", "The test is a property/value pair.", "Put enhanced declarations inside @supports."],
           "The page remains readable even when an enhancement is unavailable.", "Don't confuse feature recognition with a full cross-browser compatibility test."),
        wl("print", "The page may leave the screen",
           "@media print adapts a page for printing or PDF. Use a readable light background and dark text, remove nonessential controls, and avoid heavy shadows. Content should remain available rather than disappearing with navigation.\n\nBrowser print dialogs may impose margins and background preferences. Inspect a print preview: CSS declarations alone don't prove pagination quality. Keep meaningful text readable independently of decorative color.",
           [('@media print { body { background: white; color: black; } }',"Printing doesn't require a large dark ink surface."),
            ('@media print { nav, form { display: none; } .card { box-shadow: none; } }',"Interactive controls and decorative shadows can be omitted.")],
           "In @media print, set body background:white and color:black; nav and form display:none; .card box-shadow:none.",
           '/* Add print-specific presentation. */',
           '@media print { body { background: white; color: black; } nav, form { display: none; } .card { box-shadow: none; } }',
           [ca("media","print"),cp("body","background","white",at="print"),cp("body","color","black",at="print"),cp("nav","display","none",at="print"),cp("form","display","none",at="print"),cp(".card","box-shadow","none",at="print")],
           ["Put all changes inside the print query.", "Group nav and form with a comma.", "Remove the shadow without removing card content."],
           "The same semantic document has a sensible print presentation.", "Hiding all main content would defeat the purpose of a print stylesheet.")
    ]
    base_rules = [cp(":root","--bg","#19171c"),cp(":root","--panel","#29252e"),cp(":root","--text","#f5eef3"),cp(":root","--accent","#ffb4cc"),cp(":root","--space","1rem"),cp("*","box-sizing","border-box"),cp("body","background","var(--bg)"),cp("body","color","var(--text)"),cp("body","font-family","system-ui,sans-serif"),cp("body","line-height","1.6")]
    card_rules = [cp(".cards","display","grid"),cp(".cards","grid-template-columns",value_contains="auto-fit"),cp(".cards","gap","var(--space)"),cp(".card","background","var(--panel)"),cp(".card","border-radius","1rem"),cp(".card","padding","1.3rem"),cp("a:focus-visible","outline","3px solid var(--accent)"),cp("button:focus-visible","outline","3px solid var(--accent)")]
    responsive_rules = [cp(".site-header","display","flex"),cp(".site-header","flex-wrap","wrap"),cp("nav","display","flex"),cp("nav","flex-wrap","wrap"),cp("img","max-width","100%"),cp("img","height","auto"),cp(".hero","grid-template-columns","1fr"),cp(".hero","grid-template-columns","2fr 1fr",at="min-width:48rem"),cp("h1","font-size",value_contains="clamp(")]
    finish_rules = [cp(".skip:focus","top","1rem"),cp("input","width","100%"),cp("textarea","font","inherit"),cp(".card","transition","none",at="prefers-reduced-motion"),cp(".card:hover","transform","none",at="prefers-reduced-motion"),cp("html","scroll-behavior","auto",at="prefers-reduced-motion"),cp("body","background","white",at="print"),cp("form","display","none",at="print")]
    common = dict(export_name="styles.css",companion_files={"index.html":STYLE_PAGE,"assets/moon.svg":MOON_SVG})
    projects = [
        wl("studio-tokens", "Moon Studio · a coherent foundation",
           "The supplied semantic HTML is your final project's content. This checkpoint establishes a small rose/charcoal token system, predictable box sizing, and readable system-font typography.\n\nExport includes your current styles.css, index.html, and a local SVG asset. Extract the ZIP together and open index.html. The browser loads no remote font, script, or image. Later checkpoints supply a reference foundation; preserve your customized stylesheet separately if you want to carry personal changes forward.",
           [(':root{--bg:#19171c;--text:#f5eef3}body{background:var(--bg);color:var(--text)}',"Roles connect the palette to components."),
            ('*{box-sizing:border-box}body{font-family:system-ui,sans-serif;line-height:1.6}',"The baseline needs no network dependency.")],
           "Create :root tokens --bg:#19171c, --panel:#29252e, --text:#f5eef3, --accent:#ffb4cc, --space:1rem. Set universal border-box and body background/color through tokens, font-family:system-ui,sans-serif, line-height:1.6.",
           '/* Define your portfolio foundation. */',FINAL_CSS,
           base_rules,
           ["Name palette tokens by their roles.", "Read tokens through var().", "Apply the type and box-sizing baseline before components."],
           "The site has a consistent, offline-ready visual foundation.", "A palette alone isn't a finished layout or a contrast audit.",project="Moon Studio CSS · 1 / 4",**common),
        wl("studio-cards", "Moon Studio · useful components",
           "Build the project grid and card surfaces on the supplied token foundation. Reusable class rules keep all cards coherent. A subtle border, rounded corners, and restrained shadow distinguish the surface without hiding content.\n\nKeyboard focus is a component state, not final decoration. Include clear rings for links and buttons now. View the exported page at both narrow and wide widths before continuing.",
           [('.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:var(--space)}',"The grid adapts around the actual available space."),
            ('.card{background:var(--panel);border-radius:1rem;padding:1.3rem}',"Shared rules style every project card.")],
           "Add .cards grid with an auto-fit minmax column template and gap:var(--space). Give .card background:var(--panel), border-radius:1rem, padding:1.3rem. Add a:focus-visible and button:focus-visible outline:3px solid var(--accent). Keep the supplied foundation.",
           ':root{--bg:#19171c;--panel:#29252e;--text:#f5eef3;--accent:#ffb4cc;--space:1rem}\n*{box-sizing:border-box}body{background:var(--bg);color:var(--text);font-family:system-ui,sans-serif;line-height:1.6}\n/* Build the cards and focus states. */',
           FINAL_CSS,base_rules+card_rules,
           ["Use the fluid-grid pattern rather than fixed card widths.", "Keep the surface tokens.", "Include keyboard states alongside visual polish."],
           "The repeated project content shares a responsive, keyboard-aware component system.", "A structural check can't prove that an outline is visually unobscured in every layout.",project="Moon Studio CSS · 2 / 4",**common),
        wl("studio-responsive", "Moon Studio · adapt the full page",
           "The header should wrap, not clip navigation. The hero starts as one column and gains a second at 48rem. Images retain their aspect ratio, while a clamped heading responds within sensible bounds.\n\nInspect the supplied form and long text as well as the cards. A responsive page is a whole experience: no horizontal overflow, clipped labels, or unreachable controls. Use the browser's narrow viewport and zoom rather than assuming a passed media-query rule proves the layout.",
           [('.site-header{display:flex;flex-wrap:wrap}nav{display:flex;flex-wrap:wrap}',"Both levels can wrap."),
            ('.hero{display:grid;grid-template-columns:1fr}@media(min-width:48rem){.hero{grid-template-columns:2fr 1fr}}',"Content determines the enhancement breakpoint.")],
           "Complete a wrapping flex .site-header and nav, responsive img max-width:100%/height:auto, .hero single-column default and 2fr 1fr inside @media(min-width:48rem), and clamped h1 sizing. Keep the token/card foundation.",
           FINAL_CSS[:FINAL_CSS.index(".site-header,main,footer")]+'\n/* Add full-page layout, cards, and responsive enhancement. */',
           FINAL_CSS,base_rules+card_rules+responsive_rules,
           ["Keep a readable narrow default.", "Place the two-column enhancement in the media query.", "Test the actual exported page at 320px and 200% zoom."],
           "The content has a deliberate narrow-to-wide layout without remote assets.", "A large desktop screenshot alone doesn't validate responsive behavior.",project="Moon Studio CSS · 3 / 4",**common),
        wl("moon-studio", "Moon Studio · finish and export",
           "Finish the site with visible skip-link focus, inherited form typography, reduced-motion overrides, and print presentation. Your output is a complete styled one-page portfolio with project cards, About content, and an honest non-submitting contact demo.\n\nExport the ZIP, extract it, and open index.html. Follow section links, use only the keyboard, try narrow and wide widths, zoom, enable reduced motion, and inspect print preview. The bundled local SVG needs no internet. The checker verifies authored properties and query contexts, not every computed style or accessibility requirement.\n\nYou can combine these techniques with the separate HTML course's three-page site. Preserve your custom earlier exports before replacing reference companion files.",
           [('.skip:focus{top:1rem}input,textarea{font:inherit;width:100%}',"Keyboard access and readable controls are part of completion."),
            ('@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.card{transition:none}.card:hover{transform:none}}',"Reduced motion is considered alongside screen and print states.")],
           "Finish all portfolio styles. Keep tokens/cards/responsive layout; make .skip:focus top:1rem, input width:100%, textarea font:inherit. In reduced motion set .card transition:none, .card:hover transform:none, html scroll-behavior:auto. In print set body background:white and form display:none. Export and manually review the complete offline page.",
           FINAL_CSS[:FINAL_CSS.index("@media(prefers-reduced-motion")]+'\n/* Finish reduced-motion and print support. */',
           FINAL_CSS,base_rules+card_rules+responsive_rules+finish_rules,
           ["The supplied HTML already has semantic content and local assets.", "Place preference/print overrides after the base declarations.", "Export all companions and review keyboard, zoom, narrow layout, motion, and print."],
           "You built a complete offline responsive portfolio with a coherent palette, adaptable layout, visible keyboard states, and alternate motion/print presentations.", "Passing declaration checks is not a full computed-style, contrast, or browser-conformance audit.",project="Moon Studio CSS · 4 / 4",**common)
    ]
    write("css","CSS","#",7,"Responsive layouts, coherent themes, thoughtful interaction.",
          "Build and export a complete rose-and-charcoal portfolio with responsive cards, keyboard states, reduced motion, and print styles.",
          [level("fundamentals","How styles reach content","Rules, selectors, cascade, and relative units.",basics),
           level("boxes","Readable surfaces and space","Box sizing, spacing, palette, and typography.",boxes),
           level("layout","Let layout systems do the work","Flexbox, alignment, grid, and fluid cards.",layouts),
           level("interaction","States and design tokens","Visible focus, restrained transitions, reduced motion, and custom properties.",interaction),
           level("responsive","Adapt beyond a desktop screenshot","Breakpoints, fluid sizes, feature enhancements, and print.",responsive),
           level("projects","Style Moon Studio","Build, inspect, and export a complete responsive offline portfolio.",projects)],
          [dict(lesson="spacing",generator="css_spacing")])


if __name__ == "__main__":
    csharp()
    html()
    css()
