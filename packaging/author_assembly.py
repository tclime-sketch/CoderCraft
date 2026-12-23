#!/usr/bin/env python3
"""Reproduce the curated NASM x86-64 curriculum (24 lessons, six levels)."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core.runners.assembly import ABI_HEADER, CALLER


def source(body, extra=""):
    return ABI_HEADER + "global solve\nsection .text\nsolve:\n" + body + "\n" + extra


def example(body, result, note, extra=""):
    return dict(code=source(body, extra), output=f"{result}\n", annotation=note)


def lesson(id, title, theory, examples, mistakes, task, body, cases, hints, why, extra="",
           project=""):
    assertions = "\n".join(f"assert(solve({a}, {b}) == ({answer}));" for a, b, answer in cases)
    return dict(id=id, title=title, minutes=8, theory=theory, examples=examples,
                mistakes=mistakes, project=project,
                exercise=dict(
                    task=task + " Implement the exported solve(a, b) function; return its signed 64-bit "
                    "answer in RAX. Keep the ABI header and use ARG_A/ARG_B for inputs. The checker calls "
                    "your machine code directly; it does not expect you to print.",
                    starter=source("    ; Replace this placeholder with your instructions.\n    mov rax, -999\n    ret", extra),
                    solution=source(body, extra), tests=[dict(assertions=assertions, stdout="")],
                    rules=[], hints=hints, why=why))


def catalog():
    basics = [
        lesson("return-value", "A register and a return",
               "Assembly describes instructions close to the processor. This course uses NASM syntax on "
               "x86-64 Linux or Windows. Install NASM and 64-bit GCC separately; MinGW-w64 supplies GCC on Windows.\n\n"
               "You write a function, not an operating-system entry point. A small C caller prints the signed "
               "64-bit result from RAX. mov rax, 7 puts the number 7 into that register; ret returns to the caller. "
               "global solve exposes the function name and section .text marks executable instructions.\n\n"
               "Examples run without input, so the caller supplies a = 0 and b = 0. Exercise checks call solve "
               "with several inputs. Lines beginning with ; are comments. The supplied ABI header is explained next.",
               [example("    mov rax, 7\n    ret", 7, "mov selects a result; ret hands it back to the C caller."),
                example("    mov rax, 12\n    ret", 12, "Changing the immediate constant changes the returned value.")],
               "Leaving out ret runs into unrelated memory. Return through the caller rather than invoking an OS syscall.",
               "Return the constant 42, ignoring a and b.", "    mov rax, 42\n    ret",
               [(0,0,42),(8,9,42)], ["Write to RAX.", "Use mov rax, 42.", "Finish with ret."],
               "A complete function now hands a known result back to its caller."),
        lesson("arguments", "Meet the two calling conventions",
               "An ABI is the agreement between compiled functions: where arguments arrive, where results go, "
               "and which registers must be preserved. Linux SysV puts the first two integer arguments in RDI "
               "and RSI. Windows x64 puts them in RCX and RDX. Both return this course's integer result in RAX.\n\n"
               "The visible %ifidn header tests NASM's output format. ARG_A and ARG_B expand to the correct "
               "registers for the chosen platform. These are assembler macros, not CPU instructions.\n\n"
               "Do not hard-code Linux register choices in a cross-platform function. The caller handles console "
               "I/O; your function only computes a result. We will use volatile scratch registers R10 and R11.",
               [example("    mov rax, ARG_A\n    ret", 0, "With no example input, ARG_A contains zero."),
                example("    mov rax, ARG_B\n    add rax, 3\n    ret", 3, "The same source assembles for either ABI.")],
               "RCX is not the first argument on Linux; RDI is not the first on Windows. Do not mix 32-bit and 64-bit names.",
               "Return b unchanged.", "    mov rax, ARG_B\n    ret", [(5,9,9),(-2,-7,-7),(4,0,0)],
               ["ARG_B names the second input register.", "Copy it into RAX.", "Return without changing the value."],
               "The same function now reads its argument correctly on both platforms."),
        lesson("add", "Add without losing an input",
               "NASM's usual operand order is destination, source. add rax, ARG_B changes RAX into its old value "
               "plus ARG_B. It does not create a new destination automatically.\n\n"
               "First copy a into RAX, then add b. Trace a = 3 and b = 4: RAX becomes 3, then 7. "
               "The argument registers remain available for other work.\n\n"
               "A 64-bit register has a fixed width. This course uses small signed inputs, and tasks specify "
               "bounds when an operation could overflow. Do not assume arbitrary-precision arithmetic.",
               [example("    mov rax, 3\n    add rax, 4\n    ret", 7, "add updates its destination in place."),
                example("    mov rax, -2\n    add rax, 5\n    ret", 3, "Signed values can be added in the same register.")],
               "add rax, ARG_B uses the old RAX; initialize RAX before adding.",
               "Return a + b. Inputs are between -1000 and 1000.",
               "    mov rax, ARG_A\n    add rax, ARG_B\n    ret",
               [(3,4,7),(-8,3,-5),(0,0,0)], ["Copy a into RAX.", "Add b to RAX.", "Do not print; ret returns the sum."],
               "The result depends on both supplied inputs, not a printed sample."),
        lesson("subtract", "Subtract and negate",
               "sub destination, source replaces destination with destination minus source. Order matters: "
               "a - b is generally not b - a. neg rax changes the sign of a value in RAX.\n\n"
               "Write a quick trace before coding: a = 10, b = 3 should give 7 for a - b. For a = 3, b = 10 "
               "the answer is -7. These two cases expose a reversed subtraction.\n\n"
               "Use the full 64-bit register names in this course. Writing EAX clears the upper half of RAX, "
               "which is different from sign-extending a negative 32-bit result.",
               [example("    mov rax, 10\n    sub rax, 3\n    ret", 7, "The left operand is the value being reduced."),
                example("    mov rax, 4\n    neg rax\n    ret", -4, "neg replaces a number with its opposite.")],
               "Swapping operands reverses the sign. Keep calculations within the stated small input range.",
               "Return b - a for inputs between -1000 and 1000.",
               "    mov rax, ARG_B\n    sub rax, ARG_A\n    ret",
               [(3,10,7),(10,3,-7),(-5,2,7)], ["Start from b.", "Subtract a.", "Use 64-bit RAX and finish with ret."],
               "Operand order now matches the requested subtraction."),
    ]
    arithmetic = [
        lesson("multiply", "Multiply signed values",
               "The two-operand imul form multiplies its destination by its source, retaining the low 64 bits. "
               "For the small values in this course, the signed result fits and is exact.\n\n"
               "mov rax, a followed by imul rax, b computes a * b. A negative times a positive is negative; "
               "two negatives produce a positive. Test signs, not just one positive example.",
               [example("    mov rax, 6\n    imul rax, 7\n    ret", 42, "A two-operand multiply updates RAX."),
                example("    mov rax, -3\n    imul rax, 4\n    ret", -12, "imul supports signed arithmetic.")],
               "This lesson uses two-operand imul, not the one-operand form that also writes RDX.",
               "Return a * b. Inputs are between -1000 and 1000.",
               "    mov rax, ARG_A\n    imul rax, ARG_B\n    ret",
               [(6,7,42),(-3,4,-12),(-2,-5,10),(0,8,0)],
               ["Copy a to RAX.", "Multiply RAX by b with imul.", "Return the signed result."],
               "Multiplication handles positive, negative, and zero inputs."),
        lesson("division", "Prepare a signed division",
               "Signed idiv divides the combined RDX:RAX dividend by its operand. cqo sign-extends RAX into "
               "RDX:RAX. The quotient returns in RAX and the remainder in RDX. Integer division truncates toward zero.\n\n"
               "On Windows, ARG_B expands to RDX. cqo overwrites RDX, so save b in R10 before running cqo. "
               "That register is a volatile scratch register on both supported ABIs.\n\n"
               "Never divide by zero. The task defines an explicit fallback for that case; other inputs are small "
               "enough to avoid the minimum-integer divided by -1 overflow case.",
               [example("    mov r10, 3\n    mov rax, 10\n    cqo\n    idiv r10\n    ret", 3,
                        "A divisor in R10 survives cqo."),
                example("    mov r10, 3\n    mov rax, -10\n    cqo\n    idiv r10\n    ret", -3,
                        "The signed quotient truncates toward zero.")],
               "Do not clear RDX for a negative dividend. Do not use ARG_B after cqo without saving it first.",
               "Return a / b, truncated toward zero; return 0 when b is 0. Inputs are between -1000 and 1000.",
               "    mov r10, ARG_B\n    mov rax, ARG_A\n    test r10, r10\n    jz .zero\n"
               "    cqo\n    idiv r10\n    ret\n.zero:\n    xor rax, rax\n    ret",
               [(10,3,3),(-10,3,-3),(10,-3,-3),(4,0,0)],
               ["Save b into R10 before cqo.", "Test for zero before dividing.", "Load a into RAX, cqo, then idiv r10."],
               "The ABI-specific input registers no longer interfere with signed division."),
        lesson("remainder", "Find what is left over",
               "idiv produces two results: the quotient in RAX and the remainder in RDX. To return the remainder "
               "from solve, copy RDX into RAX before ret.\n\n"
               "For 12 divided by 5, quotient = 2 and remainder = 2. For -12 divided by 5, the remainder is -2, "
               "following the dividend's sign. This differs from always-positive modulo in some languages.\n\n"
               "As in the previous lesson, save the divisor before cqo and guard against zero.",
               [example("    mov r10, 5\n    mov rax, 12\n    cqo\n    idiv r10\n    mov rax, rdx\n    ret", 2,
                        "The remainder must be moved into the ABI return register."),
                example("    mov r10, 5\n    mov rax, -12\n    cqo\n    idiv r10\n    mov rax, rdx\n    ret", -2,
                        "Signed remainder follows the dividend.")],
               "Returning immediately after idiv returns the quotient, not the remainder.",
               "Return the signed remainder of a / b; return 0 for b = 0. Inputs are between -1000 and 1000.",
               "    mov r10, ARG_B\n    mov rax, ARG_A\n    test r10, r10\n    jz .zero\n"
               "    cqo\n    idiv r10\n    mov rax, rdx\n    ret\n.zero:\n    xor rax, rax\n    ret",
               [(12,5,2),(-12,5,-2),(10,5,0),(3,0,0)],
               ["Use the same guarded division setup.", "idiv leaves the remainder in RDX.", "Copy RDX to RAX before ret."],
               "The helper returns the remainder rather than the quotient."),
        lesson("lea", "Calculate a scaled expression",
               "lea loads an effective address expression without reading memory. In arithmetic contexts, "
               "lea rax, [r10 + r10*2] computes three times R10. The brackets describe a calculation here, "
               "not a load from that address.\n\n"
               "Address expressions support scale factors 1, 2, 4, and 8. They do not support arbitrary multiplication "
               "or subtraction of a register; use ordinary instructions for other operations.\n\n"
               "This use of lea is an optimization/toolbox lesson, not a reason to make clear code obscure.",
               [example("    mov r10, 5\n    lea rax, [r10 + r10*2]\n    ret", 15,
                        "LEA calculates the expression; it does not dereference address 15."),
                example("    mov r10, 4\n    lea rax, [r10*8 + 1]\n    ret", 33,
                        "A valid scale and constant offset fit in one address expression.")],
               "mov rax, [r10] reads memory; lea rax, [r10] only copies the computed address.",
               "Return 3*a + b for inputs between -100 and 100.",
               "    mov r10, ARG_A\n    lea rax, [r10 + r10*2]\n    add rax, ARG_B\n    ret",
               [(4,2,14),(-3,5,-4),(0,7,7)],
               ["Copy a into a scratch register.", "Calculate three times it with LEA or IMUL.",
                "Add b and return."], "A scaled expression computes a result without accessing memory."),
    ]
    branches = [
        lesson("maximum", "Compare signed values",
               "cmp a, b sets condition flags as if subtracting b from a, without storing the subtraction. "
               "Conditional jumps inspect those flags. For signed inputs, jge means greater than or equal; "
               "unsigned comparisons use different jumps.\n\n"
               "A local label begins with a dot. Keep labels inside this function and always ensure every path "
               "reaches ret. The flags describe the most recent flag-writing instruction, so jump directly after cmp.",
               [example("    mov rax, 3\n    cmp rax, 5\n    jge .done\n    mov rax, 5\n.done:\n    ret",
                        5, "The false comparison selects the larger value."),
                example("    mov rax, -2\n    cmp rax, -5\n    jge .done\n    mov rax, -5\n.done:\n    ret",
                        -2, "Signed comparisons order negative values correctly.")],
               "Unsigned ja/jb do not implement signed maximum for negative inputs.",
               "Return the larger of a and b.", "    mov rax, ARG_A\n    cmp rax, ARG_B\n"
               "    jge .done\n    mov rax, ARG_B\n.done:\n    ret",
               [(3,8,8),(-2,-7,-2),(5,5,5)],
               ["Initialize the answer with a.", "Compare a with b using signed condition flags.",
                "Replace it with b only when b is larger."], "The branch handles equality and negative values."),
        lesson("absolute", "Branch around a negation",
               "test rax, rax updates flags based on the bits already in RAX without changing the value. "
               "For a small signed input, jge after this test means nonnegative. Negate only a negative value.\n\n"
               "An absolute-value function needs a bound: the most negative signed 64-bit value has no positive "
               "counterpart in a signed 64-bit register. This task avoids that value explicitly.",
               [example("    mov rax, -9\n    test rax, rax\n    jge .done\n    neg rax\n.done:\n    ret", 9,
                        "Only the negative path needs NEG."),
                example("    xor rax, rax\n    test rax, rax\n    jge .done\n    neg rax\n.done:\n    ret", 0,
                        "Zero already has the desired result.")],
               "Do not negate positive values. Do not assume signed minimum has a representable absolute value.",
               "Return the absolute value of a; b is unused. a is between -1000 and 1000.",
               "    mov rax, ARG_A\n    test rax, rax\n    jge .done\n    neg rax\n.done:\n    ret",
               [(-8,0,8),(5,0,5),(0,0,0)], ["Copy a to RAX.", "Skip neg when it is already nonnegative.",
                                               "Return through the shared .done label."],
               "Both signs reach the same nonnegative result."),
        lesson("clamp", "Bound a score",
               "Clamping restricts a value to an interval: below the minimum becomes the minimum; above the "
               "maximum becomes the maximum; everything inside stays unchanged.\n\n"
               "For a 0–100 score, there are three paths. Test -1, 0, 40, 100, and 101 to cover the boundaries. "
               "A jump condition should include equality only where the desired behavior requires it.",
               [example("    mov rax, 120\n    cmp rax, 100\n    jle .done\n    mov rax, 100\n.done:\n    ret", 100,
                        "An upper clamp leaves valid smaller values alone."),
                example("    mov rax, -3\n    test rax, rax\n    jge .done\n    xor rax, rax\n.done:\n    ret", 0,
                        "A lower clamp selects zero for a negative value.")],
               "Use signed comparisons on a signed score. Do not turn every valid score into 100.",
               "Return a clamped to 0–100 inclusive; b is unused.",
               "    mov rax, ARG_A\n    test rax, rax\n    jl .zero\n    cmp rax, 100\n"
               "    jle .done\n    mov rax, 100\n.done:\n    ret\n.zero:\n    xor rax, rax\n    ret",
               [(-1,0,0),(0,0,0),(43,0,43),(100,0,100),(101,0,100)],
               ["Handle negative values first.", "Then check whether the value is over 100.",
                "Return the original value when both checks allow it."], "All three intervals produce the documented result."),
        lesson("conditional-move", "Select without another branch",
               "cmovg copies its source into its destination only if signed comparison flags indicate greater. "
               "Unlike a jump, execution continues at the next instruction either way.\n\n"
               "Initialize the destination with one candidate, compare, then conditionally copy the other. "
               "The flags still come from cmp; do not overwrite them with arithmetic before cmov.\n\n"
               "Conditional moves are one tool, not automatically faster in every context. Favor a clear contract.",
               [example("    mov rax, 3\n    mov r10, 7\n    cmp rax, r10\n    cmovg rax, r10\n    ret", 3,
                        "The move happens only if the initial RAX is greater."),
                example("    mov rax, -1\n    mov r10, -5\n    cmp rax, r10\n    cmovg rax, r10\n    ret", -5,
                        "CMOVG uses signed order.")],
               "cmov cannot take an immediate constant source. Put a constant in a register first.",
               "Return the smaller of a and b.", "    mov rax, ARG_A\n    cmp rax, ARG_B\n"
               "    cmovg rax, ARG_B\n    ret", [(3,7,3),(-1,-5,-5),(4,4,4)],
               ["Start with a.", "Compare against b.", "Use CMOVG or a signed branch to select b when a is greater."],
               "A conditional result is selected without changing the function contract."),
    ]
    repetition = [
        lesson("counted-loop", "Accumulate a series",
               "A loop needs a counter, a stopping test, and an update. For the sum 1 through n, begin total at "
               "zero and counter at 1. Add the counter, increase it, and repeat while it is at most n.\n\n"
               "Treat n = 0 explicitly: no positive terms are added. This task defines the same result for "
               "negative n. Avoid loop instructions that silently use RCX when RCX may still hold Windows input.",
               [example("    xor rax, rax\n    mov r10, 1\n.again:\n    add rax, r10\n"
                        "    inc r10\n    cmp r10, 3\n    jle .again\n    ret", 6,
                        "The loop visits 1, 2, and 3."),
                example("    xor rax, rax\n    ret", 0, "An empty sum has result zero.")],
               "A do-first loop without a guard incorrectly adds a term for n = 0.",
               "Return 1 + ... + a for a between -5 and 80; return 0 for a <= 0. b is unused.",
               "    xor rax, rax\n    mov r11, ARG_A\n    test r11, r11\n    jle .done\n"
               "    mov r10, 1\n.again:\n    add rax, r10\n    inc r10\n    cmp r10, r11\n"
               "    jle .again\n.done:\n    ret", [(0,0,0),(-3,0,0),(4,0,10),(80,0,3240)],
               ["Keep n in R11 and total in RAX.", "Skip the body when n <= 0.",
                "Increment a counter and loop only while it is <= n."], "The loop terminates with the correct accumulated sum."),
        lesson("factorial", "Multiply in a loop",
               "Factorial multiplies the positive integers up to n. Unlike a sum, its accumulator starts at 1. "
               "The empty product for n = 0 is 1, which makes the boundary natural.\n\n"
               "This exercise limits n to 0–10 so the signed result fits comfortably. Larger factorials quickly "
               "overflow fixed-width registers. Read the bound before choosing your arithmetic model.",
               [example("    mov rax, 1\n    mov r10, 1\n.again:\n    imul rax, r10\n"
                        "    inc r10\n    cmp r10, 4\n    jle .again\n    ret", 24,
                        "The accumulator multiplies 1, 2, 3, and 4."),
                example("    mov rax, 1\n    ret", 1, "The product of zero factors is one.")],
               "Starting at zero makes every product zero. Keep the loop bound within the stated range.",
               "Return factorial(a) for a from 0 to 10; b is unused.",
               "    mov r11, ARG_A\n    mov rax, 1\n    mov r10, 1\n.again:\n"
               "    cmp r10, r11\n    jg .done\n    imul rax, r10\n    inc r10\n"
               "    jmp .again\n.done:\n    ret", [(0,0,1),(1,0,1),(5,0,120),(10,0,3628800)],
               ["Initialize RAX to one.", "Multiply by counters from 1 through a.", "Check the bound before each multiplication."],
               "A multiplicative accumulator handles the empty case correctly."),
        lesson("static-memory", "Read a qword from data",
               "section .rodata holds read-only data on Linux; section .rdata is the corresponding Windows "
               "section. The supplied format conditional chooses one. dq defines 8-byte values.\n\n"
               "mov rax, [rel table] loads a qword from memory. lea r10, [rel table] calculates its address instead. "
               "RIP-relative addressing keeps a static data reference usable when the program is relocated.\n\n"
               "Only access the labels defined in the program, not guessed addresses.",
               [example("    mov rax, [rel value]\n    ret", 17, "The brackets request a memory read.",
                        "%ifidn __OUTPUT_FORMAT__,win64\nsection .rdata\n%else\nsection .rodata\n%endif\nvalue: dq 17"),
                example("    lea r10, [rel value]\n    mov rax, [r10]\n    ret", -4,
                        "LEA forms an address; MOV then reads the value.",
                        "%ifidn __OUTPUT_FORMAT__,win64\nsection .rdata\n%else\nsection .rodata\n%endif\nvalue: dq -4")],
               "Reading a guessed or invalid address can crash the process. Do not return an address instead of its contents.",
               "Read the supplied qword base_value and return it plus a. b is unused.",
               "    mov rax, [rel base_value]\n    add rax, ARG_A\n    ret",
               [(0,0,25),(7,0,32),(-5,0,20)],
               ["The supplied data label is base_value.", "Load its contents using [rel base_value].",
                "Add a to the loaded value."], "A defined static memory value participates in the calculation.",
               extra="%ifidn __OUTPUT_FORMAT__,win64\nsection .rdata\n%else\nsection .rodata\n%endif\nbase_value: dq 25"),
        lesson("table-index", "Check an index before loading",
               "A qword occupies eight bytes. After loading a table address into R10, [r10 + index*8] selects "
               "one element. Always check the index before the load, not afterward.\n\n"
               "This table has four elements, with valid indices 0 through 3. Negative values and 4 or above "
               "must take the fallback path. The checker tests both ends and invalid indices.\n\n"
               "Assembly has no automatic array bounds check. You implement the contract explicitly.",
               [example("    lea r10, [rel table]\n    mov rax, [r10 + 8]\n    ret", 20,
                        "An offset of eight bytes selects the second qword.",
                        "%ifidn __OUTPUT_FORMAT__,win64\nsection .rdata\n%else\nsection .rodata\n%endif\ntable: dq 10, 20, 30, 40"),
                example("    mov rax, -1\n    ret", -1, "A sentinel represents an invalid index without a memory access.")],
               "The last valid index is 3, not 4. Check negative values before using a scaled address.",
               "Return table[a] for a = 0..3, else -1. The supplied table is [10, 20, 30, 40]; b is unused.",
               "    mov r11, ARG_A\n    mov rax, -1\n    test r11, r11\n    jl .done\n"
               "    cmp r11, 3\n    jg .done\n    lea r10, [rel table]\n"
               "    mov rax, [r10 + r11*8]\n.done:\n    ret",
               [(0,0,10),(3,0,40),(-1,0,-1),(4,0,-1)],
               ["Reject a < 0 and a > 3 before loading.", "Get the table address with LEA.",
                "Use an eight-byte scale for qwords."], "Both valid and invalid indices have defined behavior.",
               extra="%ifidn __OUTPUT_FORMAT__,win64\nsection .rdata\n%else\nsection .rodata\n%endif\ntable: dq 10, 20, 30, 40"),
    ]
    machine = [
        lesson("bit-mask", "Select bits with AND",
               "and combines bits: a result bit is 1 only when both inputs have that bit set. A mask selects "
               "which bits to keep. For example, and rax, 15 keeps only the low four bits.\n\n"
               "This is ordinary bit manipulation, not encryption. A permissions field or small hardware flag "
               "can be inspected without treating the whole number as one indivisible value.",
               [example("    mov rax, 29\n    and rax, 15\n    ret", 13, "29 = 16 + 13, so its low four bits hold 13."),
                example("    mov rax, 8\n    and rax, 1\n    ret", 0, "Mask 1 selects only the lowest bit.")],
               "AND is not signed arithmetic division. Check the bit positions you intend to retain.",
               "Return a with only its low four bits kept (a AND 15). b is unused; a is nonnegative.",
               "    mov rax, ARG_A\n    and rax, 15\n    ret", [(29,0,13),(16,0,0),(15,0,15),(0,0,0)],
               ["Copy a to RAX.", "Use AND with mask 15.", "Return the masked value."],
               "A mask retains exactly the requested bit field."),
        lesson("shifts", "Scale a bounded integer by shifting",
               "shl shifts bits left, inserting zeros at the low end. For small nonnegative values without "
               "overflow, shifting left by two is multiplication by four. shr shifts right with zeros; sar "
               "preserves the sign bit for signed values.\n\n"
               "CPU variable shifts use CL, which overlaps Windows' first argument register RCX. This lesson "
               "uses an immediate shift count instead, avoiding an unnecessary ABI hazard.",
               [example("    mov rax, 6\n    shl rax, 2\n    ret", 24, "Two left shifts multiply this bounded value by four."),
                example("    mov rax, 20\n    shr rax, 2\n    ret", 5, "A logical right shift divides a nonnegative value by four.")],
               "A shift can discard high bits. Signed right-shift rounding is not identical to IDIV for every negative input.",
               "Return 4*a + b for a and b between 0 and 100.",
               "    mov rax, ARG_A\n    shl rax, 2\n    add rax, ARG_B\n    ret",
               [(6,1,25),(0,7,7),(100,3,403)],
               ["Copy a before changing it.", "Shift left by two.", "Add b after the shift."],
               "A bounded shift expresses scaling without changing the ABI inputs."),
        lesson("local-call", "Call a local helper",
               "call pushes a return address and transfers control to a helper. ret pops that address and "
               "continues after the call. A helper has a contract just like solve.\n\n"
               "Before another call, the stack must be 16-byte aligned; the Windows ABI also reserves 32 bytes "
               "of shadow space. For this simple entry state, sub rsp, 40 satisfies both, and add rsp, 40 restores it.\n\n"
               "Our supplied twice helper takes a number in R10 and returns twice it in RAX. Do not keep values "
               "you still need in registers a callee is allowed to overwrite. This helper is local and does not unwind.",
               [example("    sub rsp, 40\n    mov r10, 3\n    call twice\n    add rsp, 40\n    ret", 6,
                        "The frame is restored before returning to C.",
                        "twice:\n    lea rax, [r10*2]\n    ret"),
                example("    mov r10, 5\n    lea rax, [r10*2]\n    ret", 10,
                        "The helper's computation can also be understood on its own.")],
               "An unmatched stack adjustment breaks RET. Shadow space is not optional for Windows ABI calls.",
               "Using the supplied twice helper, return 2*a. b is unused; a is between -100 and 100.",
               "    sub rsp, 40\n    mov r10, ARG_A\n    call twice\n    add rsp, 40\n    ret",
               [(4,0,8),(-3,0,-6),(0,0,0)],
               ["Reserve 40 bytes before the call.", "Move a to R10, then call twice.",
                "Restore RSP by the same amount before ret."],
               "A correctly balanced local call returns to the original caller.",
               extra="twice:\n    lea rax, [r10*2]\n    ret"),
        lesson("preserved-register", "Preserve a nonvolatile register",
               "Some registers belong to the caller across a call. RBX is nonvolatile on both supported ABIs. "
               "If solve changes RBX, it must save the old value and restore it before returning.\n\n"
               "push rbx subtracts eight bytes from RSP and saves RBX there; pop rbx restores it and balances "
               "the stack. Keep push/pop pairs in reverse order when saving multiple values.\n\n"
               "Using volatile R10/R11 is often simpler for small leaf functions. This lesson shows the discipline "
               "required when choosing a preserved register instead.",
               [example("    push rbx\n    mov rbx, 9\n    mov rax, rbx\n    pop rbx\n    ret", 9,
                        "The result is copied out before the original RBX is restored."),
                example("    push rbx\n    mov rbx, 4\n    add rbx, 2\n    mov rax, rbx\n    pop rbx\n    ret", 6,
                        "A saved register can hold an intermediate value without violating its contract.")],
               "Returning with a changed RBX violates the caller's assumptions even if one printed sample looks right.",
               "Return a + b + 1. If using RBX, preserve it with push/pop. Inputs are between -100 and 100.",
               "    push rbx\n    mov rbx, ARG_A\n    add rbx, ARG_B\n    inc rbx\n"
               "    mov rax, rbx\n    pop rbx\n    ret", [(2,3,6),(-4,1,-2),(0,0,1)],
               ["Save RBX before changing it.", "Compute the sum plus one, then copy to RAX.",
                "Restore RBX and the stack before ret."], "The function produces a result while respecting caller-owned state."),
    ]
    project = [
        lesson("budget-normalize", "Moon Budget · normalize the balance",
               "Moon Budget is a native console calculator built in four checkpoints. The final function receives "
               "a balance and a spending request, returning the remaining balance or a defined error sentinel.\n\n"
               "First normalize a balance to 0–1000. This establishes a clear invariant for later arithmetic. "
               "A balance below zero becomes zero, and one above the cap becomes 1000.\n\n"
               "The C caller is just an I/O bridge; your Assembly owns the calculation.",
               [example("    mov rax, 1200\n    cmp rax, 1000\n    jle .done\n"
                        "    mov rax, 1000\n.done:\n    ret", 1000, "Upper normalization applies a fixed cap."),
                example("    xor rax, rax\n    ret", 0, "The lower normalized endpoint is zero.")],
               "Do not change values already in range. Bound checks should precede later spending arithmetic.",
               "Return a clamped to 0–1000. b is unused.",
               "    mov rax, ARG_A\n    test rax, rax\n    jl .zero\n    cmp rax, 1000\n"
               "    jle .done\n    mov rax, 1000\n.done:\n    ret\n.zero:\n    xor rax, rax\n    ret",
               [(-5,0,0),(50,0,50),(1000,0,1000),(1200,0,1000)],
               ["Reuse the clamp pattern.", "Use 1000 as the upper endpoint.",
                "Preserve every in-range input exactly."], "The project now starts from a valid bounded balance.",
               project="Moon Budget · 1 / 4"),
        lesson("budget-spend", "Moon Budget · reject an overdraft",
               "A spending calculation has two failure cases: a negative request and a request larger than "
               "the balance. For this checkpoint, a is already a valid balance from 0–1000.\n\n"
               "Return -1 for either failure. Otherwise a - b is safe and nonnegative. Checking before subtracting "
               "keeps the normal path simple and avoids treating a negative result as a valid balance.",
               [example("    mov rax, 50\n    sub rax, 20\n    ret", 30, "A valid request leaves a nonnegative balance."),
                example("    mov rax, -1\n    ret", -1, "The sentinel reports a rejected transaction.")],
               "Reject negative spending instead of interpreting it as an accidental deposit.",
               "With a guaranteed in 0–1000, return a-b if 0 <= b <= a; otherwise return -1.",
               "    mov rax, -1\n    test ARG_B, ARG_B\n    jl .done\n    cmp ARG_B, ARG_A\n"
               "    jg .done\n    mov rax, ARG_A\n    sub rax, ARG_B\n.done:\n    ret",
               [(50,20,30),(50,50,0),(10,11,-1),(40,-1,-1)],
               ["Reject b < 0.", "Reject b > a.", "Only subtract on the valid path."],
               "An overdraft and a negative request cannot become normal balances.", project="Moon Budget · 2 / 4"),
        lesson("budget-fee", "Moon Budget · include a transaction fee",
               "A one-unit fee changes the spending contract. A request is affordable only if b + 1 <= a. "
               "A zero spending request still pays that fee in this lesson.\n\n"
               "Keep the original request in a scratch register and add the fee there. Inputs are bounded, so "
               "this addition cannot overflow. Never add to ARG_B and then expect its original value elsewhere.\n\n"
               "At the boundary a = 1, b = 0, the transaction succeeds with balance zero. For a = 0, b = 0 it fails.",
               [example("    mov rax, 50\n    sub rax, 20\n    dec rax\n    ret", 29,
                        "The remaining balance includes the one-unit fee."),
                example("    mov rax, 1\n    sub rax, 0\n    dec rax\n    ret", 0,
                        "Exactly enough for the fee is a valid boundary.")],
               "Comparing b against a without including the fee accepts an unaffordable boundary transaction.",
               "a is in 0–1000 and b in -10–1000. Return a-b-1 when b >= 0 and b+1 <= a; otherwise return -1.",
               "    mov rax, -1\n    mov r10, ARG_B\n    test r10, r10\n    jl .done\n"
               "    inc r10\n    cmp r10, ARG_A\n    jg .done\n    mov rax, ARG_A\n"
               "    sub rax, r10\n.done:\n    ret", [(50,20,29),(1,0,0),(0,0,-1),(10,10,-1),(20,-1,-1)],
               ["Save b and reject negative requests.", "Add one for the fee before comparing.",
                "Subtract the full charge only if it is affordable."],
               "The affordability test and returned balance agree on the fee.", project="Moon Budget · 3 / 4"),
        lesson("budget-app", "Moon Budget · export your native calculator",
               "The final checkpoint combines normalization and fee-aware spending. First clamp a to 0–1000. "
               "Then reject b < 0 or a charge of b + 1 above that normalized balance. Otherwise return the remainder.\n\n"
               "Export source creates a ZIP with your current main.asm, the C caller, and platform-specific build "
               "instructions. Linux assembles ELF64 and links with GCC; Windows assembles Win64 COFF and links "
               "with MinGW-w64 GCC. No Linux syscall numbers are reused on Windows.\n\n"
               "The console app reads two integers, a balance and a spending request, then prints the result. "
               "The temporary-folder and timeout safeguards are not a security sandbox. This project is a calculator, "
               "not a financial ledger; it does not store money or persist data.",
               [example("    mov rax, 1000\n    sub rax, 20\n    dec rax\n    ret", 979,
                        "A capped balance can still pay a valid request and fee."),
                example("    mov rax, -1\n    ret", -1, "An unaffordable charge has an explicit error result.")],
               "Compare against the normalized balance, not the original a. Restore any saved registers and stack space.",
               "For a and b in -10000..10000: clamp a to 0–1000; reject b < 0 or b+1 greater than that balance "
               "with -1. Otherwise return normalizedBalance-b-1.",
               "    mov r10, ARG_A\n    test r10, r10\n    jge .upper\n    xor r10, r10\n.upper:\n"
               "    cmp r10, 1000\n    jle .spend\n    mov r10, 1000\n.spend:\n"
               "    mov rax, -1\n    mov r11, ARG_B\n    test r11, r11\n    jl .done\n"
               "    inc r11\n    cmp r11, r10\n    jg .done\n    mov rax, r10\n    sub rax, r11\n.done:\n    ret",
               [(1200,20,979),(50,20,29),(-5,0,-1),(0,0,-1),(1,0,0),(50,-2,-1),(1000,999,0)],
               ["Normalize a into R10 before handling b.", "Put b+1 into R11 after rejecting negative b.",
                "Return -1 for an unaffordable charge, otherwise subtract it from R10."],
               "Your exported machine-code helper works through a real console caller on both supported ABIs.",
               project="Moon Budget · 4 / 4"),
    ]
    project[-1]["exercise"].update(
        export_name="main.asm",
        companion_files={
            "caller.c": CALLER,
            "README.txt": "Moon Budget — NASM x86-64 + 64-bit GCC\n"
                          "Extract every file together. No administrator access needed for the app.\n\n"
                          "Linux x86-64:\n  nasm -f elf64 main.asm -o main.o\n"
                          "  gcc -m64 -no-pie -Wl,-z,noexecstack caller.c main.o -o moon_budget\n"
                          "  echo '50 20' | ./moon_budget\n\n"
                          "Windows x64 (MinGW-w64 GCC, NASM, both on PATH):\n"
                          "  nasm -f win64 main.asm -o main.obj\n"
                          "  gcc -m64 caller.c main.obj -o moon_budget.exe\n"
                          "  echo 50 20 | .\\moon_budget.exe\n\n"
                          "Result: 29 (50 balance minus 20 spending minus one fee).\n"
                          "Inputs are bounded to -10000..10000; this is a calculator, not a ledger.\n"
                          "ARG_A/ARG_B select SysV or Win64 argument registers. RAX returns the signed result.\n"
                          "No OS syscalls are required. Programs run with your user permissions.\n"})
    levels = []
    for id, title, description, lessons in [
        ("first-instructions", "Your first machine instructions", "Registers, arguments, and operand order.", basics),
        ("arithmetic", "Signed arithmetic", "Multiplication, division, remainders, and scaled expressions.", arithmetic),
        ("decisions", "Flags and decisions", "Signed comparisons, branches, and bounded results.", branches),
        ("loops-memory", "Repetition and memory", "Accumulators, qwords, and checked table indices.", repetition),
        ("machine-contracts", "Bits and calling contracts", "Masks, shifts, helpers, and preserved registers.", machine),
        ("moon-budget", "Build Moon Budget", "Four checkpoints for an exportable native console calculator.", project),
    ]:
        levels.append(dict(id=id, title=title, description=description, lessons=lessons))
    return dict(id="assembly", title="Assembly (x86-64)", language="assembly", symbol="ASM", order=9,
                description="Learn NASM x86-64 with explicit Linux/Windows ABI contracts and local native checks.",
                outcome="Build Moon Budget, a native calculator exported with a C console caller for Linux and Windows.",
                levels=levels)


if __name__ == "__main__":
    directory = ROOT / "data/lessons/assembly"
    directory.mkdir(exist_ok=True)
    (directory / "course.json").write_text(json.dumps(catalog(), indent=2, ensure_ascii=False) + "\n",
                                         encoding="utf-8")
    (directory / "weekly.json").write_text(
        json.dumps(dict(templates=[dict(lesson="counted-loop", generator="assembly_sum")]), indent=2) + "\n",
        encoding="utf-8")
