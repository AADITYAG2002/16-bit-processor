#!/usr/bin/env python3

import argparse
import re
import sys

OPCODES = {
    "NOP": (0b00, 0b00000),
    "HLT": (0b00, 0b11111),
    "MOV": (0b01, 0b00001),
    "LDA": (0b01, 0b00010),
    "STA": (0b01, 0b00011),
    "PUSH": (0b01, 0b00100),
    "POP": (0b01, 0b00101),
    "ADD": (0b10, 0b00000),
    "SUB": (0b10, 0b00001),
    "MUL": (0b10, 0b00010),
    "DIV": (0b10, 0b00011),
    "MOD": (0b10, 0b00100),
    "AND": (0b10, 0b10000),
    "OR": (0b10, 0b10001),
    "XOR": (0b10, 0b10010),
    "NOT": (0b10, 0b10011),
    "RRS": (0b10, 0b10100),
    "RRC": (0b10, 0b10101),
    "LLS": (0b10, 0b10110),
    "LLC": (0b10, 0b10111),
    "JMP": (0b11, 0b00000),
    "JNZ": (0b11, 0b00001),
    "JZ": (0b11, 0b00010),
    "JNC": (0b11, 0b00011),
    "JC": (0b11, 0b00100),
    "CALL": (0b11, 0b10000),
    "RET": (0b11, 0b10001),
}

REGISTERS = {
    "R0": 0b0000,
    "R1": 0b0001,
    "R2": 0b0010,
    "R3": 0b0011,
    "R4": 0b0100,
    "R5": 0b0101,
    "R6": 0b0110,
    "R7": 0b0111,
    "R8": 0b1000,
    "R9": 0b1001,
    "R10": 0b1010,
    "R11": 0b1011,
    "R12": 0b1100,
    "R13": 0b1101,
    "R14": 0b1110,
    "SP": 0b1110,
    "R15": 0b1111,
    "PC": 0b1111,
}


class AssemblyParser:
    def __init__(self):
        self.labels = {}
        self.orgs = []
        self.addr = 0
        self.lines = []
        self.src_file = None
        self.label = re.compile(r"(\w+):", re.M)
        self.preprocessor = re.compile(r"\.(\w+) +(\w+)", re.M)
        self.immd_value = re.compile(
            r"[-+]?(\w{3,}|0[xX][\dA-Fa-f]+|0[0-7]*|(?<!\w)\d+)", re.M
        )
        self.instr = re.compile(r"(\w+) *(\w*)( *, *|)(\w*)", re.M)

    def parse_file(self, src_files_name: str) -> None:
        with open(src_files_name, "rt") as f:
            self.src_file = f.read()
        self.clean_file()
        self.assemble_file()
        self.src_file = None

    def clean_file(self):
        self.src_file = re.sub(r"(//|;).*", "", str(self.src_file))
        self.src_file = re.sub(r"(?s)/\*.*\*/", "", str(self.src_file))
        self.src_file = re.sub(r"(?m)^ *| *$", "", str(self.src_file))
        self.src_file = re.sub(r"[^:.\w\d]*\n", "\n", str(self.src_file))
        self.lines = re.findall(r".+", str(self.src_file))

        for line in self.lines:
            if match := self.preprocessor.search(line):
                if match[1] == "org":
                    self.addr = int(match[2], 0)

            elif match := self.label.search(line):
                self.labels[match[1]] = self.addr

            elif match := self.instr.search(line):
                self.addr += 1
                if immd_match := self.immd_value.search(match[0][match.end(1) :]):
                    self.addr += 1

            else:
                print("unknown instruction")
        self.addr = 0

    def assemble_file(self):
        for line in self.lines:
            if match := self.preprocessor.search(line):
                if match[1] == "org":
                    self.addr = int(match[2], 0)

            elif match := self.label.search(line):
                pass

            elif match := self.instr.search(line):
                mode, opcode = OPCODES[match[1].upper()]
                immd_bit = 0b0
                immd_val = 0
                dest_reg = 0
                src_reg = 0
                if immd_match := self.immd_value.search(match[0][match.end(1) :]):
                    immd_bit = 0b1
                    label = self.labels.get(immd_match[0])
                    if label != None:
                        immd_val = label
                    else:
                        immd_val = int(immd_match[0], 0)

                param_1 = REGISTERS.get(match[2].upper())
                param_2 = REGISTERS.get(match[4].upper())

                match (param_1 is not None) << 1 | (param_2 is not None):
                    case 0:
                        # !Rd, !Rs
                        dest_reg = 0
                        src_reg = 0
                    case 1:
                        # !Rd, Rs
                        src_reg = param_2
                    case 2:
                        # Rd, !Rs
                        if match[1].upper() in (
                            "PUSH",
                            "ADD",
                            "SUB",
                            "MUL",
                            "DIV",
                            "AND",
                            "OR",
                            "XOR",
                        ):
                            src_reg = param_1
                        # Rs
                        else:
                            dest_reg = param_1
                    case 3:
                        # Rd, Rs
                        dest_reg = param_1
                        src_reg = param_2
                    case _:
                        dest_reg = 0
                        src_reg = 0

                # Accumulator
                if match[1].upper() in (
                    "ADD",
                    "SUB",
                    "MUL",
                    "DIV",
                    "AND",
                    "OR",
                    "XOR",
                    "RRS",
                    "RRC",
                    "LLS",
                    "LLC",
                ):
                    dest_reg = REGISTERS.get("R1")

                if match[1].upper() == "PUSH":
                    dest_reg = REGISTERS.get("SP")

                if match[1].upper() == "POP":
                    src_reg = REGISTERS.get("SP")

                if match[1].upper() == "CALL":
                    dest_reg = REGISTERS.get("SP")
                    src_reg = REGISTERS.get("PC")

                if match[1].upper() == "RET":
                    dest_reg = REGISTERS.get("PC")
                    src_reg = REGISTERS.get("SP")

                hex_val = (
                    (mode << 14)
                    | (immd_bit << 13)
                    | (opcode << 8)
                    | (dest_reg << 4)
                    | src_reg
                )
                print(f"{hex_val:04X}")
                self.addr += 1
                if immd_bit:
                    print(f"{immd_val:04X}")
                    self.addr += 1

            else:
                print("unknown instruction")


cmd_parser = argparse.ArgumentParser()
cmd_parser.add_argument(
    "inputs", metavar="INPUT", nargs="*", help="input files to assemble"
)

if __name__ == "__main__":
    assembly_parser = AssemblyParser()
    args = cmd_parser.parse_args()

    for file in args.inputs:
        assembly_parser.parse_file(src_files_name=file)
