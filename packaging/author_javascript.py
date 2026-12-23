#!/usr/bin/env python3
"""Reproduce the curated JavaScript catalog; run only when deliberately updating it."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def example(code, output, annotation):
    return dict(code=code, output=output, annotation=annotation)


def output(stdin, stdout):
    return dict(stdin=stdin, stdout=stdout)


def behavior(assertions):
    return [dict(assertions=assertions, stdout="")]


def lesson(id, title, theory, examples, mistakes, task, starter, solution, tests, hints, why,
           project=""):
    return dict(id=id, title=title, minutes=8 if project else 6, theory=theory,
                examples=examples, mistakes=mistakes, project=project,
                exercise=dict(task=task, starter=starter, solution=solution, tests=tests,
                              hints=hints, why=why, rules=[]))


READ = "const fs = require('node:fs');\nconst input = fs.readFileSync(0, 'utf8').trim();\n"


def function_lesson(id, title, theory, examples, mistakes, task, name, parameters,
                    body, assertions, hints, why):
    prefix = "async " if id == "async-await" else ""
    starter = (f"{prefix}function {name}({parameters}) {{\n  // Implement the behavior described above.\n"
               f"}}\nmodule.exports = {{ {name} }};\n")
    solution = f"{prefix}function {name}({parameters}) {{\n{body}\n}}\nmodule.exports = {{ {name} }};\n"
    return lesson(id, title, theory, examples, mistakes,
                  task + f" Keep module.exports so the checker can call {name} directly. "
                  "Do not print inside the function.",
                  starter, solution, behavior(assertions), hints, why)


def catalog():
    first = [
        lesson("hello", "Your first console message",
               "JavaScript gives instructions to a computer. In this course, Node.js runs your code locally; "
               "a browser is not involved. Install Node.js 20+ separately if the Run button reports it missing. "
               "No npm packages or network access are needed for these lessons.\n\n"
               "console.log(value) prints a value followed by a newline. Text uses matching quotes. "
               "Statements run from top to bottom. Try predicting the two lines below before running them.\n\n"
               "Our exported programs use the .cjs extension (CommonJS). Run them with node filename.cjs. "
               "Browser-only objects such as document, window, and prompt do not exist here.",
               [example("console.log('Hello, tortoise!');", "Hello, tortoise!\n",
                        "The quotes describe text; they are not printed."),
                example("console.log('Read');\nconsole.log('Build');", "Read\nBuild\n",
                        "Two calls produce two lines, in order.")],
               "JavaScript is case-sensitive: use console.log, not Console.Log. Close both quotes and parentheses.",
               "Use two console.log calls. Print Hello, moon! then I am learning JavaScript. on separate lines.",
               "// Write two messages below.\n", "console.log('Hello, moon!');\nconsole.log('I am learning JavaScript.');",
               [output("", "Hello, moon!\nI am learning JavaScript.\n")],
               ["Each console.log prints one line.", "Put each message inside matching quotes.",
                "Match capitalization, punctuation, and the order of the two messages."],
               "Your program prints two separate messages in the requested order."),
        lesson("bindings", "Keep a value with const and let",
               "A binding is a name for a value. const name = 'Ada' creates a binding you cannot reassign. "
               "let steps = 1 creates one you can update. Prefer const until reassignment is needed.\n\n"
               "The equals sign assigns; it is not an equality test. A declaration gives a name its first value; "
               "steps = steps + 1 reads the old value and assigns the result. console.log can display the result.\n\n"
               "const does not freeze objects or arrays; it only prevents replacing the binding. "
               "We will explore objects later. Here, use a number and notice how it changes.",
               [example("const language = 'JavaScript';\nconsole.log(language);", "JavaScript\n",
                        "The name language refers to one string."),
                example("let steps = 2;\nsteps = steps + 3;\nconsole.log(steps);", "5\n",
                        "The right side is calculated before the new value is assigned.")],
               "Do not redeclare the same let name in the same scope. A quoted '5' is text, not the number 5.",
               "Create a score starting at 7, increase it by 3, then print the final score (10).",
               "let score = 7;\n// Increase score, then print it.\n",
               "let score = 7;\nscore += 3;\nconsole.log(score);", [output("", "10\n")],
               ["Use let for a value you reassign.", "score += 3 adds three to the old value.",
                "Print score after changing it."], "The binding retains the updated numeric score."),
        lesson("numbers", "Turn input text into a number",
               "A console exercise receives text on standard input. The supplied fs.readFileSync(0, 'utf8') "
               "reads all of it; 0 means the input stream. trim() removes surrounding whitespace. You do not "
               "need to memorize this input boilerplate yet.\n\n"
               "Number(text) converts numeric text. Without conversion, '4' + 1 becomes '41'. With conversion, "
               "Number('4') + 1 becomes 5. Multiplication and subtraction also work on numbers. "
               "Math.floor(value) rounds downward; % gives the remainder.\n\n"
               "The checker supplies the input automatically, so do not print an input prompt. "
               "Here the task guarantees a valid nonnegative whole number.",
               [example("const minutes = Number('12');\nconsole.log(Math.floor(minutes / 5));", "2\n",
                        "Twelve minutes contain two complete five-minute sessions."),
                example("console.log(12 % 5);\nconsole.log(Number('4') + 1);", "2\n5\n",
                        "Remainder and explicit conversion solve different parts of a calculation.")],
               "Printing a prompt adds output the checker did not request. Number('') is 0, not missing input.",
               "Read a whole number of minutes (0–120). Print the number of complete five-minute sessions, "
               "then leftover minutes, each on its own line.",
               READ + "// Convert input and calculate the two values.\n",
               READ + "const minutes = Number(input);\nconsole.log(Math.floor(minutes / 5));\nconsole.log(minutes % 5);",
               [output("12\n", "2\n2\n"), output("0\n", "0\n0\n"), output("120\n", "24\n0\n")],
               ["Convert input with Number.", "Use Math.floor(minutes / 5) and minutes % 5.",
                "Print sessions first and the remainder second."],
               "Explicit conversion lets the same program calculate results for different inputs."),
        lesson("strings", "Trim and combine text",
               "Strings hold text. trim() returns a new string without leading or trailing whitespace; "
               "it does not change the original. toUpperCase() also returns new text.\n\n"
               "A template literal uses backticks, not single quotes. Inside it, ${expression} inserts a value. "
               "For example, `Hello, ${name}!` combines fixed punctuation with a variable. "
               "The + operator can also concatenate strings.\n\n"
               "This lesson's input is one name, possibly surrounded by spaces. The checker deliberately tries "
               "different names so a hard-coded greeting will not work.",
               [example("const name = '  Ada  '.trim();\nconsole.log(`Hello, ${name}!`);", "Hello, Ada!\n",
                        "Only surrounding spaces are removed; the name is inserted between fixed words."),
                example("const word = 'moon';\nconsole.log(word.toUpperCase());\nconsole.log(word);", "MOON\nmoon\n",
                        "The returned uppercase string does not overwrite the original binding.")],
               "Single-quoted strings do not interpolate ${name}. Use backticks or concatenate with +.",
               "Read a name, trim surrounding whitespace, and print Welcome, NAME! with the actual name.",
               READ + "// Build the greeting from input.\n",
               READ + "console.log(`Welcome, ${input}!`);",
               [output("  Ada  \n", "Welcome, Ada!\n"), output("Lin\n", "Welcome, Lin!\n")],
               ["The supplied input variable is already trimmed.", "Use a template literal or string concatenation.",
                "Keep the comma, one space, and final exclamation mark."],
               "The greeting uses the supplied name instead of a fixed example."),
    ]
    decisions = [
        function_lesson("choices", "Choose a branch", 
                        "if runs a block only when its condition is true. else supplies the alternative. "
                        "A function receives a value through a parameter and sends its answer back with return.\n\n"
                        "Comparison operators such as >= produce booleans. Use === to compare without type "
                        "coercion: 5 === '5' is false. Braces group the statements for a branch.\n\n"
                        "The starter exports a function through module.exports. The checker imports this "
                        "object and calls the function with several inputs; leave that last line in place.",
                        [example("const minutes = 4;\nif (minutes >= 5) console.log('Study');\nelse console.log('Rest');",
                                 "Rest\n", "The condition is false, so only the else branch runs."),
                         example("console.log(5 === '5');\nconsole.log(5 >= 5);", "false\ntrue\n",
                                 "Strict equality checks type as well as value; >= includes the boundary.")],
                        "An assignment (=) changes a value; strict equality (===) compares values.",
                        "Implement advice(minutes): return 'Study' for minutes >= 5 and 'Rest' otherwise.",
                        "advice", "minutes", "  return minutes >= 5 ? 'Study' : 'Rest';",
                        "assert.equal(learner.advice(4), 'Rest');\nassert.equal(learner.advice(5), 'Study');\n"
                        "assert.equal(learner.advice(40), 'Study');",
                        ["Compare minutes with 5.", "Use if/else or a conditional expression.",
                         "Return the word; do not console.log it."], "Both branches and the boundary behave correctly."),
        function_lesson("validation", "Validate before using a value",
                        "JavaScript numbers include NaN and Infinity. A value that looks numeric may be text. "
                        "Number.isInteger(value) checks for an actual finite integer without converting strings.\n\n"
                        "Use && when every condition must be true and || when either can be true. "
                        "A score valid from 0 through 100 needs a type/integer check and both bounds. "
                        "Check before doing later work, rather than silently accepting a bad input.\n\n"
                        "Try the endpoints, a decimal, and a string in your head. A strong condition "
                        "handles all of them instead of matching only one sample.",
                        [example("console.log(Number.isInteger(3));\nconsole.log(Number.isInteger('3'));",
                                 "true\nfalse\n", "Integer validation is not the same thing as converting numeric text."),
                         example("const n = 8;\nconsole.log(n >= 0 && n <= 10);", "true\n",
                                 "Both bounds must hold at the same time.")],
                        "Do not use value >= 0 || value <= 100: that accepts almost every number.",
                        "Implement validScore(value): true only for integer numbers from 0 through 100 inclusive.",
                        "validScore", "value",
                        "  return Number.isInteger(value) && value >= 0 && value <= 100;",
                        "for (const n of [0, 50, 100]) assert.equal(learner.validScore(n), true);\n"
                        "for (const n of [-1, 101, 2.5, '5', null, NaN, Infinity]) "
                        "assert.equal(learner.validScore(n), false);",
                        ["Start with Number.isInteger(value).", "Join all three conditions with &&.",
                         "Include both endpoints using >= and <=."], "Validation rejects coercion and out-of-range values."),
        lesson("for-loops", "Add a sequence one step at a time",
               "A for loop groups a starting value, a condition, and an update. "
               "for (let i = 1; i <= n; i++) visits 1 through n. "
               "The body runs once for each included value.\n\n"
               "Put an accumulator outside the loop: let total = 0. Add the current i inside it, "
               "then print total after the loop. If you reset total inside the body, you lose earlier additions.\n\n"
               "For n = 3, trace total as 0 → 1 → 3 → 6. For n = 0, the condition is false immediately "
               "and the total stays 0. These boundary cases explain the result without guessing.",
               [example("for (let i = 1; i <= 3; i++) console.log(i);", "1\n2\n3\n",
                        "The update increases i after each iteration."),
                example("let total = 0;\nfor (let i = 1; i <= 3; i++) total += i;\nconsole.log(total);",
                        "6\n", "The accumulator remembers every earlier contribution.")],
               "Using i < n omits n. Printing inside the loop produces many lines instead of one total.",
               "Read n (an integer from 0 to 80). Add all integers from 1 through n and print the total once.",
               READ + "const n = Number(input);\nlet total = 0;\n// Accumulate, then print.\n",
               READ + "const n = Number(input);\nlet total = 0;\n"
               "for (let i = 1; i <= n; i++) total += i;\nconsole.log(total);",
               [output("4\n", "10\n"), output("0\n", "0\n"), output("80\n", "3240\n")],
               ["Start total at zero before the loop.", "Visit every i from 1 through n, inclusive.",
                "Add i each iteration, and print after the loop."],
               "Each integer contributes exactly once, including correct behavior for an empty range."),
        lesson("while-loops", "Repeat until a condition changes",
               "A while loop tests its condition before each iteration. It is useful when you describe "
               "a stopping condition instead of an entire collection.\n\n"
               "A countdown changes its counter so it can stop. Trace remaining = 2: print 2, reduce to 1, "
               "print 1, reduce to 0, stop. The loop should not print 0 if its condition is remaining > 0.\n\n"
               "Codercraft stops long-running programs after ten seconds. A timeout is a clue to inspect "
               "the condition and update, not a judgment about your ability.",
               [example("let remaining = 2;\nwhile (remaining > 0) {\n  console.log(remaining);\n  remaining--;\n}",
                        "2\n1\n", "The decrement moves the counter toward the stopping condition."),
                example("let remaining = 0;\nwhile (remaining > 0) console.log(remaining);\nconsole.log('Go!');",
                        "Go!\n", "A loop may run zero times; the following statement still runs.")],
               "Forgetting remaining-- creates an infinite loop. Keep the final Go! outside the body.",
               "Read n (0–5). Print a countdown from n to 1, one value per line, then print Go!.",
               READ + "let remaining = Number(input);\n// Count down, then print Go!.\n",
               READ + "let remaining = Number(input);\nwhile (remaining > 0) {\n"
               "  console.log(remaining);\n  remaining--;\n}\nconsole.log('Go!');",
               [output("3\n", "3\n2\n1\nGo!\n"), output("0\n", "Go!\n")],
               ["Repeat while remaining > 0.", "Print the number before decreasing it.",
                "After the loop, console.log('Go!')."], "The counter terminates and the final message is printed once."),
    ]
    collections = [
        function_lesson("functions", "Return a useful result",
                        "A function bundles one job behind a name. Parameters receive input; return sends a result "
                        "to the caller. A function without return produces undefined, even if it prints something.\n\n"
                        "Keep calculation separate from display. A sessions(minutes) function can return a count "
                        "while a caller decides whether to print it. This makes the same logic reusable in "
                        "a console app, a test, or a later web interface.\n\n"
                        "The checker calls exported functions directly. Seeing no sample stdout is normal: "
                        "these checks verify returned values instead.",
                        [example("function double(n) { return n * 2; }\nconsole.log(double(4));", "8\n",
                                 "The caller receives the returned number and prints it."),
                         example("function greeting(name) { return `Hi, ${name}`; }\nconsole.log(greeting('Ada'));",
                                 "Hi, Ada\n", "The same function can work with another name.")],
                        "return ends the current function. console.log is not a substitute for returning.",
                        "Implement sessions(minutes): return 0 for negative minutes, otherwise Math.floor(minutes / 5).",
                        "sessions", "minutes", "  return minutes < 0 ? 0 : Math.floor(minutes / 5);",
                        "assert.equal(learner.sessions(-4), 0);\nassert.equal(learner.sessions(0), 0);\n"
                        "assert.equal(learner.sessions(12), 2);\nassert.equal(learner.sessions(25), 5);",
                        ["Handle the negative case first.", "Divide by five and round downward.",
                         "Return the result without printing."], "The helper returns a reusable value for any valid input."),
        function_lesson("arrays", "Walk through a list",
                        "An array is an ordered list: ['read', 'code']. Indices start at 0, and length counts items. "
                        "The last index is length - 1. Accessing a missing index produces undefined.\n\n"
                        "for (const value of values) visits each value without managing an index. "
                        "Use it when you need the contents rather than their positions. "
                        "An empty array has no iterations, so an accumulator stays at its initial value.\n\n"
                        "Avoid changing an input array unless the task specifically asks for mutation.",
                        [example("const topics = ['read', 'code'];\nconsole.log(topics[0]);\nconsole.log(topics.length);",
                                 "read\n2\n", "The first item is index zero; there are two items."),
                         example("let total = 0;\nfor (const n of [2, 4, 6]) total += n;\nconsole.log(total);",
                                 "12\n", "for...of visits values directly.")],
                        "for...in visits keys, not array values. Prefer for...of for this sum.",
                        "Implement totalMinutes(values): return the sum of an array of numbers, with 0 for an empty array.",
                        "totalMinutes", "values",
                        "  let total = 0;\n  for (const value of values) total += value;\n  return total;",
                        "assert.equal(learner.totalMinutes([]), 0);\nassert.equal(learner.totalMinutes([2,4,6]), 12);\n"
                        "const a = [10,-3,1]; assert.equal(learner.totalMinutes(a), 8); assert.deepEqual(a, [10,-3,1]);",
                        ["Create an accumulator initialized to zero.", "Add each numeric value, not its index.",
                         "Return the accumulator after the loop."], "The sum works for empty and nonempty lists without mutation."),
        function_lesson("objects", "Give related data a shape",
                        "An object groups named properties: { title: 'Read', done: false }. "
                        "Use task.title to read the title, or task['title'] for a computed key.\n\n"
                        "Property names describe roles more clearly than unrelated array positions. A task's done "
                        "property is a boolean, so an if statement can turn it into a status word.\n\n"
                        "const task prevents replacing the binding, but task.done = true still mutates the object. "
                        "This lesson only reads properties, leaving the input unchanged.",
                        [example("const task = {title: 'Read', done: false};\nconsole.log(task.title);",
                                 "Read\n", "A descriptive property name explains what the text represents."),
                         example("const task = {title: 'Code', done: true};\nconsole.log(task.done ? 'done' : 'open');",
                                 "done\n", "The conditional chooses a label without modifying the task.")],
                        "A property named done is different from the string 'done'. Do not overwrite the input to format it.",
                        "Implement describeTask(task): return 'TITLE [done]' if task.done is true, else 'TITLE [open]'.",
                        "describeTask", "task", "  return `${task.title} [${task.done ? 'done' : 'open'}]`;",
                        "const a = {title:'Read', done:false}; assert.equal(learner.describeTask(a), 'Read [open]');\n"
                        "assert.deepEqual(a, {title:'Read',done:false});\n"
                        "assert.equal(learner.describeTask({title:'Code',done:true}), 'Code [done]');",
                        ["Read task.title and task.done.", "Choose one status word from the boolean.",
                         "Combine the title, one space, and a bracketed status."], "Objects keep the data readable while formatting stays separate."),
        function_lesson("transformations", "Filter, then map",
                        "filter keeps items whose callback returns true. map transforms each retained item into "
                        "a new value. Neither method changes the original array by itself.\n\n"
                        "An arrow function such as task => task.title returns an expression. "
                        "With braces, write an explicit return: task => { return task.title; }.\n\n"
                        "For a list of tasks, first filter for !task.done, then map to task.title. "
                        "The order of retained tasks is preserved. An empty list produces another empty list.",
                        [example("console.log([1,2,3,4].filter(n => n > 2).join(','));", "3,4\n",
                                 "Only items whose condition is true survive."),
                         example("console.log(['read','code'].map(word => word.toUpperCase()).join(','));",
                                 "READ,CODE\n", "map returns a transformed array in the same order.")],
                        "An arrow body with braces needs return. filter should keep tasks, not return their titles.",
                        "Implement openTitles(tasks): return a new array of titles for tasks whose done property is false.",
                        "openTitles", "tasks",
                        "  return tasks.filter(task => !task.done).map(task => task.title);",
                        "const tasks = [{title:'A',done:false},{title:'B',done:true},{title:'C',done:false}];\n"
                        "assert.deepEqual(learner.openTitles(tasks), ['A','C']);\nassert.deepEqual(learner.openTitles([]), []);\n"
                        "assert.equal(tasks.length, 3); assert.equal(tasks[0].done, false);",
                        ["Keep tasks with !task.done.", "Map each retained task to its title.",
                         "Return the resulting array, not joined text."], "Filtering and transformation each do one clear job."),
    ]
    data = [
        function_lesson("json", "Convert between JSON and values",
                        "JSON is text for data exchange. JSON.stringify(value) creates JSON text; JSON.parse(text) "
                        "reads it back into JavaScript values. JSON has arrays, objects, strings, numbers, booleans, "
                        "and null, but not functions.\n\n"
                        "Object keys and strings in JSON require double quotes. Invalid JSON throws an exception; "
                        "we will handle failures next. For now the input is guaranteed to be an array of task objects.\n\n"
                        "Keep parsing separate from a later file operation. JSON.parse reads text, not a path.",
                        [example("const text = JSON.stringify({title: 'Read', done: false});\nconsole.log(text);",
                                 '{"title":"Read","done":false}\n', "stringify produces a textual representation."),
                         example('const tasks = JSON.parse(\'[{"title":"Code","done":true}]\');\nconsole.log(tasks[0].title);',
                                 "Code\n", "After parsing, normal array and object operations apply.")],
                        "JSON.parse is not eval. Do not execute data as code, and do not expect parse to read a file.",
                        "Implement readTitles(text): parse a JSON array of task objects and return their titles as an array.",
                        "readTitles", "text", "  return JSON.parse(text).map(task => task.title);",
                        "assert.deepEqual(learner.readTitles('[]'), []);\n"
                        "assert.deepEqual(learner.readTitles('[{\"title\":\"A\"},{\"title\":\"B\"}]'), ['A','B']);",
                        ["Call JSON.parse on the text parameter.", "Use map to select the title properties.",
                         "Return an array, not a JSON string."], "Parsing and transforming remain separate operations."),
        function_lesson("exceptions", "Recover from bad input",
                        "try runs code that may fail. catch receives an exception if something throws. "
                        "JSON.parse throws for malformed data; accessing a property on null also throws.\n\n"
                        "A catch block is not validation by itself. After parsing, use Array.isArray to check "
                        "the expected shape. A valid JSON object is not automatically a valid task list.\n\n"
                        "Return a fresh empty array when this task cannot recover the expected list. "
                        "Later project code will validate each item rather than silently trusting file contents.",
                        [example("try { JSON.parse('{bad'); }\ncatch (error) { console.log('Invalid JSON'); }",
                                 "Invalid JSON\n", "Control moves to catch instead of continuing after the failed parse."),
                         example("console.log(Array.isArray([]));\nconsole.log(Array.isArray({}));", "true\nfalse\n",
                                 "A shape check distinguishes arrays from other valid JSON values.")],
                        "Do not catch and ignore every error in a real app. Use a documented fallback for this specific operation.",
                        "Implement safeList(text): return the parsed value if it is an array, else []; return [] for invalid JSON.",
                        "safeList", "text",
                        "  try {\n    const value = JSON.parse(text);\n    return Array.isArray(value) ? value : [];\n"
                        "  } catch (error) {\n    return [];\n  }",
                        "assert.deepEqual(learner.safeList('[1,2]'), [1,2]);\n"
                        "for (const text of ['oops','null','{}','42']) assert.deepEqual(learner.safeList(text), []);",
                        ["Wrap parsing in try/catch.", "Check Array.isArray before accepting the value.",
                         "Return [] both for parse failures and wrong shapes."], "Bad text and unexpected shapes have explicit outcomes."),
        function_lesson("files", "Read and write local files",
                        "Node.js provides built-in modules through require. const fs = require('node:fs') "
                        "loads file operations without downloading anything. writeFileSync(path, text, 'utf8') "
                        "writes text; readFileSync(path, 'utf8') returns it.\n\n"
                        "A relative path is resolved from the process's working directory, not the source file's "
                        "folder. Always use the caller-supplied path. Writing may replace an existing file.\n\n"
                        "The checker runs each test in a temporary directory, but your code still has your user "
                        "permissions. These directories and timeouts are safeguards, not a sandbox.",
                        [example("const fs = require('node:fs');\nfs.writeFileSync('note.txt', 'moon', 'utf8');\n"
                                 "console.log(fs.readFileSync('note.txt', 'utf8'));", "moon\n",
                                 "The same path identifies the written and read file."),
                         example("const path = require('node:path');\nconsole.log(path.basename('notes.json'));",
                                 "notes.json\n", "A built-in path helper works without any npm package.")],
                        "Do not hard-code a path or write to a user's home directory. File operations can throw if permissions fail.",
                        "Implement saveNote(path, text): write text using UTF-8, then return the exact text read back from that path.",
                        "saveNote", "path, text",
                        "  const fs = require('node:fs');\n  fs.writeFileSync(path, text, 'utf8');\n"
                        "  return fs.readFileSync(path, 'utf8');",
                        "const fs = require('node:fs');\nassert.equal(learner.saveNote('one.txt','Olá, moon!\\n'), 'Olá, moon!\\n');\n"
                        "assert.equal(fs.readFileSync('one.txt','utf8'), 'Olá, moon!\\n');\n"
                        "assert.equal(learner.saveNote('two.txt','second'), 'second');\n"
                        "assert.equal(learner.saveNote('one.txt','replacement'), 'replacement');",
                        ["Load the built-in node:fs module.", "Write and read using the supplied path and 'utf8'.",
                         "Return the read text without trimming newlines."], "The helper handles caller-selected paths and preserves text exactly."),
        function_lesson("modules", "Expose a small module contract",
                        "A CommonJS module exports values through module.exports. require('./helper.cjs') "
                        "loads another local module and returns its exports. Built-in modules use names like node:fs; "
                        "no npm package is needed.\n\n"
                        "require.main === module is true only when this file was launched directly. "
                        "Place demonstration printing inside that guard so importing the file for tests stays quiet.\n\n"
                        "Keep the module's public surface small. Export the functions another part of the app actually needs. "
                        "Browser scripts and ECMAScript import/export have different loading rules; this course uses .cjs consistently.",
                        [example("function double(n) { return n * 2; }\nmodule.exports = {double};\n"
                                 "if (require.main === module) console.log(double(3));", "6\n",
                                 "Running directly prints the demo; an import only receives the function."),
                         example("const {basename} = require('node:path');\nconsole.log(basename('moon.cjs'));",
                                 "moon.cjs\n", "Destructuring selects one exported helper from a built-in module.")],
                        "Assigning exports = {...} does not replace module.exports. Keep demos behind the main guard.",
                        "Implement repeatMessage(text, count): return text repeated count times; return '' if count <= 0.",
                        "repeatMessage", "text, count", "  return count <= 0 ? '' : text.repeat(count);",
                        "assert.equal(learner.repeatMessage('ha',3), 'hahaha');\n"
                        "assert.equal(learner.repeatMessage('x',0), '');\n"
                        "assert.equal(learner.repeatMessage('x',-2), '');",
                        ["Handle nonpositive counts before calling repeat.", "text.repeat(count) creates a string.",
                         "Return the result and keep the module.exports line."], "The module provides a reusable helper without import-time output."),
    ]
    reusable = [
        function_lesson("callbacks", "Pass a behavior as a value",
                        "Functions are values: you can pass one to another function. A callback is simply a function "
                        "someone else calls. map receives a callback and calls it once per item.\n\n"
                        "Passing transform is different from calling transform(). The first shares the behavior; "
                        "the second runs it immediately and passes its result.\n\n"
                        "Callbacks are not automatically asynchronous. In the example below, apply runs its callback "
                        "before returning. Later lessons will use promises to represent results that arrive later.",
                        [example("function apply(value, transform) { return transform(value); }\n"
                                 "console.log(apply(4, n => n * 3));", "12\n",
                                 "The callback receives the supplied value."),
                         example("console.log(['read','code'].map(word => word.length).join(','));",
                                 "4,4\n", "map is a familiar consumer of a callback.")],
                        "Do not call the callback twice to inspect its result: it may have side effects.",
                        "Implement transformAll(values, transform): return a new array by calling transform once per item in order.",
                        "transformAll", "values, transform", "  return values.map(transform);",
                        "let calls = [];\nconst values = [3,1,2];\n"
                        "assert.deepEqual(learner.transformAll(values, x => {calls.push(x); return x*2;}), [6,2,4]);\n"
                        "assert.deepEqual(calls, values); assert.deepEqual(values, [3,1,2]);\n"
                        "assert.deepEqual(learner.transformAll([], () => {throw Error('must not run');}), []);",
                        ["map already visits items in order.", "Pass the transform function as map's argument.",
                         "Return the new array and do not mutate values."], "The caller supplies behavior without changing the traversal logic."),
        function_lesson("promises", "Represent a result that arrives later",
                        "A Promise represents an eventual result: fulfilled with a value, or rejected with an error. "
                        "then registers a function for fulfillment and returns a new promise for its result.\n\n"
                        "Promise.resolve(value) creates a fulfilled promise, useful for learning the flow without network "
                        "access or timers. then callbacks run after the current synchronous code finishes.\n\n"
                        "Return a promise from helpers so their callers can wait for it and handle rejection. "
                        "Do not hide errors inside an unused background task.",
                        [example("Promise.resolve(3).then(n => console.log(n * 2));\nconsole.log('First');",
                                 "First\n6\n", "Synchronous printing happens before the registered promise callback."),
                         example("Promise.resolve('moon').then(word => word.toUpperCase()).then(console.log);",
                                 "MOON\n", "Each then passes its result to the next promise in the chain.")],
                        "The eventual value is not available synchronously. Return the chain, not an outer variable.",
                        "Implement doubleLater(value): return a Promise that fulfills with value * 2.",
                        "doubleLater", "value", "  return Promise.resolve(value).then(n => n * 2);",
                        "const a = learner.doubleLater(6); assert.equal(typeof a.then, 'function');\n"
                        "assert.equal(await a,12);\n"
                        "assert.equal(await learner.doubleLater(-3),-6);",
                        ["Start with Promise.resolve(value).", "Use then to transform the value.",
                         "Return the promise chain so the checker can observe it."], "The result is delivered through an observable promise."),
        function_lesson("async-await", "Wait for local asynchronous work",
                        "An async function always returns a promise. await waits for a promise inside it, pausing "
                        "that function rather than blocking every operation in Node.js. A rejection becomes a thrown "
                        "error at the await, so ordinary try/catch can handle it.\n\n"
                        "node:fs/promises offers asynchronous file operations. await fs.readFile(path, 'utf8') "
                        "gives the text or throws. Await work that must complete before the next step.\n\n"
                        "The exercise uses a file already written by the checker. The supplied wrapper exports your "
                        "async function; there is no top-level await in CommonJS.",
                        [example("async function answer() { return await Promise.resolve(7); }\n"
                                 "answer().then(console.log);", "7\n",
                                 "An async function returns a promise even when its final result is a number."),
                         example("async function safe() {\n  try { await Promise.reject(new Error('missing')); }\n"
                                 "  catch (error) { return 'fallback'; }\n}\nsafe().then(console.log);",
                                 "fallback\n", "A rejected awaited promise follows the catch path.")],
                        "Do not forget await when a later step needs the file text. Do not replace every error with success in real applications.",
                        "Implement async loadText(path): return UTF-8 file contents, or '' when reading fails.",
                        "loadText", "path",
                        "  try {\n    return await require('node:fs/promises').readFile(path, 'utf8');\n"
                        "  } catch (error) {\n    return '';\n  }",
                        "const fs = require('node:fs'); fs.writeFileSync('note.txt','Olá!\\n','utf8');\n"
                        "assert.equal(await learner.loadText('note.txt'), 'Olá!\\n');\n"
                        "assert.equal(await learner.loadText('missing.txt'), '');",
                        ["Use node:fs/promises.readFile(path, 'utf8').", "Await inside try so rejection reaches catch.",
                         "Return the text on success and '' from catch."], "Asynchronous success and failure both have explicit results."),
        lesson("classes", "Give each instance its own state",
               "A class is a blueprint for objects with related state and behavior. constructor sets up a new "
               "instance; this refers to the current instance inside its methods.\n\n"
               "new Counter() creates an independent object. Store the count on this.value, not in a variable "
               "outside the class that every instance would share. A method can update the value and return it.\n\n"
               "A plain object or function is often enough; use a class when independent stateful instances make "
               "the model easier to understand. The project ahead will use simple task objects.",
               [example("class Counter { constructor() { this.value = 0; } }\n"
                        "console.log(new Counter().value);", "0\n", "The constructor initializes each instance."),
                example("class Counter {\n  constructor() { this.value = 0; }\n"
                        "  add() { return ++this.value; }\n}\nconst a = new Counter();\n"
                        "console.log(a.add());\nconsole.log(new Counter().value);", "1\n0\n",
                        "Updating one instance does not change another.")],
               "A shared outer variable is not independent state. Use new when constructing an instance.",
               "Complete Counter: start value at 0; add() increases it by 1 and returns the new value. Export Counter.",
               "class Counter {\n  constructor() { this.value = 0; }\n  add() { /* Update and return. */ }\n}\n"
               "module.exports = {Counter};",
               "class Counter {\n  constructor() { this.value = 0; }\n  add() { return ++this.value; }\n}\n"
               "module.exports = {Counter};",
               behavior("const a = new learner.Counter(); const b = new learner.Counter();\n"
                        "assert.equal(a.value,0); assert.equal(a.add(),1); assert.equal(a.add(),2);\n"
                        "assert.equal(b.value,0); assert.equal(b.add(),1); assert.equal(a.value,2);"),
               ["Read and update this.value inside add.", "Increment before returning.",
                "Each constructor call must initialize its own value."], "Independent instances keep separate counters."),
    ]
    # Capstone companions are included in exports, and only built-in modules are used.
    model = """function addTask(tasks, title) {
  const clean = title.trim();
  if (!clean || clean.length > 80) return null;
  const id = tasks.reduce((largest, task) => Math.max(largest, task.id), 0) + 1;
  const task = {id, title: clean, done: false};
  tasks.push(task);
  return task;
}
function completeTask(tasks, id) {
  const task = tasks.find(item => item.id === id);
  if (!task) return false;
  task.done = true;
  return true;
}
module.exports = {addTask, completeTask};
"""
    formatting = """function formatTasks(tasks) {
  if (!tasks.length) return 'No tasks.';
  return tasks.map(task => `${task.id}. [${task.done ? 'x' : ' '}] ${task.title}`).join('\\n');
}
module.exports = {formatTasks};
"""
    storage = """const fs = require('node:fs');
function validTasks(value) {
  if (!Array.isArray(value)) return false;
  const ids = new Set();
  return value.every(task => {
    if (task === null || typeof task !== 'object' ||
        !Number.isSafeInteger(task.id) || task.id < 1 || ids.has(task.id) ||
        typeof task.title !== 'string' || !task.title.trim() ||
        task.title.length > 80 || typeof task.done !== 'boolean') return false;
    ids.add(task.id);
    return true;
  });
}
function saveTasks(path, tasks) {
  if (!validTasks(tasks)) throw new Error('Invalid task list');
  fs.writeFileSync(path, JSON.stringify(tasks), 'utf8');
}
function loadTasks(path) {
  const value = JSON.parse(fs.readFileSync(path, 'utf8'));
  if (!validTasks(value)) throw new Error('Invalid task list');
  return value;
}
module.exports = {validTasks, saveTasks, loadTasks};
"""
    cli_imports = """const fs = require('node:fs');
const {addTask, completeTask} = require('./model.cjs');
const {formatTasks} = require('./format.cjs');
const {saveTasks, loadTasks} = require('./storage.cjs');
"""
    cli_launch = """
module.exports = {run};
if (require.main === module) {
  console.log(run(fs.readFileSync(0, 'utf8'), process.argv[2] || 'moon-tasks.json'));
}
"""
    cli_body = """function run(input, path) {
  let tasks = [];
  const messages = [];
  for (const raw of input.split(/\\r?\\n/)) {
    const line = raw.trim();
    if (!line) continue;
    if (line.startsWith('ADD ')) {
      const task = addTask(tasks, line.slice(4));
      messages.push(task ? `Added ${task.id}` : 'Invalid title.');
    } else if (line.startsWith('DONE ')) {
      const text = line.slice(5);
      const id = /^\\d+$/.test(text) ? Number(text) : NaN;
      messages.push(completeTask(tasks, id) ? 'Completed.' : 'Task not found.');
    } else if (line === 'LIST') {
      messages.push(formatTasks(tasks));
    } else if (line === 'SAVE') {
      try { saveTasks(path, tasks); messages.push('Saved.'); }
      catch (error) { messages.push('Could not save.'); }
    } else if (line === 'LOAD') {
      try { tasks = loadTasks(path); messages.push('Loaded.'); }
      catch (error) { messages.push('Could not load.'); }
    } else if (line === 'QUIT') {
      break;
    } else {
      messages.push('Unknown command.');
    }
  }
  return messages.join('\\n');
}
"""
    projects = [
        lesson("task-model", "Moon Tasks · add and complete",
               "The final project is a local task organizer, built in four checkpoints. Start with the data model: "
               "an array of objects shaped {id, title, done}. This module should not print or access files.\n\n"
               "addTask validates a trimmed title, chooses an ID one greater than the largest current ID, "
               "then pushes a new task. An invalid title returns null without changing the array.\n\n"
               "completeTask searches by ID and updates only that task. Returning a boolean tells the caller "
               "whether anything was found. Keeping output and persistence outside the model makes testing simple.",
               [example("const tasks = [{id:1,title:'Read',done:false}];\n"
                        "console.log(tasks.find(task => task.id === 1).title);", "Read\n",
                        "find retrieves one task by identity, not its array position."),
                example("const tasks = [{id:3},{id:8}];\n"
                        "console.log(tasks.reduce((largest, task) => Math.max(largest,task.id),0) + 1);",
                        "9\n", "IDs come from the largest current ID, not array length.")],
               "Validate before push. Calling trim on a title should not mutate other tasks.",
               "Implement addTask(tasks, title): trim title, reject blank or over-80-character titles with null, "
               "otherwise append and return {id: max current ID + 1 (1 if empty), title: trimmed, done: false}. "
               "Implement completeTask(tasks, id): set a matching task's done to true and return true, else false. "
               "Titles are strings; IDs are numbers. Keep exports.",
               "function addTask(tasks, title) { return null; }\n"
               "function completeTask(tasks, id) { return false; }\n"
               "module.exports = {addTask, completeTask};\n", model,
               behavior("const tasks = [];\nassert.equal(learner.addTask(tasks,'  '),null);\n"
                        "assert.equal(learner.addTask(tasks,'x'.repeat(81)),null); assert.equal(tasks.length,0);\n"
                        "assert.deepEqual(learner.addTask(tasks,' Read '),{id:1,title:'Read',done:false});\n"
                        "tasks.push({id:9,title:'Code',done:false});\nassert.equal(learner.addTask(tasks,'Test').id,10);\n"
                        "assert.equal(learner.completeTask(tasks,9),true); assert.equal(tasks[1].done,true);\n"
                        "assert.equal(tasks[0].done,false); assert.equal(learner.completeTask(tasks,999),false);\n"
                        "assert.equal(learner.completeTask(tasks,9),true);"),
               ["Validate the trimmed title before adding anything.", "Find the largest ID with reduce, then add one.",
                "Use find for completion; update only the found task and return a boolean."],
               "The model handles IDs and invalid additions without tying itself to a user interface.",
               "Moon Tasks · 1 / 4"),
        lesson("task-list", "Moon Tasks · format the list",
               "Formatting turns a task model into text without changing its state. "
               "Use [x] for completed tasks and [ ] for open tasks. The title follows the ID and marker.\n\n"
               "map can build one line per task; join('\\n') combines lines without adding a final newline. "
               "An empty list needs its own friendly message rather than an empty screen.\n\n"
               "The final command loop will decide when to print this result. This function returns text only.",
               [example("const task = {id:2,title:'Code',done:true};\n"
                        "console.log(`${task.id}. [${task.done ? 'x' : ' '}] ${task.title}`);", "2. [x] Code\n",
                        "The marker contains exactly one x or one space."),
                example("console.log(['one','two'].join('\\n'));", "one\ntwo\n",
                        "join inserts a newline between items, while console.log adds the final printed newline.")],
               "Do not sort or mutate the input. Preserve order and spaces inside the status marker.",
               "Implement formatTasks(tasks): return 'No tasks.' for an empty array; otherwise return one line "
               "per task as 'ID. [x] TITLE' or 'ID. [ ] TITLE', joined by newlines with no trailing newline. Keep exports.",
               "function formatTasks(tasks) { return ''; }\nmodule.exports = {formatTasks};\n", formatting,
               behavior("assert.equal(learner.formatTasks([]),'No tasks.');\n"
                        "const tasks = [{id:2,title:'Code',done:true},{id:1,title:'Read',done:false}];\n"
                        "assert.equal(learner.formatTasks(tasks),'2. [x] Code\\n1. [ ] Read');\n"
                        "assert.equal(tasks[0].id,2); assert.equal(tasks[1].done,false);"),
               ["Handle the empty array first.", "Map tasks to template-literal lines.",
                "join('\\n') inserts separators without a trailing newline."],
               "The list formatter is reusable and leaves the task model untouched.", "Moon Tasks · 2 / 4"),
        lesson("task-storage", "Moon Tasks · validate before loading",
               "Files can contain malformed JSON or the wrong shape. Parsing is only the first step: "
               "check that the result is an array and that every task has a unique positive safe-integer ID, "
               "a nonblank title of at most 80 characters, and a boolean done value.\n\n"
               "A Set records IDs already seen. The supplied validTasks helper implements this contract. "
               "Use it before saving and after loading. Throw on failure so the caller can keep its old state.\n\n"
               "writeFileSync replaces an existing file directly; this simple project is not crash-safe or "
               "a multi-writer database. Back up files you care about. The final CLI catches storage errors.",
               [example("const seen = new Set();\nseen.add(3);\nconsole.log(seen.has(3));\nconsole.log(seen.has(4));",
                        "true\nfalse\n", "A Set makes repeated IDs easy to detect."),
                example("console.log(Number.isSafeInteger(3));\nconsole.log(typeof false);", "true\nboolean\n",
                        "Type and range checks describe the data contract.")],
               "Validate before overwriting a file. Never silently accept a malformed list as real progress.",
               "The validTasks helper is provided. Implement saveTasks(path, tasks): reject invalid tasks by "
               "throwing, otherwise write their JSON as UTF-8. Implement loadTasks(path): read and parse JSON, "
               "validate it, throw if invalid, otherwise return the array. Let filesystem errors propagate. Keep exports.",
               storage[:storage.index("function saveTasks")] +
               "function saveTasks(path, tasks) { /* Validate, then write. */ }\n"
               "function loadTasks(path) { /* Read, parse, validate, return. */ }\n"
               "module.exports = {validTasks, saveTasks, loadTasks};\n", storage,
               behavior("const fs = require('node:fs'); const tasks = [{id:1,title:'Read',done:false}];\n"
                        "learner.saveTasks('tasks.json', tasks); assert.deepEqual(learner.loadTasks('tasks.json'), tasks);\n"
                        "assert.throws(() => learner.saveTasks('tasks.json',[{id:0,title:'bad',done:false}]));\n"
                        "assert.deepEqual(learner.loadTasks('tasks.json'),tasks);\n"
                        "for (const value of [null,{},[{id:1,title:'',done:false}],"
                        "[{id:1,title:'A',done:false},{id:1,title:'B',done:true}]]) {\n"
                        " fs.writeFileSync('bad.json',JSON.stringify(value)); assert.throws(() => learner.loadTasks('bad.json'));\n"
                        "}\nfs.writeFileSync('bad.json','{bad'); assert.throws(() => learner.loadTasks('bad.json'));\n"
                        "assert.throws(() => learner.loadTasks('missing.json'));"),
               ["Use validTasks before saving and after parsing.", "Use JSON.stringify and JSON.parse with UTF-8 file operations.",
                "Throw new Error('Invalid task list') for invalid data; do not catch and swallow failures here."],
               "Invalid data is rejected before the app replaces its current model.", "Moon Tasks · 3 / 4"),
        lesson("task-cli", "Moon Tasks · your own command-line app",
               "The final checkpoint connects your model, formatting, and storage modules. Companion .cjs files "
               "contain the earlier reference helpers and are included when you export this project as a ZIP.\n\n"
               "The run function processes supplied commands and returns output text. Only the guarded main block "
               "reads standard input and prints. SAVE and LOAD use the caller's path; the standalone app defaults "
               "to moon-tasks.json in its working directory. Supply a different path after the filename when launching.\n\n"
               "Assign tasks = loadTasks(path) only after loading succeeds. A failed LOAD must leave existing tasks "
               "alone. Exports contain your current editor text plus reference companions, not earlier draft customizations. "
               "Extract everything and run node moon_tasks.cjs < commands.txt (Command Prompt or a Unix shell). "
               "In PowerShell: Get-Content commands.txt | node .\\moon_tasks.cjs.",
               [example("for (const line of ['ADD Read','LIST','QUIT']) {\n"
                        "  if (line === 'QUIT') break;\n  console.log(line);\n}", "ADD Read\nLIST\n",
                        "QUIT stops processing; later commands must not run."),
                example("const input = 'ADD Read\\nLIST\\n';\n"
                        "console.log(input.split(/\\r?\\n/).filter(line => line.trim()).length);", "2\n",
                        "Split accepts both Windows and Unix line endings; blank lines can be ignored.")],
               "Do not parse DONE with parseInt alone: it accepts partial input such as 1oops. "
               "Only accept a whole sequence of digits. Keep failed loads from replacing current tasks.",
               "Implement run(input, path). Begin with []. Process trimmed lines, skipping blanks: ADD TITLE "
               "calls addTask and emits 'Added ID' or 'Invalid title.'; DONE ID accepts digits only, calls "
               "completeTask and emits 'Completed.' or 'Task not found.'; LIST emits formatTasks; SAVE emits "
               "'Saved.' or 'Could not save.'; LOAD replaces tasks only on success and emits 'Loaded.' or "
               "'Could not load.'; QUIT stops. Other commands emit 'Unknown command.'. Return messages joined "
               "by '\\n', with no trailing newline. Keep imports, exports, and the guarded launch.",
               cli_imports + "function run(input, path) {\n  // Process commands and return output text.\n  return '';\n}\n"
               + cli_launch, cli_imports + cli_body + cli_launch,
               behavior("assert.equal(learner.run('LIST\\nQUIT\\nADD No','one.json'),'No tasks.');\n"
                        "assert.equal(learner.run('ADD Read\\nADD Code\\nDONE 1\\nLIST\\nSAVE\\nQUIT','one.json'),"
                        "'Added 1\\nAdded 2\\nCompleted.\\n1. [x] Read\\n2. [ ] Code\\nSaved.');\n"
                        "assert.equal(learner.run('LOAD\\nLIST','one.json'),"
                        "'Loaded.\\n1. [x] Read\\n2. [ ] Code');\n"
                        "assert.equal(learner.run('ADD Keep\\nLOAD\\nDONE 1oops\\nLIST\\nWHAT','missing.json'),"
                        "'Added 1\\nCould not load.\\nTask not found.\\n1. [ ] Keep\\nUnknown command.');\n"
                        "assert.equal(learner.run(' \\r\\nADD ' + 'x'.repeat(81) + '\\r\\nQUIT','other.json'), 'Invalid title.');"),
               ["Start with an empty task list and an output-message array; iterate over input lines.",
                "Use the companion helpers and wrap SAVE/LOAD in try/catch. Validate DONE with /^\\d+$/.",
                "Only replace tasks after a successful load; break on QUIT and join messages with '\\n'."],
               "Your exported app connects reusable, tested helpers into a persistent local command-line organizer.",
               "Moon Tasks · 4 / 4"),
    ]
    for item in projects:
        item["exercise"]["export_name"] = {
            "task-model": "model.cjs", "task-list": "format.cjs",
            "task-storage": "storage.cjs", "task-cli": "moon_tasks.cjs",
        }[item["id"]]
    projects[-1]["exercise"]["companion_files"] = {
        "model.cjs": model, "format.cjs": formatting, "storage.cjs": storage,
        "README.txt": "Moon Tasks (Node.js 20+)\nExtract every file together.\n"
                      "Run: node moon_tasks.cjs [save-file-path]\n"
                      "Supply commands on stdin, then end input (Ctrl+D on Unix; Ctrl+Z then Enter on Windows).\n"
                      "Commands: ADD title, DONE id, LIST, SAVE, LOAD, QUIT.\n"
                      "For a saved command script: node moon_tasks.cjs < commands.txt (cmd.exe or Unix shell).\n"
                      "PowerShell: Get-Content commands.txt | node .\\moon_tasks.cjs\n"
                      "Input is buffered until end-of-input; this is not an interactive prompt.\n"
                      "SAVE overwrites its target; keep backups of files you care about.\n",
    }
    levels = []
    for id, title, description, lessons in [
        ("first-lines", "Your first JavaScript", "Messages, named values, arithmetic, and text.", first),
        ("decisions", "Choices and repetition", "Validate input and trace loops step by step.", decisions),
        ("collections", "Functions and collections", "Reusable logic, arrays, objects, and transformations.", collections),
        ("local-data", "Working with local data", "JSON, failures, files, and CommonJS modules.", data),
        ("reusable-code", "Callbacks and async work", "Functions as values, promises, await, and independent state.", reusable),
        ("moon-tasks", "Build Moon Tasks", "Four checkpoints for a validated, persistent local organizer.", projects),
    ]:
        levels.append(dict(id=id, title=title, description=description, lessons=lessons))
    return dict(id="javascript", title="JavaScript", language="javascript", symbol="JS", order=8,
                description="Learn JavaScript locally, from console messages to async functions and a persistent task app.",
                outcome="Build Moon Tasks, an exportable Node.js command-line organizer with JSON storage.",
                levels=levels)


if __name__ == "__main__":
    directory = ROOT / "data/lessons/javascript"
    directory.mkdir(exist_ok=True)
    (directory / "course.json").write_text(json.dumps(catalog(), indent=2, ensure_ascii=False) + "\n",
                                         encoding="utf-8")
    (directory / "weekly.json").write_text(
        json.dumps(dict(templates=[dict(lesson="for-loops", generator="range_sum")]), indent=2) + "\n",
        encoding="utf-8")
