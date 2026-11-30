#!/usr/bin/env python3
"""Hack assembler. Usage: python assembler.py Prog.asm  -> Prog.hack
Extra feature (K=23, K mod 3 = 2): warn if the same label is defined twice.
"""
import sys

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010", "D": "0001100",
    "A": "0110000", "!D": "0001101", "!A": "0110001", "-D": "0001111",
    "-A": "0110011", "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011", "A-D": "0000111",
    "D&A": "0000000", "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011", "M+1": "1110111",
    "M-1": "1110010", "D+M": "1000010", "D-M": "1010011", "M-D": "1000111",
    "D&M": "1000000", "D|M": "1010101",
}
DEST = {"": "000", "M": "001", "D": "010", "MD": "011",
        "A": "100", "AM": "101", "AD": "110", "AMD": "111"}
JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}


def predefined():
    t = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
         "SCREEN": 16384, "KBD": 24576}
    for i in range(16):
        t["R%d" % i] = i
    return t


def clean(line):
    """Remove comments and all whitespace."""
    return line.split("//")[0].replace(" ", "").replace("\t", "").strip()


def first_pass(lines, table):
    """Record labels; return list of (line_number, instruction)."""
    code, pc = [], 0
    for n, raw in enumerate(lines, 1):
        s = clean(raw)
        if not s:
            continue
        if s.startswith("(") and s.endswith(")"):
            label = s[1:-1]
            if label in table:
                print("Warning: Line %d: label '%s' is defined more than once"
                      % (n, label), file=sys.stderr)
            table[label] = pc          # keep latest definition
        else:
            code.append((n, s))
            pc += 1
    return code


def encode_c(s):
    dest, jump = "", ""
    if "=" in s:
        dest, s = s.split("=", 1)
    if ";" in s:
        s, jump = s.split(";", 1)
    return "111" + COMP[s] + DEST[dest] + JUMP[jump]


def second_pass(code, table):
    out, nxt = [], 16
    for n, s in code:
        if s.startswith("@"):
            sym = s[1:]
            if sym.isdigit():
                val = int(sym)
            else:
                if sym not in table:
                    table[sym] = nxt
                    nxt += 1
                val = table[sym]
            out.append(format(val, "016b"))
        else:
            out.append(encode_c(s))
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python assembler.py Prog.asm")
    path = sys.argv[1]
    with open(path) as f:
        lines = f.read().splitlines()
    table = predefined()
    code = first_pass(lines, table)
    binary = second_pass(code, table)
    with open(path.rsplit(".", 1)[0] + ".hack", "w") as f:
        f.write("\n".join(binary) + "\n")


if __name__ == "__main__":
    main()
